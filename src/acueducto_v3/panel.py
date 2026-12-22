"""Panel semanal point-in-time de ACUEDUCTO v3 (hechos, sin diagnóstico).

Cada fila es un viernes de corte a las 16:30 ET, anclado al calendario del COT
(viernes de publicación de la CFTC). Para cada serie se toma el último dato
CONOCIDO a ese corte (fecha + hora America/New_York), usando los vintages de
FRED cuando corresponde. No hay rellenos, interpolaciones ni datos futuros.

Unidades del panel (documentadas):
- Fed, reservas, TGA, liquidez neta, TOTLL y RRP: millones de USD
  (RRP y TOTLL se convierten desde el crudo con el factor del catálogo).
- Tasas y spreads: porcentaje; los spreads de fondeo en puntos base (pb).
- VIX, NFCI, SLOOS, China: unidades del catálogo.
- COT: contratos.

Derivados de FONDEO incluidos como hechos:
- SOFR-IORB, EFFR-IORB, SOFR-EFFR (último dato conocido, en pb).
- Promedio y máximo semanal PIT de SOFR-IORB/EFFR-IORB/SOFR-EFFR: últimas 5
  observaciones diarias conocidas al corte (no usa el dato del viernes que
  recién se publica el lunes).
- Uso del SRP: último día conocido, promedio y máximo de las últimas 4 semanas
  (28 días corridos) con datos conocidos al corte.
- Volumen de SOFR (NY Fed) como contexto.
"""
from __future__ import annotations

import bisect
import sys
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

from .contracts.catalogo import cargar_catalogo
from .contracts.fuentes import cargar_fuentes
from .ingest import cftc, fred, nyfed
from .paths import ROOT
from .tiempo import a_nanos, ahora_en, timestamp_conocido

PROCESSED_DIR = ROOT / "data" / "processed"
HORA_CORTE = "16:30"
DIAS_VENTANA_SRP = 28
N_OBS_SPREAD_SEMANAL = 5

PANEL_COLUMN = {
    "SOFR": "SOFR",
    "EFFR": "EFFR",
    "IORB": "IORB",
    "WALCL": "WALCL",
    "WRBWFRBL": "RESERVAS",
    "WDTGAL": "TGA",
    "RRPONTSYD": "RRP",
    "DFF": "DFF",
    "DGS10": "DGS10",
    "DGS2": "DGS2",
    "TOTLL": "TOTLL",
    "TLAACBW027SBOG": "Activos_bancos",
    "DRTSCILM": "SLOOS",
    "NFCI": "NFCI",
    "VIXCLS": "VIX",
    "BAA10Y": "BAA10Y",
    "TRESEGCNM052N": "CN_Reservas",
    "DEXCHUS": "CN_Yuan",
    "QCNCAM770A": "CN_CreditoPIB",
    "QCNR628BIS": "CN_Inmob",
}

SERIES_H41_FUENTE = ("WALCL", "WRBWFRBL", "WDTGAL")

COLUMNAS_ORDEN = [
    # FUENTE (el tanque)
    "WALCL", "RESERVAS", "TGA", "RRP", "Liquidez_neta", "Transmision",
    # FONDEO (plomería fina)
    "SOFR", "EFFR", "IORB",
    "SOFR_IORB_bp", "EFFR_IORB_bp", "SOFR_EFFR_bp",
    "SOFR_IORB_bp_sem_prom", "SOFR_IORB_bp_sem_max",
    "EFFR_IORB_bp_sem_prom", "EFFR_IORB_bp_sem_max",
    "SOFR_EFFR_bp_sem_prom", "SOFR_EFFR_bp_sem_max",
    "SRP_uso_dia_millones", "SRP_prom_4s_millones", "SRP_max_4s_millones", "SRP_max_4s_fecha",
    "SOFR_volumen_billones_usd",
    # CONDUCTOS
    "DFF", "DGS10", "DGS2", "Curva_10Y2Y", "BAA10Y",
    # BANCOS
    "TOTLL", "Activos_bancos", "Transmision_activos", "SLOOS",
    # MERCADOS
    "NFCI", "VIX",
    "CO_OpenInterest", "CO_AssetMgr_Net", "CO_LevFunds_Net",
    # SATÉLITE CHINA
    "CN_Reservas", "CN_Yuan", "CN_CreditoPIB", "CN_Inmob",
]


