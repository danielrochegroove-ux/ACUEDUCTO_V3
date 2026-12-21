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
    "WRESBAL": "WRESBAL",
    "WTREGEN": "TGA",
    "RRPONTSYD": "RRP",
    "DFF": "DFF",
    "DGS10": "DGS10",
    "DGS2": "DGS2",
    "TOTLL": "TOTLL",
    "DRTSCILM": "SLOOS",
    "NFCI": "NFCI",
    "VIXCLS": "VIX",
    "BAA10Y": "BAA10Y",
    "TRESEGCNM052N": "CN_Reservas",
    "DEXCHUS": "CN_Yuan",
    "QCNCAM770A": "CN_CreditoPIB",
    "QCNR628BIS": "CN_Inmob",
}

COLUMNAS_ORDEN = [
    # FUENTE (el tanque)
    "WALCL", "WRESBAL", "TGA", "RRP", "Liquidez_neta", "Transmision",
    # FONDEO (plomería fina)
    "SOFR", "EFFR", "IORB",
    "SOFR_IORB_bp", "EFFR_IORB_bp", "SOFR_EFFR_bp",
    "SOFR_IORB_bp_sem_prom", "SOFR_IORB_bp_sem_max",
    "EFFR_IORB_bp_sem_prom", "EFFR_IORB_bp_sem_max",
    "SOFR_EFFR_bp_sem_prom", "SOFR_EFFR_bp_sem_max",
    "SRP_uso_dia_millones", "SRP_prom_4s_millones", "SRP_max_4s_millones",
    "SOFR_volumen_billones_usd",
    # CONDUCTOS
    "DFF", "DGS10", "DGS2", "Curva_10Y2Y", "BAA10Y",
    # BANCOS
    "TOTLL", "SLOOS",
    # MERCADOS
    "NFCI", "VIX",
    "CO_OpenInterest", "CO_AssetMgr_Net", "CO_LevFunds_Net",
    # SATÉLITE CHINA
    "CN_Reservas", "CN_Yuan", "CN_CreditoPIB", "CN_Inmob",
]


def _zona(catalogo: dict) -> ZoneInfo:
    return ZoneInfo(catalogo["zona_horaria"])


def fechas_panel(cot: pd.DataFrame, zona: ZoneInfo, ahora: pd.Timestamp | None = None) -> list[pd.Timestamp]:
    """Viernes del calendario COT cuyo corte 16:30 ET ya ocurrió."""
    ahora = ahora or ahora_en(zona)
    fechas = (
        cot["known_at"].dt.tz_convert(zona).dt.normalize().dt.tz_localize(None)
        .drop_duplicates().sort_values()
    )
    validas = [f for f in fechas if timestamp_conocido(f, HORA_CORTE, zona) <= ahora]
    if not validas:
        raise RuntimeError("Panel: no hay viernes con corte valido")
    return validas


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
        ventana = valores_k[(fechas_k >= inicio) & (fechas_k <= fecha_norm)]
        ultimo_idx = int(np.argmax(fechas_k))
        salida.append({
            "SRP_uso_dia_millones": float(valores_k[ultimo_idx]),
            "SRP_prom_4s_millones": float(ventana.mean()) if len(ventana) else float("nan"),
            "SRP_max_4s_millones": float(ventana.max()) if len(ventana) else float("nan"),
        })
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

    spreads = _spreads_semanales_todos(versiones, cortes)
    srp = _srp_todos(srp_diario, fechas, cortes)
    volumen_sofr = _volumen_sofr_todos(sofr_nyfed, cortes)

    filas: list[dict] = []
    for i, (fecha, corte) in enumerate(zip(fechas, cortes)):
        registro: dict[str, float] = {}
        for columna in PANEL_COLUMN.values():
            registro[columna] = valores_fred[columna][i]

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
        registro["SOFR_volumen_billones_usd"] = volumen_sofr[i]
        filas.append(registro)

    panel = pd.DataFrame(filas, index=pd.Index(fechas, name="cutoff_date"))

    panel["Liquidez_neta"] = panel["WALCL"] - panel["RRP"] - panel["TGA"]
    panel["Transmision"] = panel["WRESBAL"] / panel["Liquidez_neta"].replace(0, np.nan)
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
