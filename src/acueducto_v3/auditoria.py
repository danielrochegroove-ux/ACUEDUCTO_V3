"""Auditoría reproducible y tabla de cobertura de ACUEDUCTO v3.

Reconstruye desde los crudos (sin red): verifica metadata/hash de cada crudo,
contratos de vintages, doble verificación SOFR (FRED vs NY Fed), canario de
futuro, coherencia del panel y del diagnóstico, y compara contra los derivados
guardados en data/processed si existen. Fail-closed: cualquier control fallido
deja resultado global en FALLA y sale con error.

Genera:
- outputs/auditoria.md
- outputs/cobertura.csv

Uso: PYTHONPATH=src python3 -m acueducto_v3.auditoria
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

from . import diagnostico, panel, raw
from .contracts.catalogo import cargar_catalogo
from .contracts.fuentes import cargar_fuentes
from .ingest import cftc, fred, nyfed
from .metrics import registro
from .paths import ROOT
from .tiempo import timestamp_conocido

OUTPUTS_DIR = ROOT / "outputs"
PROCESSED_DIR = ROOT / "data" / "processed"
AUDIT_DOC = OUTPUTS_DIR / "auditoria.md"
COVERAGE_CSV = OUTPUTS_DIR / "cobertura.csv"

NOTAS_FRED = {
    "RRPONTSYD": "En FUENTE se usa el ON RRP del mismo miércoles del H.4.1 (no el del viernes); mismo día 16:30 ET",
    "TOTLL": "H.8 con realtime ALFRED (sin lookahead)",
    "TLAACBW027SBOG": "H.8 activos bancos; realtime + vintage; usado alineado (reservas misma fecha) en Transmision_activos (contexto, no puntúa)",
    "NFCI": "Vintage + lag 3 días hábiles 08:30 ET",
    "DFF": "Lag 1 día hábil 16:30 ET",
    "DGS10": "Lag 1 día hábil 16:30 ET",
    "DGS2": "Lag 1 día hábil 16:30 ET",
    "BAA10Y": "Lag 1 día hábil 16:30 ET",
    "VIXCLS": "Mismo día 16:30 ET",
    "WALCL": "H.4.1 nivel del miércoles → jueves 16:30 ET; vintage; base miércoles con WDTGAL/WRBWFRBL/RRPONTSYD",
    "WRBWFRBL": "H.4.1 nivel del miércoles → jueves 16:30 ET; vintage; misma fecha que WALCL/WDTGAL",
    "WDTGAL": "H.4.1 nivel del miércoles → jueves 16:30 ET; vintage; misma fecha que WALCL/WRBWFRBL",
    "TRESEGCNM052N": "Realtime FMI",
    "QCNCAM770A": "BIS realtime + vintage (publicación tardía)",
    "QCNR628BIS": "BIS realtime + vintage (publicación tardía)",
    "DEXCHUS": "H.10 realtime + vintage",
}

LIMITES = [
    ("MOVE (ICE BofA)", "Excluido: índice propietario, no está en FRED; no se usa Yahoo ^MOVE. Proxy candidato (no incluido): volatilidad realizada con DGS10/DGS2."),
    ("Haircuts / multiplicador del colateral EE.UU.", "No hay serie pública gratuita completa; no se mide directo. Se usan proxies oficiales gratuitos (SOFR−IORB, SRP, ON RRP, etc.)."),
    ("TGA diario (DTS del Tesoro)", "Fuera del MVP: la API Fiscal Data no conserva vintages históricos verificables point-in-time; se usa WDTGAL (H.4.1, nivel del miércoles) con vintages."),
    ("Precios de cierre para destinos (SPY, QQQ, SMH, BTC, GLD)", "Fuera del MVP: Yahoo no es fuente oficial ni PIT verificable (puede dar intradía); falta validar fuente de cierre."),
    ("Historia previa a 2021", "La calibración arranca el 2021-01-01; no se empalman series viejas. El diagnóstico global empieza cuando todas las ventanas están completas."),
    ("Candidatos gratuitos en backlog", "Volatilidad realizada (DGS10/DGS2), DTWEXBGS, HY OAS (índice ICE en FRED), refinanciamiento Tesoro: pendientes de admisión."),
    ("COT CFTC", "Dos publicaciones semanales desde 2026-12-14: datos del lunes se conocen el miércoles 15:30 ET y los del miércoles el viernes 15:30 ET; histórico martes->viernes 15:30 ET. Solo días hábiles; panel semanal anclado a viernes."),
    ("SRP/SRF NY Fed", "El filtro operationType de la URL es no-op; se filtra en código. Se suman operaciones Repo del día (mañana y tarde); Reverse Repo excluido."),
]


def hash_dataframe(df: pd.DataFrame) -> str:
    h = hashlib.sha256()
    h.update("\n".join(map(str, df.columns)).encode("utf-8"))
    h.update(pd.util.hash_pandas_object(df, index=True).to_numpy().tobytes())
    return h.hexdigest()


def _check(checks: list[dict], nombre: str, ok: bool, detalle: str) -> None:
    checks.append({"control": nombre, "estado": "PASS" if ok else "FALLA", "detalle": detalle})


def _sin_api_key(obj: Any) -> bool:
    return "api_key" not in json.dumps(obj, ensure_ascii=False).lower()


def _metadata_ok(meta: dict) -> bool:
    requeridos = ("source", "url", "parametros", "retrieved_at", "hash", "hash_algoritmo")
    return all(meta.get(campo) for campo in requeridos) and meta.get("hash_algoritmo") == "sha256"


def auditar_crudos(catalogo: dict, checks: list[dict]) -> list[dict]:
    filas = []
    for codigo in catalogo["series"]:
        documento = fred.cargar_snapshot(codigo)
        meta = documento["metadata"]
        ok = _metadata_ok(meta) and _sin_api_key(meta)
        _check(checks, f"Crudo FRED {codigo}: metadata/hash sin api_key", ok,
               f"hash={meta.get('hash', '')[:12]}…; retrieved={meta.get('retrieved_at')}")
        filas.append({"grupo": "FRED", "codigo": codigo, "hash": meta.get("hash"), "retrieved_at": meta.get("retrieved_at"), "ok": ok})

    for codigo, fuente_id, monto in (("SOFR", "NYFED_SOFR", "SOFR"), ("SRP", "NYFED_SRP", "SRP")):
        documento = raw.cargar_snapshot("nyfed", codigo, clave_datos="payload")
        meta = documento["metadata"]
        ok = _metadata_ok(meta) and _sin_api_key(meta) and meta.get("fuente_id") == fuente_id
        _check(checks, f"Crudo NY Fed {monto}: metadata/hash sin api_key", ok,
               f"hash={meta.get('hash', '')[:12]}…; retrieved={meta.get('retrieved_at')}")
        filas.append({"grupo": "NYFED", "codigo": codigo, "hash": meta.get("hash"), "retrieved_at": meta.get("retrieved_at"), "ok": ok})

    documento = cftc.cargar_snapshot_cot()
    meta = documento["metadata"]
    ok = _metadata_ok(meta) and _sin_api_key(meta) and meta.get("fuente_id") == "CFTC_COT_SP500"
    _check(checks, "Crudo CFTC COT: metadata/hash sin api_key", ok,
           f"hash={meta.get('hash', '')[:12]}…; retrieved={meta.get('retrieved_at')}")
    filas.append({"grupo": "CFTC", "codigo": "COT_SP500", "hash": meta.get("hash"), "retrieved_at": meta.get("retrieved_at"), "ok": ok})
    return filas


def verificar_vintages(versiones: dict[str, pd.DataFrame], catalogo: dict, zona: ZoneInfo, checks: list[dict]) -> None:
    fallos = []
    inicio = pd.Timestamp(catalogo["inicio_calibracion"])
    for codigo, frame in versiones.items():
        if frame.empty:
            fallos.append(f"{codigo}: vacio")
            continue
        if (frame["realtime_start"] > frame["realtime_end"]).any():
            fallos.append(f"{codigo}: realtime_start > realtime_end")
        if frame.duplicated(subset=["observation_date", "realtime_start"]).any():
            fallos.append(f"{codigo}: version duplicada")
        if (frame["observation_date"] < inicio).any():
            fallos.append(f"{codigo}: observacion antes del inicio")
        if frame["known_at"].dt.tz is None or str(frame["known_at"].dt.tz) != str(zona):
            fallos.append(f"{codigo}: known_at sin zona correcta")
        if not (frame["known_at"] > frame["observation_date"].dt.tz_localize(zona)).all():
            fallos.append(f"{codigo}: known_at no posterior a la fecha de observacion")
    _check(checks, "Contrato de vintages FRED (fechas, duplicados, zona)", not fallos,
           f"{len(versiones)} series revisadas" if not fallos else "; ".join(fallos[:5]))


def verificar_doble_sofr(versiones: dict[str, pd.DataFrame], sofr_nyfed: pd.DataFrame, checks: list[dict]) -> None:
    latest = (
        versiones["SOFR"].sort_values(["observation_date", "realtime_start"])
        .groupby("observation_date").tail(1)
    )
    comun = sofr_nyfed.merge(
        latest[["observation_date", "value"]],
        left_on="effective_date", right_on="observation_date", how="inner",
    )
    ok = len(comun) > 1000 and (comun["rate_pct"] - comun["value"]).abs().max() < 1e-9
    dif = float((comun["rate_pct"] - comun["value"]).abs().max()) if len(comun) else float("nan")
    _check(checks, "Doble verificación SOFR FRED vs NY Fed", ok,
           f"{len(comun)} fechas comparadas; diferencia maxima={dif:.6g}")


def verificar_canario_futuro(versiones: dict[str, pd.DataFrame], cot: pd.DataFrame, zona: ZoneInfo, checks: list[dict]) -> None:
    corte = timestamp_conocido(pd.Timestamp("2026-12-04"), panel.HORA_CORTE, zona)
    problemas = []
    for codigo in ("TOTLL", "NFCI", "SOFR", "QCNCAM770A"):
        completo = fred.value_as_of(versiones[codigo], corte, zona)
        truncado = fred.value_as_of(versiones[codigo][versiones[codigo]["known_at"] <= corte], corte, zona)
        if pd.isna(completo) and pd.isna(truncado):
            continue
        if not np.isclose(completo, truncado, rtol=0, atol=1e-12):
            problemas.append(f"{codigo}: {completo} != {truncado}")
    cot_completo = cftc.as_of_cot(cot, corte, zona)["open_interest"]
    cot_truncado = cftc.as_of_cot(cot[cot["known_at"] <= corte], corte, zona)["open_interest"]
    if pd.notna(cot_completo) and not np.isclose(cot_completo, cot_truncado):
        problemas.append("COT cambio")
    _check(checks, "Canario de futuro (datos posteriores no cambian el pasado)", not problemas,
           "TOTLL, NFCI, SOFR, QCNCAM770A (credito China) y COT al corte 2026-12-04" if not problemas else "; ".join(problemas))


def _comparar_procesado(nombre: str, actual: pd.DataFrame) -> tuple[str, str]:
    ruta = PROCESSED_DIR / nombre
    if not ruta.exists():
        return "sin_salida_previa", f"{ruta} no existe"
    try:
        guardado = pd.read_parquet(ruta)
        pd.testing.assert_frame_equal(guardado, actual, check_dtype=False, check_freq=False, check_exact=True)
        return "coinciden", f"hash={hash_dataframe(actual)[:12]}…; filas={len(actual)}; columnas={len(actual.columns)}"
    except AssertionError as exc:
        return "difieren", f"difiere de {ruta}: {str(exc).splitlines()[0][:180]}"


def construir_cobertura(
    catalogo: dict,
    panel_v3: pd.DataFrame,
    versiones: dict[str, pd.DataFrame],
    sofr_nyfed: pd.DataFrame,
    srp_diario: pd.DataFrame,
    cot: pd.DataFrame,
) -> pd.DataFrame:
    zona = ZoneInfo(catalogo["zona_horaria"])
    ultima_fecha = panel_v3.index[-1]
    corte = timestamp_conocido(ultima_fecha, panel.HORA_CORTE, zona)
    factor_rrp = float(catalogo["series"]["RRPONTSYD"].get("factor_a_millones", 1.0))
    ref_fuente = panel.resolver_fuente(versiones, corte, zona, factor_rrp=factor_rrp)
    filas = []

    for codigo, cfg in catalogo["series"].items():
        documento = fred.cargar_snapshot(codigo)
        meta = documento["metadata"]
        columna = panel.PANEL_COLUMN[codigo]
        factor = float(cfg.get("factor_a_millones", 1.0))
        unidades_panel = cfg["unidades"]
        if factor != 1.0:
            unidades_panel = f"millones de USD (crudo en {cfg['unidades']} × {factor:g})"
        nota = NOTAS_FRED.get(codigo, "")
        if "normalizacion_unidades" in cfg:
            nota = (nota + "; " if nota else "") + "Unidades normalizadas por versión"
        if codigo in ("WALCL", "WRBWFRBL", "WDTGAL"):
            obs = ref_fuente["fecha_h41"]
            conocido = ref_fuente["conocidos"][codigo]
        elif codigo == "RRPONTSYD":
            obs = ref_fuente["fecha_rrp"]
            conocido = ref_fuente["conocidos"]["RRPONTSYD"]
        else:
            resultado = fred.as_of(versiones[codigo], corte, zona)
            obs = resultado["observation_date"]
            conocido = resultado["known_at"]
        valor = panel_v3.loc[ultima_fecha, columna]
        filas.append({
            "grupo": "FRED",
            "serie": codigo,
            "nombre": cfg["nombre"],
            "fuente": cfg["fuente"],
            "eslabon": cfg["eslabon"],
            "frecuencia": cfg["frecuencia"],
            "unidades_panel": unidades_panel,
            "columna_panel": columna,
            "ultima_observacion": str(obs.date()) if pd.notna(obs) else None,
            "conocido_en": str(conocido) if pd.notna(conocido) else None,
            "antiguedad_dias_observacion": int((ultima_fecha - obs).days) if pd.notna(obs) else None,
            "antiguedad_dias_conocido": int((corte.tz_localize(None).normalize() - conocido.tz_localize(None).normalize()).days) if pd.notna(conocido) else None,
            "ultimo_valor_panel": float(valor) if pd.notna(valor) else None,
            "hash_crudo": meta.get("hash"),
            "retrieved_at": meta.get("retrieved_at"),
            "notas": nota,
        })

    # NY Fed SOFR (volumen de contexto + doble verificacion de tasa)
    meta_sofr = nyfed.cargar_snapshot_sofr()["metadata"]
    elegibles_sofr = sofr_nyfed[sofr_nyfed["known_at"] <= corte].sort_values("effective_date")
    if not elegibles_sofr.empty:
        eleg_sofr = elegibles_sofr.iloc[-1]
        obs_sofr = pd.Timestamp(eleg_sofr["effective_date"])
        conocido_sofr = pd.Timestamp(eleg_sofr["known_at"])
    else:
        obs_sofr = pd.NaT
        conocido_sofr = pd.NaT
    valor_volumen = panel_v3.loc[ultima_fecha, "SOFR_volumen_billones_usd"]
    filas.append({
        "grupo": "NYFED",
        "serie": "SOFR_NYFED",
        "nombre": "SOFR (NY Fed): volumen de contexto y doble verificación de tasa",
        "fuente": "Reserva Federal de Nueva York",
        "eslabon": "FONDEO",
        "frecuencia": "diaria",
        "unidades_panel": "miles de millones de USD (volumen)",
        "columna_panel": "SOFR_volumen_billones_usd",
        "ultima_observacion": str(obs_sofr.date()) if pd.notna(obs_sofr) else None,
        "conocido_en": str(conocido_sofr) if pd.notna(conocido_sofr) else None,
        "antiguedad_dias_observacion": int((ultima_fecha - obs_sofr).days) if pd.notna(obs_sofr) else None,
        "antiguedad_dias_conocido": int((corte.tz_localize(None).normalize() - conocido_sofr.tz_localize(None).normalize()).days) if pd.notna(conocido_sofr) else None,
        "ultimo_valor_panel": float(valor_volumen) if pd.notna(valor_volumen) else None,
        "hash_crudo": meta_sofr.get("hash"),
        "retrieved_at": meta_sofr.get("retrieved_at"),
        "notas": "Tasa verificada contra FRED; volumen solo contexto",
    })

    # NY Fed SRP/SRF
    meta_srp = nyfed.cargar_snapshot_srp()["metadata"]
    eleg_srp = srp_diario[pd.to_datetime(srp_diario["known_at"]) <= corte]
    if not eleg_srp.empty:
        eleg_srp = eleg_srp.sort_values("operation_date").iloc[-1]
        obs_srp = pd.Timestamp(eleg_srp["operation_date"])
        conocido_srp = pd.Timestamp(eleg_srp["known_at"])
    else:
        obs_srp = pd.NaT
        conocido_srp = pd.NaT
    filas.append({
        "grupo": "NYFED",
        "serie": "SRP_SRF",
        "nombre": "Uso del SRP/SRF: operaciones repo del NY Fed",
        "fuente": "Reserva Federal de Nueva York",
        "eslabon": "FONDEO",
        "frecuencia": "diaria",
        "unidades_panel": "millones de USD",
        "columna_panel": "SRP_uso_dia_millones, SRP_prom_4s_millones, SRP_max_4s_millones, SRP_max_4s_fecha",
        "ultima_observacion": str(obs_srp.date()) if pd.notna(obs_srp) else None,
        "conocido_en": str(conocido_srp) if pd.notna(conocido_srp) else None,
        "antiguedad_dias_observacion": int((ultima_fecha - obs_srp).days) if pd.notna(obs_srp) else None,
        "antiguedad_dias_conocido": int((corte.tz_localize(None).normalize() - conocido_srp.tz_localize(None).normalize()).days) if pd.notna(conocido_srp) else None,
        "ultimo_valor_panel": float(panel_v3.loc[ultima_fecha, "SRP_uso_dia_millones"]),
        "hash_crudo": meta_srp.get("hash"),
        "retrieved_at": meta_srp.get("retrieved_at"),
        "notas": "Solo operaciones Repo (SRP/SRF); Reverse Repo excluido; filtro en codigo",
    })

    # CFTC COT
    meta_cot = cftc.cargar_snapshot_cot()["metadata"]
    fila_cot = cftc.as_of_cot(cot, corte, zona)
    obs_cot = fila_cot["observation_date"]
    conocido_cot = fila_cot["known_at"]
    for campo, columna, etiqueta in (
        ("open_interest", "CO_OpenInterest", "COT: interés abierto S&P 500 Consolidated"),
        ("asset_mgr_net", "CO_AssetMgr_Net", "COT: neto Asset Managers S&P 500 Consolidated"),
        ("lev_funds_net", "CO_LevFunds_Net", "COT: neto Leveraged Funds S&P 500 Consolidated"),
    ):
        filas.append({
            "grupo": "CFTC",
            "serie": columna,
            "nombre": etiqueta,
            "fuente": "CFTC (TFF Futures Only, S&P 500 Consolidated)",
            "eslabon": "MERCADOS",
            "frecuencia": "semanal",
            "unidades_panel": "contratos",
            "columna_panel": columna,
            "ultima_observacion": str(obs_cot.date()) if pd.notna(obs_cot) else None,
            "conocido_en": str(conocido_cot) if pd.notna(conocido_cot) else None,
            "antiguedad_dias_observacion": int((ultima_fecha - obs_cot).days) if pd.notna(obs_cot) else None,
            "antiguedad_dias_conocido": int((corte.tz_localize(None).normalize() - conocido_cot.tz_localize(None).normalize()).days) if pd.notna(conocido_cot) else None,
            "ultimo_valor_panel": float(panel_v3.loc[ultima_fecha, columna]) if pd.notna(panel_v3.loc[ultima_fecha, columna]) else None,
            "hash_crudo": meta_cot.get("hash"),
            "retrieved_at": meta_cot.get("retrieved_at"),
            "notas": "Calendario CFTC: martes->viernes 15:30 ET (historico); desde 2026-12-14 lunes->miercoles y miercoles->viernes 15:30 ET; fechas atipicas permitidas en dia habil",
        })

    return pd.DataFrame(filas)


def _comparar_informe(
    panel_v3: pd.DataFrame,
    diag_v3: pd.DataFrame,
    cobertura: pd.DataFrame,
    reglas: dict,
    catalogo: dict,
) -> dict[str, Any]:
    from .report import generador as informe

    try:
        resultado = informe.generar_informe(
            panel_v3, diag_v3, cobertura, reglas=reglas, catalogo=catalogo
        )
    except Exception as exc:
        return {
            "ok": False, "md": "error", "html": "error", "hash_md": None,
            "detalle": f"no se pudo reconstruir el informe: {exc}",
        }

    def _comparar(ruta: Path, contenido: str) -> str:
        if not ruta.exists():
            return "sin_salida_previa"
        guardado = ruta.read_text(encoding="utf-8")
        return "coinciden" if guardado == contenido else "difieren"

    estado_md = _comparar(informe.INFORME_MD, resultado["markdown"])
    estado_html = _comparar(informe.INFORME_HTML, resultado["html"])
    hash_md = hashlib.sha256(resultado["markdown"].encode("utf-8")).hexdigest()
    ok = estado_md in {"coinciden", "sin_salida_previa"} and estado_html in {"coinciden", "sin_salida_previa"}
    detalle = (
        f"informe.md={estado_md}; informe.html={estado_html}; hash_md={hash_md[:12]}…"
    )
    return {"ok": ok, "md": estado_md, "html": estado_html, "hash_md": hash_md, "detalle": detalle}


def ejecutar_auditoria(
    panel_v3: pd.DataFrame | None = None,
    diag_v3: pd.DataFrame | None = None,
    reglas: dict | None = None,
    catalogo: dict | None = None,
    fuentes: dict | None = None,
    versiones: dict[str, pd.DataFrame] | None = None,
    comparar_procesados: bool = True,
) -> dict[str, Any]:
    catalogo = catalogo or cargar_catalogo()
    fuentes = fuentes or cargar_fuentes()
    reglas = reglas or diagnostico.cargar_reglas()
    zona = ZoneInfo(catalogo["zona_horaria"])
    checks: list[dict] = []

    crudos = auditar_crudos(catalogo, checks)

    if versiones is None:
        versiones = {codigo: fred.cargar_versiones(codigo, catalogo) for codigo in catalogo["series"]}
    if panel_v3 is None:
        panel_v3 = panel.construir_panel(catalogo, fuentes)
    if diag_v3 is None:
        diag_v3 = diagnostico.calcular_diagnostico(panel_v3, reglas)

    verificar_vintages(versiones, catalogo, zona, checks)

    cot = cftc.cargar_cot(fuentes)
    sofr_nyfed = nyfed.cargar_sofr(fuentes)
    srp_diario = nyfed.cargar_srp_diario(fuentes)
    verificar_doble_sofr(versiones, sofr_nyfed, checks)
    verificar_canario_futuro(versiones, cot, zona, checks)

    # Contrato del panel
    problemas_panel = []
    if not panel_v3.index.is_monotonic_increasing or panel_v3.index.has_duplicates:
        problemas_panel.append("indice no monotono o duplicado")
    if (panel_v3.index.dayofweek != 4).any():
        problemas_panel.append("hay filas que no son viernes")
    if panel_v3.empty:
        problemas_panel.append("panel vacio")
    if list(panel_v3.columns) != panel.COLUMNAS_ORDEN:
        problemas_panel.append("columnas/orden distintos de COLUMNAS_ORDEN")
    _check(checks, "Contrato de panel semanal (viernes, orden, sin duplicados)", not problemas_panel,
           f"{len(panel_v3)} filas; {panel_v3.index.min().date()} a {panel_v3.index.max().date()}; "
           f"{len(panel_v3.columns)} columnas" if not problemas_panel else "; ".join(problemas_panel))

    # Contrato del diagnostico
    fila = diag_v3.iloc[-1]
    fecha_ultima = str(pd.Timestamp(panel_v3.index[-1]).date())
    links = registro.ESLABONES_PUNTUAN
    problemas_diag = []
    if len(diag_v3) != len(panel_v3):
        problemas_diag.append("filas distintas al panel")
    if pd.isna(fila["luz"]):
        problemas_diag.append("luz vacia al ultimo corte")
    if pd.isna(fila["estado_global"]) or pd.isna(fila["pct_global"]):
        problemas_diag.append("global vacio al ultimo corte")
    for eslabon in links:
        if pd.isna(fila[f"{eslabon}_pct"]):
            problemas_diag.append(f"{eslabon}_pct vacio")
    _check(checks, "Contrato de diagnostico (luz, global y eslabones al ultimo corte)", not problemas_diag,
           f"{fecha_ultima}: luz={fila['luz']} global={fila['estado_global']} ({fila['pct_global']:.1%}); "
           f"debil={fila['eslabon_debil']}" if not problemas_diag else "; ".join(problemas_diag))

    # Comparacion con derivados guardados
    estado_panel, detalle_panel = ("no_comparado", "desactivado")
    estado_diag, detalle_diag = ("no_comparado", "desactivado")
    if comparar_procesados:
        estado_panel, detalle_panel = _comparar_procesado("weekly_panel.parquet", panel_v3)
        estado_diag, detalle_diag = _comparar_procesado("diagnostico.parquet", diag_v3)
        _check(checks, "Panel reconstruido coincide con data/processed", estado_panel in {"coinciden", "sin_salida_previa"},
               detalle_panel)
        _check(checks, "Diagnostico reconstruido coincide con data/processed", estado_diag in {"coinciden", "sin_salida_previa"},
               detalle_diag)

    cobertura = construir_cobertura(catalogo, panel_v3, versiones, sofr_nyfed, srp_diario, cot)
    problemas_cob = []
    if cobertura["serie"].duplicated().any():
        problemas_cob.append("series duplicadas")
    for columna in ("serie", "fuente", "eslabon", "unidades_panel", "ultima_observacion", "conocido_en", "hash_crudo", "retrieved_at"):
        if cobertura[columna].isna().any():
            problemas_cob.append(f"{columna} vacio")
    if (pd.to_numeric(cobertura["antiguedad_dias_observacion"], errors="coerce") < 0).any():
        problemas_cob.append("antiguedad negativa")
    _check(checks, "Cobertura completa (serie, fuente, unidades, fechas, hash)", not problemas_cob,
           f"{len(cobertura)} filas de cobertura; {cobertura['grupo'].nunique()} grupos" if not problemas_cob else "; ".join(problemas_cob))

    informe_estado = _comparar_informe(panel_v3, diag_v3, cobertura, reglas, catalogo)
    _check(checks, "Informe-clase reconstruido coincide con outputs", informe_estado["ok"], informe_estado["detalle"])

    resumen = diagnostico.resumen_ultimo(diag_v3, reglas)
    ok_global = all(c["estado"] == "PASS" for c in checks)
    return {
        "ok": ok_global,
        "checks": checks,
        "crudos": crudos,
        "cobertura": cobertura,
        "panel": panel_v3,
        "diag": diag_v3,
        "panel_hash": hash_dataframe(panel_v3),
        "diag_hash": hash_dataframe(diag_v3),
        "procesados": {"panel": estado_panel, "diagnostico": estado_diag, "detalle_panel": detalle_panel, "detalle_diag": detalle_diag},
        "resumen": resumen,
        "reglas": reglas,
        "catalogo": catalogo,
        "informe": informe_estado,
    }


def _md_tabla(tabla: pd.DataFrame) -> str:
    columnas = list(tabla.columns)
    lineas = ["| " + " | ".join(columnas) + " |", "|" + "|".join(["---"] * len(columnas)) + "|"]
    for _, fila in tabla.iterrows():
        celdas = []
        for col in columnas:
            valor = fila[col]
            if valor is None or (isinstance(valor, float) and pd.isna(valor)):
                celdas.append("-")
            elif isinstance(valor, (float, np.floating)):
                if abs(valor) >= 1000:
                    celdas.append(f"{valor:,.2f}")
                else:
                    celdas.append(f"{valor:.4g}")
            else:
                celdas.append(str(valor))
        lineas.append("| " + " | ".join(celdas) + " |")
    return "\n".join(lineas)


def generar_markdown(resultado: dict, generado_en: str | None = None) -> str:
    fecha = resultado["resumen"]["fecha"]
    generado_en = generado_en or f"datos al corte {fecha} (sin marca de ejecución)"
    checks = pd.DataFrame(resultado["checks"])
    n_ok = int((checks["estado"] == "PASS").sum())
    n_falla = int((checks["estado"] != "PASS").sum())
    cobertura = resultado["cobertura"].copy()
    cobertura_md = cobertura[[
        "serie", "eslabon", "frecuencia", "unidades_panel", "columna_panel",
        "ultima_observacion", "conocido_en", "antiguedad_dias_observacion", "ultimo_valor_panel", "hash_crudo",
    ]].copy()
    cobertura_md["hash_crudo"] = cobertura_md["hash_crudo"].astype(str).str[:12] + "…"
    resumen = resultado["resumen"]
    lineas = [
        "# Auditoría reproducible — ACUEDUCTO v3",
        "",
        f"Generado: {generado_en}",
        "Comando reproducible: `PYTHONPATH=src python3 -m acueducto_v3.auditoria`",
        "Sin red: reconstruye desde los crudos guardados y verifica hashes, contratos y coherencia.",
        "",
        "## Resultado global",
        "",
        f"- Controles PASS: **{n_ok}** | FALLA: **{n_falla}**",
        f"- Estado: **{'PASS' if resultado['ok'] else 'FALLA — se detiene'}**",
        f"- Panel: {len(resultado['panel'])} filas × {len(resultado['panel'].columns)} columnas; "
        f"hash `{resultado['panel_hash'][:16]}…`",
        f"- Diagnóstico: hash `{resultado['diag_hash'][:16]}…`",
        f"- Procesados: panel={resultado['procesados']['panel']} ({resultado['procesados']['detalle_panel']}); "
        f"diagnostico={resultado['procesados']['diagnostico']} ({resultado['procesados']['detalle_diag']})",
        f"- Informe-clase: md={resultado['informe']['md']}; html={resultado['informe']['html']}; "
        f"hash md `{(resultado['informe']['hash_md'] or '')[:16]}…`",
        "",
        "## Controles",
        "",
        _md_tabla(checks),
        "",
        "## Último diagnóstico reconstruido",
        "",
        f"- Fecha: {resumen['fecha']} | Luz: **{resumen['luz']}** | Global: **{resumen['estado_global']}**"
        + (f" ({resumen['pct_global']:.1%})" if resumen["pct_global"] is not None else ""),
        f"- Eslabón más débil: **{resumen['eslabon_debil']}**",
        "",
        "## Cobertura (último corte)",
        "",
        f"Última fecha de corte del panel: {resultado['panel'].index[-1].date()} 16:30 ET.",
        "",
        _md_tabla(cobertura_md),
        "",
        "La cobertura completa (hash largo, retrieved_at y notas) está en `outputs/cobertura.csv`.",
        "Las series lentas (China/BIS, FMI) muestran mayor antigüedad por su calendario real de publicación; no se rellenan.",
        "",
        "## Límites declarados",
        "",
    ]
    for tema, texto in LIMITES:
        lineas.append(f"- **{tema}:** {texto}")
    lineas.append("")
    return "\n".join(lineas)


def escribir_salidas(resultado: dict) -> tuple[Path, Path]:
    OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)
    AUDIT_DOC.write_bytes(generar_markdown(resultado).encode("utf-8"))
    resultado["cobertura"].to_csv(COVERAGE_CSV, index=False, lineterminator="\n")
    return AUDIT_DOC, COVERAGE_CSV


def main(argv: list[str] | None = None) -> int:
    try:
        resultado = ejecutar_auditoria()
        doc, csv_path = escribir_salidas(resultado)
    except Exception as exc:
        print(f"  FALLO AUDITORIA: {exc}")
        return 1
    fallas = [c for c in resultado["checks"] if c["estado"] != "PASS"]
    print(f"  AUDITORIA {'PASS' if resultado['ok'] else 'FALLA'}: "
          f"{len(resultado['checks']) - len(fallas)} PASS / {len(fallas)} FALLA -> {doc} y {csv_path}")
    if fallas:
        for c in fallas:
            print(f"    - FALLA {c['control']}: {c['detalle']}")
        return 1
    resumen = resultado["resumen"]
    print(f"  Ultimo corte {resumen['fecha']}: luz={resumen['luz']} global={resumen['estado_global']} "
          f"debil={resumen['eslabon_debil']}; cobertura={len(resultado['cobertura'])} filas")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