def _zona(catalogo: dict) -> ZoneInfo:
    return ZoneInfo(catalogo["zona_horaria"])


def fechas_panel(cot: pd.DataFrame, zona: ZoneInfo, ahora: pd.Timestamp | None = None) -> list[pd.Timestamp]:
    """Viernes de corte del panel (16:30 ET) que ya ocurrieron.

    El panel es semanal y siempre se ancla a viernes. Con dos publicaciones
    semanales del COT (miércoles y viernes) los miércoles también aparecen en
    known_at, pero NO crean filas de panel: se usan para saber qué se conocía
    antes, y el corte semanal sigue siendo el viernes.
    """
    ahora = ahora or ahora_en(zona)
    fechas = (
        cot["known_at"].dt.tz_convert(zona).dt.normalize().dt.tz_localize(None)
        .drop_duplicates().sort_values()
    )
    fechas = fechas[fechas.dt.dayofweek == 4]
    validas = [f for f in fechas if timestamp_conocido(f, HORA_CORTE, zona) <= ahora]
    if not validas:
        raise RuntimeError("Panel: no hay viernes con corte valido")
    return validas


def resolver_fuente(
    versiones: dict[str, pd.DataFrame],
    corte,
    zona: ZoneInfo,
    factor_rrp: float = 1000.0,
) -> dict:
    """Resuelve FUENTE con una sola base temporal: el mismo miércoles del H.4.1.

    - WALCL, WRBWFRBL y WDTGAL deben compartir fecha de observación.
    - RRPONTSYD se toma de ese mismo miércoles; si el miércoles fue feriado y
      FRED no publicó ON RRP, se admite únicamente el día calendario anterior
      (nunca el viernes del corte ni un dato posterior), y se declara la fecha.
    - Si los componentes no comparten fecha/base, falla (fail-closed).
    """
    corte_ts = pd.Timestamp(corte)
    corte_ts = corte_ts.tz_localize(zona) if corte_ts.tzinfo is None else corte_ts.tz_convert(zona)

    fechas: dict[str, pd.Timestamp] = {}
    conocidos: dict[str, pd.Timestamp] = {}
    valores: dict[str, float] = {}
    for codigo in SERIES_H41_FUENTE:
        res = fred.as_of(versiones[codigo], corte_ts, zona)
        if pd.isna(res["observation_date"]):
            raise RuntimeError(f"Panel FUENTE: sin dato H.4.1 para {codigo}")
        fechas[codigo] = pd.Timestamp(res["observation_date"])
        conocidos[codigo] = pd.Timestamp(res["known_at"])
        valores[codigo] = float(res["value"])
    if len(set(fechas.values())) != 1:
        detalle = ", ".join(f"{c}={fechas[c].date()}" for c in SERIES_H41_FUENTE)
        raise RuntimeError(f"Panel FUENTE: componentes H.4.1 no comparten fecha ({detalle})")
    fecha_h41 = fechas["WALCL"]

    rrp = versiones["RRPONTSYD"]
    candidatas = rrp[(rrp["observation_date"] == fecha_h41) & (rrp["known_at"] <= corte_ts)]
    if not candidatas.empty:
        fila_rrp = candidatas.sort_values("realtime_start").iloc[-1]
    else:
        previas = rrp[(rrp["observation_date"] < fecha_h41) & (rrp["known_at"] <= corte_ts)]
        if previas.empty:
            raise RuntimeError(f"Panel FUENTE: sin ON RRP conocido al corte {corte_ts}")
        fecha_prev = previas["observation_date"].max()
        if (fecha_h41 - fecha_prev).days > 1:
            raise RuntimeError(
                f"Panel FUENTE: ON RRP del {fecha_prev.date()} no corresponde al miércoles "
                f"{fecha_h41.date()} (falta el dato del mismo día/feriado)"
            )
        fila_rrp = previas[previas["observation_date"] == fecha_prev].sort_values(
            "realtime_start"
        ).iloc[-1]
        fechas["RRPONTSYD"] = pd.Timestamp(fila_rrp["observation_date"])
    if "RRPONTSYD" not in fechas:
        fechas["RRPONTSYD"] = pd.Timestamp(fila_rrp["observation_date"])
    conocidos["RRPONTSYD"] = pd.Timestamp(fila_rrp["known_at"])
    valores["RRPONTSYD"] = float(fila_rrp["value"]) * float(factor_rrp)

    return {
        "fecha_h41": fecha_h41,
        "fecha_rrp": fechas["RRPONTSYD"],
        "fechas_observacion": fechas,
        "conocidos": conocidos,
        "valores": valores,
    }


def _spreads_semanales_todos(versiones: dict[str, pd.DataFrame], cortes: list[pd.Timestamp]) -> list[dict[str, float]]:
    codigos = ("SOFR", "EFFR", "IORB")
    datos = {}
    for codigo in codigos:
        df = versiones[codigo].sort_values(
            ["known_at", "realtime_start"], kind="mergesort"
        ).reset_index(drop=True)
        datos[codigo] = (
            a_nanos(df["known_at"]),
            df["observation_date"].to_numpy(),
            df["realtime_start"].to_numpy(),
            df["value"].to_numpy(dtype=float),
        )
    punteros = {codigo: 0 for codigo in codigos}
    estado: dict[str, dict] = {codigo: {} for codigo in codigos}
    fechas_sofr_ordenadas: list = []
    salida: list[dict[str, float]] = []
    for corte in cortes:
        corte_ns = pd.Timestamp(corte).value
        for codigo in codigos:
            known, obs, rs, vals = datos[codigo]
            puntero = punteros[codigo]
            while puntero < len(known) and known[puntero] <= corte_ns:
                clave = obs[puntero]
                previo = estado[codigo].get(clave)
                if previo is None or rs[puntero] >= previo[0]:
                    if codigo == "SOFR" and previo is None:
                        bisect.insort(fechas_sofr_ordenadas, clave)
                    estado[codigo][clave] = (rs[puntero], float(vals[puntero]))
                puntero += 1
            punteros[codigo] = puntero
        fechas = fechas_sofr_ordenadas[-N_OBS_SPREAD_SEMANAL:]
        filas = []
        for fecha in fechas:
            s = estado["SOFR"].get(fecha)
            e = estado["EFFR"].get(fecha)
            i = estado["IORB"].get(fecha)
            if s is None or e is None or i is None:
                continue
            filas.append((fecha, s[1], e[1], i[1]))
        if not filas:
            salida.append({
                "SOFR_IORB_bp_sem_prom": float("nan"),
                "SOFR_IORB_bp_sem_max": float("nan"),
                "EFFR_IORB_bp_sem_prom": float("nan"),
                "EFFR_IORB_bp_sem_max": float("nan"),
                "SOFR_EFFR_bp_sem_prom": float("nan"),
                "SOFR_EFFR_bp_sem_max": float("nan"),
            })
            continue
        df = pd.DataFrame(filas, columns=["fecha", "SOFR", "EFFR", "IORB"])
        si = (df["SOFR"] - df["IORB"]) * 100.0
        ei = (df["EFFR"] - df["IORB"]) * 100.0
        se = (df["SOFR"] - df["EFFR"]) * 100.0
        salida.append({
            "SOFR_IORB_bp_sem_prom": float(si.mean()),
            "SOFR_IORB_bp_sem_max": float(si.max()),
            "EFFR_IORB_bp_sem_prom": float(ei.mean()),
            "EFFR_IORB_bp_sem_max": float(ei.max()),
            "SOFR_EFFR_bp_sem_prom": float(se.mean()),
            "SOFR_EFFR_bp_sem_max": float(se.max()),
        })
    return salida


def _srp_todos(srp_diario: pd.DataFrame, fechas: list[pd.Timestamp], cortes: list[pd.Timestamp]) -> list[dict[str, float]]:
    vacio = {
        "SRP_uso_dia_millones": float("nan"),
        "SRP_prom_4s_millones": float("nan"),
        "SRP_max_4s_millones": float("nan"),
        "SRP_max_4s_fecha": pd.NaT,
    }
    if srp_diario.empty:
        return [dict(vacio) for _ in fechas]
    df = srp_diario.sort_values(["known_at", "operation_date"], kind="mergesort").reset_index(drop=True)
    known = a_nanos(df["known_at"])
    fechas_op = df["operation_date"].to_numpy()
    valores = df["total_accepted_millones_usd"].to_numpy(dtype=float)
    salida = []
    for fecha, corte in zip(fechas, cortes):
        k = int(np.searchsorted(known, pd.Timestamp(corte).value, side="right"))
        if k == 0:
            salida.append(dict(vacio))
            continue
        fechas_k = fechas_op[:k]
        valores_k = valores[:k]
        fecha_norm = np.datetime64(pd.Timestamp(fecha).normalize())
        inicio = np.datetime64(pd.Timestamp(fecha).normalize() - pd.Timedelta(days=DIAS_VENTANA_SRP - 1))
        mascara = (fechas_k >= inicio) & (fechas_k <= fecha_norm)
        ventana = valores_k[mascara]
        ventana_fechas = fechas_k[mascara]
        ultimo_idx = int(np.argmax(fechas_k))
        if len(ventana):
            idx_max = int(np.argmax(ventana))
            max_fecha = pd.Timestamp(ventana_fechas[idx_max]).normalize()
        else:
            max_fecha = pd.NaT
        salida.append({
            "SRP_uso_dia_millones": float(valores_k[ultimo_idx]),
            "SRP_prom_4s_millones": float(ventana.mean()) if len(ventana) else float("nan"),
            "SRP_max_4s_millones": float(ventana.max()) if len(ventana) else float("nan"),
            "SRP_max_4s_fecha": max_fecha,
        })
    return salida


def _transmision_activos_todos(
    versiones: dict[str, pd.DataFrame],
    cortes: list[pd.Timestamp],
    zona: ZoneInfo,
    factor_activos: float = 1000.0,
) -> list[float]:
    """Razón alternativa alineada al mismo miércoles del H.8 (contexto).

    Para cada corte toma la última observación conocida de activos bancarios
    (H.8) y la reserva del H.4.1 de esa misma fecha, conocida al corte.
    No se rellena: si falta la reserva de esa fecha, el valor es NaN.
    """
    activos = versiones["TLAACBW027SBOG"]
    reservas = versiones["WRBWFRBL"]
    salida: list[float] = []
    for corte in cortes:
        res_act = fred.as_of(activos, corte, zona)
        if pd.isna(res_act["observation_date"]) or pd.isna(res_act["value"]):
            salida.append(float("nan"))
            continue
        fecha_act = pd.Timestamp(res_act["observation_date"])
        candidatas = reservas[
            (reservas["observation_date"] == fecha_act) & (reservas["known_at"] <= corte)
        ]
        if candidatas.empty:
            salida.append(float("nan"))
            continue
        reserva = float(candidatas.sort_values("realtime_start").iloc[-1]["value"])
        activos_millones = float(res_act["value"]) * float(factor_activos)
        salida.append(reserva / activos_millones if activos_millones else float("nan"))
    return salida


def _volumen_sofr_todos(sofr_nyfed: pd.DataFrame, cortes: list[pd.Timestamp]) -> list[float]:
    if sofr_nyfed.empty:
        return [float("nan")] * len(cortes)
    df = sofr_nyfed.sort_values(["known_at", "effective_date"], kind="mergesort").reset_index(drop=True)
    known = a_nanos(df["known_at"])
    fechas = df["effective_date"].to_numpy()
    volumenes = df["volume_billions"].to_numpy(dtype=float)
    mejor_fecha = None
    mejor_volumen = float("nan")
    salida = []
    puntero = 0
    for corte in cortes:
        corte_ns = pd.Timestamp(corte).value
        while puntero < len(known) and known[puntero] <= corte_ns:
            if mejor_fecha is None or fechas[puntero] >= mejor_fecha:
                mejor_fecha = fechas[puntero]
                mejor_volumen = float(volumenes[puntero])
            puntero += 1
        salida.append(mejor_volumen)
    return salida


def construir_panel(catalogo: dict | None = None, fuentes: dict | None = None) -> pd.DataFrame:
    catalogo = catalogo or cargar_catalogo()
    fuentes = fuentes or cargar_fuentes()
    zona = _zona(catalogo)

    versiones = {codigo: fred.cargar_versiones(codigo, catalogo) for codigo in catalogo["series"]}
    cot = cftc.cargar_cot(fuentes)
    sofr_nyfed = nyfed.cargar_sofr(fuentes)
    srp_diario = nyfed.cargar_srp_diario(fuentes)

    fechas = fechas_panel(cot, zona)
    cortes = [timestamp_conocido(fecha, HORA_CORTE, zona) for fecha in fechas]

    valores_fred: dict[str, list[float]] = {}
    for codigo, columna in PANEL_COLUMN.items():
        cfg = catalogo["series"][codigo]
        factor = float(cfg.get("factor_a_millones", 1.0))
        crudos = fred.valores_as_of(versiones[codigo], cortes, zona)
        valores_fred[columna] = [v * factor if pd.notna(v) else float("nan") for v in crudos]

    factor_rrp = float(catalogo["series"]["RRPONTSYD"].get("factor_a_millones", 1.0))
    fuente = [resolver_fuente(versiones, corte, zona, factor_rrp=factor_rrp) for corte in cortes]

    factor_activos = float(catalogo["series"]["TLAACBW027SBOG"].get("factor_a_millones", 1.0))
    transmision_activos = _transmision_activos_todos(
        versiones, cortes, zona, factor_activos=factor_activos
    )
    spreads = _spreads_semanales_todos(versiones, cortes)
    srp = _srp_todos(srp_diario, fechas, cortes)
    volumen_sofr = _volumen_sofr_todos(sofr_nyfed, cortes)

    filas: list[dict] = []
    for i, (fecha, corte) in enumerate(zip(fechas, cortes)):
        registro: dict[str, float] = {}
        for columna in PANEL_COLUMN.values():
            registro[columna] = valores_fred[columna][i]
        ref = fuente[i]
        registro["WALCL"] = ref["valores"]["WALCL"]
        registro["RESERVAS"] = ref["valores"]["WRBWFRBL"]
        registro["TGA"] = ref["valores"]["WDTGAL"]
        registro["RRP"] = ref["valores"]["RRPONTSYD"]

        fila_cot = cftc.as_of_cot(cot, corte, zona)
        if pd.isna(fila_cot["observation_date"]):
            registro["CO_OpenInterest"] = float("nan")
            registro["CO_AssetMgr_Net"] = float("nan")
            registro["CO_LevFunds_Net"] = float("nan")
        else:
            registro["CO_OpenInterest"] = float(fila_cot["open_interest"])
            registro["CO_AssetMgr_Net"] = float(fila_cot["asset_mgr_net"])
            registro["CO_LevFunds_Net"] = float(fila_cot["lev_funds_net"])

        registro.update(spreads[i])
        registro.update(srp[i])
        registro["Transmision_activos"] = transmision_activos[i]
        registro["SOFR_volumen_billones_usd"] = volumen_sofr[i]
        filas.append(registro)

    panel = pd.DataFrame(filas, index=pd.Index(fechas, name="cutoff_date"))

    panel["Liquidez_neta"] = panel["WALCL"] - panel["RRP"] - panel["TGA"]
    panel["Transmision"] = panel["RESERVAS"] / panel["Liquidez_neta"].replace(0, np.nan)
    panel["Curva_10Y2Y"] = panel["DGS10"] - panel["DGS2"]
    panel["SOFR_IORB_bp"] = (panel["SOFR"] - panel["IORB"]) * 100.0
    panel["EFFR_IORB_bp"] = (panel["EFFR"] - panel["IORB"]) * 100.0
    panel["SOFR_EFFR_bp"] = (panel["SOFR"] - panel["EFFR"]) * 100.0

    return panel[COLUMNAS_ORDEN]


def escribir_panel(panel: pd.DataFrame) -> tuple[Path, Path]:
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    parquet_path = PROCESSED_DIR / "weekly_panel.parquet"
    csv_path = PROCESSED_DIR / "weekly_panel.csv"
    panel.to_parquet(parquet_path)
    panel.to_csv(csv_path, lineterminator="\n")
    return parquet_path, csv_path


def main(argv: list[str] | None = None) -> int:
    try:
        panel = construir_panel()
        parquet_path, _ = escribir_panel(panel)
    except Exception as exc:
        print(f"  FALLO PANEL: {exc}")
        return 1
    print(f"  OK PANEL: {len(panel)} viernes, {len(panel.columns)} columnas -> {parquet_path}")
    print(f"  rango: {panel.index.min().date()} a {panel.index.max().date()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
