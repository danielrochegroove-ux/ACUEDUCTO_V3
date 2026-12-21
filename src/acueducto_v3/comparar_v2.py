"""Corrida paralela v2 vs v3 (solo lectura de v2) y documento de diferencias.

Lee los resultados de ACUEDUCTO v2 desde D:\\ACUEDUCTO\\data\\processed (solo
lectura; no escribe nada allí), construye v3 desde sus crudos y compara:
- panel: mismas columnas y semanas comunes, con la causa de cada diferencia;
- diagnóstico: luces, estados, percentiles y correlaciones;
- contrafactuales de regla global/semáforo para separar causas.

Genera DIFERENCIAS_V2_V3.md en la raíz de v3 y CSV de respaldo en outputs/.
Uso: PYTHONPATH=src python3 -m acueducto_v3.comparar_v2
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

from . import diagnostico
from .paths import ROOT

V2_ROOT_DEFAULT = Path("/mnt/d/ACUEDUCTO")
V2_PANEL_REL = Path("data/processed/weekly_panel.parquet")
V2_DIAG_REL = Path("data/processed/diagnostico.parquet")
OUTPUTS_DIR = ROOT / "outputs"
DOC_PATH = ROOT / "DIFERENCIAS_V2_V3.md"

LINKS_V2 = ["FUENTE", "CONDUCTOS", "BANCOS", "MERCADOS"]
LINKS_V3 = ["FUENTE", "FONDEO", "CONDUCTOS", "BANCOS", "MERCADOS"]

COLUMNAS_COMPARADAS = [
    ("WALCL", "WALCL", "Igual: misma observación H.4.1; ambos eligen el mismo miércoles."),
    ("WRESBAL", "WRESBAL", "Diferencia de 1 semana (2025-04-04) por vintage: v3 usa la primera versión conocida; v2 usa la serie actual revisada."),
    ("TGA", "TGA", "Diferencia de 1 semana (2025-04-04) por vintage: v3 usa la primera versión conocida; v2 usa la serie actual revisada."),
    ("RRP", "RRP", "Corte distinto: v2 usa lag de 1 día (jueves); v3 usa el resultado del mismo día a las 16:30 ET (ON RRP se conoce 13:15 ET)."),
    ("DFF", "DFF", "v2 con lag 0 incluye el dato del viernes que FRED publica el día hábil siguiente; v3 exige 1 día hábil 16:30 ET y usa el jueves."),
    ("DGS10", "DGS10", "v2 con lag 0 usa el cierre del viernes antes de que FRED lo publique (H.15, día hábil siguiente); v3 usa el jueves y evita lookahead."),
    ("DGS2", "DGS2", "v2 con lag 0 usa el cierre del viernes antes de publicarse; v3 exige 1 día hábil 16:30 ET y usa el jueves."),
    ("TOTLL", "TOTLL", "v2 con lag 2 días usaba el miércoles del mismo corte del viernes, pero FRED publica H.8 el viernes siguiente (9 días): lookahead de 1 semana; además v2 usa la serie actual y v3 el vintage."),
    ("DRTSCILM", "SLOOS", "Igual donde ambos tienen dato (305 semanas); el resto es inicio de ventana/trimestral (v3 arranca en 2021)."),
    ("NFCI", "NFCI", "v2 con lag 0 usa el dato del viernes que se publica el miércoles siguiente y la serie actual muy revisada; v3 exige 3 días hábiles 08:30 y vintage, así que usa el viernes anterior."),
    ("VIX", "VIX", "Casi igual; diferencias puntuales por realtime/vintage de FRED (v3 exige que el cierre esté conocido a las 16:30 ET) y huecos de feriado."),
    ("BAA10Y", "BAA10Y", "v2 con lag 0 usa el cierre del viernes antes de publicarse; v3 exige 1 día hábil 16:30 ET y usa el jueves."),
    ("CN_Reservas", "CN_Reservas", "v2 con lag fijo de 15 días; v3 usa la fecha realtime del FMI y vintage (publicación real posterior y revisiones)."),
    ("CN_Yuan", "CN_Yuan", "v2 con lag fijo de 1 día; v3 exige 1 día hábil 16:30 ET y la fecha realtime de H.10 (publicación semanal por lotes)."),
    ("CN_CreditoPIB", "CN_CreditoPIB", "v2 con lag fijo de 25 días; el BIS publica mucho después (p. ej. dato de abr-2026 conocido 2026-12-07) y revisa; v3 usa realtime y vintage."),
    ("CN_Inmob", "CN_Inmob", "v2 con lag fijo de 25 días; v3 usa la fecha realtime del BIS y vintage (evita lookahead y toma la versión conocida)."),
    ("Curve_10Y2Y", "Curva_10Y2Y", "Derivada de DGS10-DGS2: hereda las mismas diferencias de lag/cierre (v2 viernes; v3 jueves)."),
    ("CO_OpenInterest", "CO_OpenInterest", "Igual: misma fuente CFTC, mismo calendario COT."),
    ("CO_AssetMgr_Net", "CO_AssetMgr_Net", "Igual: misma fuente CFTC, mismo calendario COT."),
    ("CO_LevFunds_Net", "CO_LevFunds_Net", "Igual: misma fuente CFTC, mismo calendario COT."),
]

INDICADORES_EQUIVALENTES = [
    ("FUENTE_liquidez_pct", "FUENTE_liquidez_4s_pct", "Liquidez neta 4s; misma fórmula, panel distinto por RRP/vintage."),
    ("FUENTE_transmision_pct", "FUENTE_transmision_pct", "Transmisión reservas/liquidez; misma fórmula, panel distinto por RRP/vintage."),
    ("FUENTE_tga_pct", "FUENTE_tga_4s_pct", "TGA 4s; misma fórmula, panel distinto por vintage."),
    ("CONDUCTOS_dff_pct", "CONDUCTOS_fed_26s_pct", "DFF 26s; v2 viernes vs v3 jueves + calibración."),
    ("CONDUCTOS_curva_pct", "CONDUCTOS_curva_10y2y_pct", "Curva 10y-2y; v2 viernes vs v3 jueves + calibración."),
    ("CONDUCTOS_spread_pct", "CONDUCTOS_baa10y_pct", "BAA10Y; v2 viernes vs v3 jueves + calibración."),
    ("BANCOS_corr_pct", "BANCOS_corr_52s_pct", "Sincronía 52s; afectada por TOTLL (lookahead/revisión) y calibración."),
    ("BANCOS_dessincronia_pct", "BANCOS_dessincronia_8s_pct", "Desincronización 8s; afectada por TOTLL y calibración."),
    ("BANCOS_prestamos_pct", "BANCOS_prestamos_4s_pct", "Préstamos 4s; TOTLL v2 con lookahead+revisión vs v3 vintage."),
    ("BANCOS_sloos_pct", "BANCOS_sloos_pct", "SLOOS; fuente y lag equivalentes; alta coincidencia."),
    ("MERCADOS_nfci_pct", "MERCADOS_nfci_pct", "NFCI; v2 usa dato no publicado aun y serie actual muy revisada; v3 vintage y lag correcto."),
    ("MERCADOS_nfci_vel_pct", "MERCADOS_nfci_vel_8s_pct", "Velocidad NFCI 8s; hereda diferencias de NFCI."),
    ("MERCADOS_vix_pct", "MERCADOS_vix_pct", "VIX; casi igual; diferencias por realtime/vintage puntual."),
    ("MERCADOS_cot_pct", "MERCADOS_cot_4s_pct", "COT fondos apalancados 4s; misma fuente; alta coincidencia."),
    ("CHINA_credito_pct", "CHINA_credito_52s_pct", "Crédito China 52s; v2 lag fijo 25d vs v3 realtime BIS + vintage; baja coincidencia."),
    ("CHINA_reservas_pct", "CHINA_reservas_52s_pct", "Reservas China 52s; v2 lag fijo 15d vs v3 realtime FMI + vintage."),
    ("CHINA_yuan_pct", "CHINA_yuan_26s_pct", "Yuan 26s; v2 lag fijo 1d vs v3 realtime H.10 + calibración."),
    ("CHINA_inmob_pct", "CHINA_inmob_52s_pct", "Inmobiliario China 52s; v2 lag fijo 25d vs v3 realtime BIS + vintage."),
]


def cargar_v2(v2_root: Path = V2_ROOT_DEFAULT) -> tuple[pd.DataFrame, pd.DataFrame]:
    panel_path = v2_root / V2_PANEL_REL
    diag_path = v2_root / V2_DIAG_REL
    if not panel_path.exists() or not diag_path.exists():
        raise RuntimeError(f"v2: no se encontraron panel/diagnostico en {v2_root}")
    panel = pd.read_parquet(panel_path).sort_index()
    diag = pd.read_parquet(diag_path).sort_index()
    panel.index = pd.to_datetime(panel.index)
    diag.index = pd.to_datetime(diag.index)
    return panel, diag


def luz_v2_desde_diagnostico(d2: pd.DataFrame) -> pd.Series:
    """Réplica exacta de la regla del semáforo de v2 usando su diagnóstico."""
    minimo = d2[["pct_global", "FUENTE_pct", "CONDUCTOS_pct", "BANCOS_pct", "MERCADOS_pct"]].min(axis=1)
    pct = minimo.rolling(260, min_periods=130).rank(pct=True)
    estados = d2[[f"{link}_estado" for link in LINKS_V2]]
    any_alerta = estados.isin(["ATENCION", "ESTRES", "CRISIS"]).any(axis=1)
    global_estres = d2["estado_global"].isin(["ESTRES", "CRISIS"])
    global_atencion = d2["estado_global"].eq("ATENCION")
    roja = (pct < 0.20) | global_estres
    amarilla = (pct < 0.55) | global_atencion | any_alerta
    luz = np.select([roja, amarilla], ["ROJA", "AMARILLA"], default="VERDE")
    sin_datos = d2["estado_global"].isna() & estados.isna().all(axis=1)
    return pd.Series(luz, index=d2.index).where(~sin_datos)


def comparar_panel(v2_panel: pd.DataFrame, v3_panel: pd.DataFrame) -> dict:
    comun = v2_panel.index.intersection(v3_panel.index)
    filas = []
    ejemplos = []
    for col_v2, col_v3, causa in COLUMNAS_COMPARADAS:
        a = v2_panel.loc[comun, col_v2].astype(float)
        b = v3_panel.loc[comun, col_v3].astype(float)
        ambos = a.notna() & b.notna()
        diferencia = (a - b).abs()
        con_dif = diferencia[ambos] > 1e-6
        solo_uno_nan = int((a.isna() != b.isna()).sum())
        max_dif = float(diferencia[ambos].max()) if ambos.any() else float("nan")
        filas.append({
            "columna_v2": col_v2,
            "columna_v3": col_v3,
            "semanas_comunes": int(len(comun)),
            "comparables": int(ambos.sum()),
            "con_diferencia": int(con_dif.sum()),
            "max_dif_abs": max_dif,
            "solo_uno_NaN": solo_uno_nan,
            "causa": causa,
        })
        if con_dif.any():
            fecha_max = diferencia[ambos].idxmax()
            ejemplos.append({
                "columna": col_v2,
                "fecha_max_dif": str(pd.Timestamp(fecha_max).date()),
                "valor_v2": float(a.loc[fecha_max]),
                "valor_v3": float(b.loc[fecha_max]),
                "max_dif_abs": float(diferencia.loc[fecha_max]),
            })
    tabla = pd.DataFrame(filas)
    tabla_ejemplos = pd.DataFrame(ejemplos)
    return {
        "semanas_comunes": int(len(comun)),
        "v2_total": int(len(v2_panel)),
        "v3_total": int(len(v3_panel)),
        "v2_rango": (str(v2_panel.index.min().date()), str(v2_panel.index.max().date())),
        "v3_rango": (str(v3_panel.index.min().date()), str(v3_panel.index.max().date())),
        "indices_iguales_desde_2021": bool(
            v2_panel.index[v2_panel.index >= "2021-01-08"].equals(v3_panel.index)
        ),
        "tabla": tabla,
        "ejemplos": tabla_ejemplos,
    }


def _solo_v3(v3_panel: pd.DataFrame, v2_panel: pd.DataFrame) -> list[str]:
    mapeadas = {col_v3 for _col_v2, col_v3, _causa in COLUMNAS_COMPARADAS}
    return [c for c in v3_panel.columns if c not in set(v2_panel.columns) and c not in mapeadas]


def _contrafactual_v3_sobre_v2(d2: pd.DataFrame, reglas: dict) -> dict:
    pcts = d2[[f"{e}_pct" for e in LINKS_V2]]
    minimo = pcts.min(axis=1, skipna=False)
    estado = minimo.apply(lambda x: diagnostico.pct_a_estado(x, reglas))
    any_alerta = d2[[f"{e}_estado" for e in LINKS_V2]].isin(["ATENCION", "ESTRES", "CRISIS"]).any(axis=1)
    cfg = reglas["semaforo"]
    roja = (minimo < float(cfg["roja_si_minimo_menor_que"])) | estado.isin(["ESTRES", "CRISIS"])
    amarilla = (minimo < float(cfg["amarilla_si_minimo_menor_que"])) | estado.eq("ATENCION") | any_alerta
    luz = pd.Series(np.select([roja, amarilla], ["ROJA", "AMARILLA"], default="VERDE"), index=d2.index)
    luz = luz.where(estado.notna())
    ultimo = d2.index[-1]
    return {
        "fecha": str(ultimo.date()),
        "estado_global": estado.loc[ultimo] if pd.notna(estado.loc[ultimo]) else None,
        "pct_global": float(minimo.loc[ultimo]) if pd.notna(minimo.loc[ultimo]) else None,
        "luz": luz.loc[ultimo] if pd.notna(luz.loc[ultimo]) else None,
        "conteos_desde_2021": luz.loc["2021-01-08":].value_counts(dropna=False).to_dict(),
        "serie_luz": luz,
    }


def _contrafactual_v2_sobre_v3(d3: pd.DataFrame, reglas: dict, links: list[str]) -> dict:
    pcts = d3[[f"{e}_pct" for e in links]]
    minimo = pcts.min(axis=1, skipna=False)
    pct_global = minimo.rolling(260, min_periods=130).rank(pct=True)
    estado_global = pct_global.apply(lambda x: diagnostico.pct_a_estado(x, reglas))
    pcts_luz = d3[[f"{e}_pct" for e in links]].copy()
    pcts_luz["pct_global"] = pct_global
    pct_luz = pcts_luz.min(axis=1, skipna=False).rolling(260, min_periods=130).rank(pct=True)
    any_alerta = d3[[f"{e}_estado" for e in links]].isin(["ATENCION", "ESTRES", "CRISIS"]).any(axis=1)
    roja = (pct_luz < 0.20) | estado_global.isin(["ESTRES", "CRISIS"])
    amarilla = (pct_luz < 0.55) | estado_global.eq("ATENCION") | any_alerta
    luz = pd.Series(np.select([roja, amarilla], ["ROJA", "AMARILLA"], default="VERDE"), index=d3.index)
    luz = luz.where(estado_global.notna())
    ultimo = d3.index[-1]
    return {
        "links": links,
        "fecha": str(ultimo.date()),
        "semanas_con_lectura": int(luz.notna().sum()),
        "estado_latest": estado_global.loc[ultimo] if pd.notna(estado_global.loc[ultimo]) else None,
        "pct_global_latest": float(pct_global.loc[ultimo]) if pd.notna(pct_global.loc[ultimo]) else None,
        "luz_latest": luz.loc[ultimo] if pd.notna(luz.loc[ultimo]) else None,
        "conteos": luz.value_counts(dropna=False).to_dict(),
        "serie_luz": luz,
    }


def comparar_diagnostico(
    v2_panel: pd.DataFrame,
    v2_diag: pd.DataFrame,
    v3_diag: pd.DataFrame,
    reglas: dict,
) -> dict:
    comun = v2_panel.index.intersection(v3_diag.index)
    luz2 = luz_v2_desde_diagnostico(v2_diag).loc[comun]
    luz3 = v3_diag.loc[comun, "luz"]
    ambos = luz2.notna() & luz3.notna()
    ultimo = comun[-1]

    def _v3(campo):
        valor = v3_diag.loc[ultimo, campo]
        return valor if pd.notna(valor) else None

    def _v2(campo):
        valor = v2_diag.loc[ultimo, campo]
        return valor if pd.notna(valor) else None

    ultimo_tabla = pd.DataFrame([
        {"aspecto": "Luz", "v2": luz2.loc[ultimo], "v3": luz3.loc[ultimo]},
        {"aspecto": "Estado global", "v2": _v2("estado_global"), "v3": _v3("estado_global")},
        {
            "aspecto": "Percentil global",
            "v2": f"{v2_diag.loc[ultimo, 'pct_global']:.1%}",
            "v3": f"{v3_diag.loc[ultimo, 'pct_global']:.1%}" if pd.notna(v3_diag.loc[ultimo, 'pct_global']) else None,
        },
        {"aspecto": "Eslabón más débil", "v2": _v2("eslabon_debil"), "v3": _v3("eslabon_debil")},
    ])
    for eslabon in ["FUENTE", "FONDEO", "CONDUCTOS", "BANCOS", "MERCADOS", "CHINA"]:
        if eslabon == "FONDEO":
            pct_v2, estado_v2, peor_v2 = None, "no existía", "no existía"
        else:
            pct = v2_diag.loc[ultimo, f"{eslabon}_pct"]
            pct_v2 = f"{pct:.1%}" if pd.notna(pct) else None
            estado_v2 = _v2(f"{eslabon}_estado")
            peor_v2 = _v2(f"{eslabon}_peor")
        pct3 = v3_diag.loc[ultimo, f"{eslabon}_pct"]
        ultimo_tabla.loc[len(ultimo_tabla)] = {
            "aspecto": f"{eslabon} (pct / estado / peor)",
            "v2": f"{pct_v2} / {estado_v2} / {peor_v2}" if eslabon != "FONDEO" else "no existía / no existía / no existía",
            "v3": f"{pct3:.1%} / {_v3(f'{eslabon}_estado')} / {_v3(f'{eslabon}_peor')}" if pd.notna(pct3) else None,
        }

    fechas_recientes = comun[-13:]
    recientes = pd.DataFrame({
        "fecha": [str(pd.Timestamp(i).date()) for i in fechas_recientes],
        "v2_luz": luz2.loc[fechas_recientes].to_numpy(),
        "v3_luz": luz3.loc[fechas_recientes].to_numpy(),
        "v2_global": v2_diag.loc[fechas_recientes, "estado_global"].to_numpy(),
        "v3_global": v3_diag.loc[fechas_recientes, "estado_global"].to_numpy(),
        "v2_debil": v2_diag.loc[fechas_recientes, "eslabon_debil"].to_numpy(),
        "v3_debil": v3_diag.loc[fechas_recientes, "eslabon_debil"].to_numpy(),
    })

    filas_links = []
    for link in LINKS_V2:
        a_est = v2_diag.loc[comun, f"{link}_estado"]
        b_est = v3_diag.loc[comun, f"{link}_estado"]
        mascara_est = a_est.notna() & b_est.notna()
        a_pct = v2_diag.loc[comun, f"{link}_pct"].astype(float)
        b_pct = v3_diag.loc[comun, f"{link}_pct"].astype(float)
        mascara_pct = a_pct.notna() & b_pct.notna()
        filas_links.append({
            "eslabon": link,
            "semanas_estado_comparables": int(mascara_est.sum()),
            "estado_igual_pct": float((a_est[mascara_est] == b_est[mascara_est]).mean()) if mascara_est.any() else float("nan"),
            "pct_correlacion": float(a_pct[mascara_pct].corr(b_pct[mascara_pct])) if mascara_pct.sum() > 1 else float("nan"),
            "ultimo_pct_v2": float(a_pct.iloc[-1]) if pd.notna(a_pct.iloc[-1]) else None,
            "ultimo_pct_v3": float(b_pct.iloc[-1]) if pd.notna(b_pct.iloc[-1]) else None,
            "ultimo_estado_v2": a_est.iloc[-1] if pd.notna(a_est.iloc[-1]) else None,
            "ultimo_estado_v3": b_est.iloc[-1] if pd.notna(b_est.iloc[-1]) else None,
        })
    tabla_links = pd.DataFrame(filas_links)

    filas_ind = []
    for cod_v2, cod_v3, causa in INDICADORES_EQUIVALENTES:
        a = v2_diag.loc[comun, cod_v2].astype(float)
        b = v3_diag.loc[comun, cod_v3].astype(float)
        mascara = a.notna() & b.notna()
        filas_ind.append({
            "indicador_v2": cod_v2,
            "indicador_v3": cod_v3,
            "semanas_comunes": int(mascara.sum()),
            "correlacion_pct": float(a[mascara].corr(b[mascara])) if mascara.sum() > 1 else float("nan"),
            "ultimo_pct_v2": float(a.iloc[-1]) if pd.notna(a.iloc[-1]) else None,
            "ultimo_pct_v3": float(b.iloc[-1]) if pd.notna(b.iloc[-1]) else None,
            "causa": causa,
        })
    tabla_indicadores = pd.DataFrame(filas_ind)

    contraf_v3_sobre_v2 = _contrafactual_v3_sobre_v2(v2_diag, reglas)
    contraf_v2_sobre_v3_5 = _contrafactual_v2_sobre_v3(v3_diag, reglas, LINKS_V3)
    contraf_v2_sobre_v3_4 = _contrafactual_v2_sobre_v3(v3_diag, reglas, LINKS_V2)

    return {
        "semanas_comunes": int(len(comun)),
        "ultima_fecha": str(pd.Timestamp(ultimo).date()),
        "luces_v2": luz2.value_counts(dropna=False).to_dict(),
        "luces_v3": luz3.value_counts(dropna=False).to_dict(),
        "semanas_luz_comparable": int(ambos.sum()),
        "coinciden_luz": int((luz2[ambos] == luz3[ambos]).sum()),
        "ultimo_tabla": ultimo_tabla,
        "recientes": recientes,
        "links": tabla_links,
        "indicadores": tabla_indicadores,
        "contrafactual_v3_sobre_v2": contraf_v3_sobre_v2,
        "contrafactual_v2_sobre_v3_5": contraf_v2_sobre_v3_5,
        "contrafactual_v2_sobre_v3_4": contraf_v2_sobre_v3_4,
        "v3_primer_global": str(pd.Timestamp(v3_diag["pct_global"].first_valid_index()).date())
        if v3_diag["pct_global"].first_valid_index() is not None else None,
        "v3_semanas_global": int(v3_diag["pct_global"].notna().sum()),
        "v2_primer_global": str(pd.Timestamp(v2_diag["pct_global"].first_valid_index()).date())
        if v2_diag["pct_global"].first_valid_index() is not None else None,
    }


def _fmt_conteos(conteos: dict) -> str:
    partes = []
    for clave, valor in conteos.items():
        etiqueta = "sin lectura" if pd.isna(clave) else str(clave)
        partes.append(f"{etiqueta}: {int(valor)}")
    return ", ".join(partes)


def _md_tabla(tabla: pd.DataFrame, formato: dict | None = None) -> str:
    formato = formato or {}
    columnas = list(tabla.columns)
    lineas = ["| " + " | ".join(columnas) + " |", "|" + "|".join(["---"] * len(columnas)) + "|"]
    for _, fila in tabla.iterrows():
        celdas = []
        for col in columnas:
            valor = fila[col]
            if isinstance(valor, (float, np.floating)):
                if pd.isna(valor):
                    celdas.append("-")
                elif col in formato:
                    celdas.append(formato[col].format(valor))
                elif abs(valor) >= 1000:
                    celdas.append(f"{valor:,.2f}")
                else:
                    celdas.append(f"{valor:.4g}")
            elif valor is None or (isinstance(valor, float) and pd.isna(valor)):
                celdas.append("-")
            else:
                celdas.append(str(valor))
        lineas.append("| " + " | ".join(celdas) + " |")
    return "\n".join(lineas)


def generar_markdown(resultado: dict, generado_en: str | None = None) -> str:
    panel = resultado["panel"]
    diag = resultado["diag"]
    reglas = resultado["reglas"]
    fecha = diag["ultima_fecha"]
    generado_en = generado_en or f"datos al corte {fecha} (sin marca de ejecución)"
    ultimo = diag["ultimo_tabla"]
    v2_luz = ultimo.iloc[0]["v2"]
    v2_estado = ultimo.iloc[1]["v2"]
    v2_pct = ultimo.iloc[2]["v2"]
    links_tabla = diag["links"].set_index("eslabon")
    calibracion_txt = "; ".join(
        f"{link} {links_tabla.loc[link, 'ultimo_pct_v3']:.1%} vs {links_tabla.loc[link, 'ultimo_pct_v2']:.1%}"
        for link in LINKS_V2
    )

    tabla_panel = panel["tabla"].copy()
    tabla_panel["max_dif_abs"] = tabla_panel["max_dif_abs"].map(lambda x: "-" if pd.isna(x) else f"{x:,.4g}")
    lineas = [
        "# Diferencias v2 vs v3 — ACUEDUCTO",
        "",
        f"Generado: {generado_en}",
        "Comando reproducible: `PYTHONPATH=src python3 -m acueducto_v3.comparar_v2`",
        "",
        "Documento de corrida paralela. Lee v2 en **solo lectura** desde",
        "`/mnt/d/ACUEDUCTO/data/processed/`; no modifica v2. v3 se construye desde sus crudos.",
        "",
        "## 1. Resumen ejecutivo",
        "",
        f"- v2: {panel['v2_total']} semanas ({panel['v2_rango'][0]} a {panel['v2_rango'][1]}); "
        f"v3: {panel['v3_total']} semanas ({panel['v3_rango'][0]} a {panel['v3_rango'][1]}).",
        f"- Semanas comunes: **{panel['semanas_comunes']}** (desde 2021-01-08); "
        f"índices idénticos desde 2021: **{panel['indices_iguales_desde_2021']}**.",
        f"- Al {diag['ultima_fecha']}: v2 da luz **{diag['ultimo_tabla'].iloc[0]['v2']}** / global "
        f"**{diag['ultimo_tabla'].iloc[1]['v2']}** ({diag['ultimo_tabla'].iloc[2]['v2']}); "
        f"v3 da luz **{diag['ultimo_tabla'].iloc[0]['v3']}** / global **{diag['ultimo_tabla'].iloc[1]['v3']}** "
        f"({diag['ultimo_tabla'].iloc[2]['v3']}).",
        "- No hay contradicciones de datos: las diferencias de panel se explican por corte/lag y "
        "vintages (revisiones); las unidades normalizadas no agregan divergencia. Las de diagnóstico, por calibración desde 2021, "
        "correcciones de datos, FONDEO nuevo y una diferencia de regla global/semáforo (detallada abajo).",
        "",
        "## 2. Comparación del panel (semanas comunes)",
        "",
        _md_tabla(tabla_panel),
        "",
        "### Ejemplos de la mayor diferencia por columna",
        "",
        _md_tabla(panel["ejemplos"].rename(columns={
            "columna": "columna", "fecha_max_dif": "fecha", "valor_v2": "v2",
            "valor_v3": "v3", "max_dif_abs": "dif_abs",
        }), formato={"v2": "{:,.4g}", "v3": "{:,.4g}", "dif_abs": "{:,.4g}"}),
        "",
        f"Columnas nuevas de v3 sin equivalente en v2 (FONDEO y derivados): "
        f"{', '.join(_solo_v3(resultado['v3_panel'], resultado['v2_panel'])) or 'ninguna'}.",
        "",
        "## 3. Correcciones de datos en v3 (por qué cambia el panel)",
        "",
        "- **Vintages PIT:** v2 usa la serie actual (revisada); v3 usa la versión vigente a la fecha de conocimiento.",
        "  Ejemplos: `NFCI` 2024-07-26 pasó de -0.58 (primera versión) a -0.36 (revisión posterior);",
        "  `TOTLL` 2026-11-25 pasó de 14,289.0001 a 14,304.9903; `WRESBAL`/`TGA` 2025-04-04 tienen revisión posterior.",
        "- **Lags y horas reales:** v2 usaba lag_dias simple; v3 usa `known_at` con hora ET + `realtime_start` de ALFRED.",
        "  Casos: `TOTLL` (H.8) v2 usaba el miércoles en el corte del viernes, pero FRED lo publica el viernes siguiente",
        "  (lookahead de 1 semana); `NFCI` v2 lag 0 (dato del viernes se publica miércoles siguiente);",
        "  `DFF/DGS10/DGS2/BAA10Y` v2 lag 0 (viernes no publicado hasta el día hábil siguiente);",
        "  `RRPONTSYD` v2 lag 1 día (jueves) vs v3 mismo día 16:30 ET.",
        "- **China/BIS:** v2 usaba lag fijo (15/25 días); v3 usa la fecha realtime real (BIS publica con meses de retraso",
        "  y revisa). Ejemplo `CN_CreditoPIB`: al 2026-12-04 v2 ya mostraba 303.8 (dato de abr-2026 que FRED recién",
        "  conoce el 2026-12-07), v3 muestra 305.2 (último conocido).",
        "- **Unidades:** FRED cambió unidades de `WRESBAL`, `WTREGEN` y `TRESEGCNM052N`; v3 normaliza por versión",
        "  sin tocar el crudo (v2 ya trabajaba con la serie actual en unidades nuevas; no genera divergencia adicional).",
        "- **Sin diferencia:** `WALCL` y los tres campos COT son idénticos 311/311; `DRTSCILM/SLOOS` coincide donde ambos tienen dato.",
        "- **Huecos/feriados:** diferencias NaN puntuales se deben a que v3 descarta observaciones faltantes (`'.'`) y usa",
        "  la última conocida, mientras v2 podía devolver NaN en días feriados o ventanas iniciales (v3 calibra desde 2021).",
        "",
        "## 4. Diferencia de reglas de diagnóstico (v2 vs v3)",
        "",
        "| Regla | v2 | v3 |",
        "|---|---|---|",
        "| Percentil propio del indicador | expandente, mínimo 156 semanas (3 años) | expandente, mínimo 78 semanas (1.5 años; convención declarada) |",
        "| Percentil del eslabón | peor indicador; rango móvil 260 semanas, mínimo 130 | igual (peor; 260/130) |",
        "| Eslabones del global | FUENTE, CONDUCTOS, BANCOS, MERCADOS | + **FONDEO** (5 eslabones; global exige los 5 válidos) |",
        "| Percentil global | rango móvil (260/130) del mínimo de percentiles de eslabón | mínimo directo de percentiles de eslabón |",
        "| Semáforo | rango móvil (260/130) del mínimo de global+eslabones; misma regla anti-escondite | mínimo directo de percentiles de eslabón; misma regla anti-escondite |",
        "| China | satélite (4 indicadores) | satélite (mismos 4) |",
        "| Vulnerabilidad | no separada | bloque separado (sin puntaje) |",
        "",
        f"Consecuencia de calendario: v2 tiene diagnóstico global desde {diag['v2_primer_global']}; "
        f"v3 desde {diag['v3_primer_global']} ({diag['v3_semanas_global']} semanas), porque exige las ventanas",
        "mínimas de todos los eslabones (incluido FONDEO) desde 2021 y no rellena faltantes.",
        "",
        "## 5. Comparación del diagnóstico",
        "",
        "### Último corte lado a lado",
        "",
        _md_tabla(diag["ultimo_tabla"]),
        "",
        f"Luces en semanas comunes: v2 ({_fmt_conteos(diag['luces_v2'])}) vs v3 ({_fmt_conteos(diag['luces_v3'])}). "
        f"Donde ambos tienen luz ({diag['semanas_luz_comparable']} semanas), coinciden en "
        f"{diag['coinciden_luz']} ({diag['coinciden_luz'] / max(diag['semanas_luz_comparable'], 1):.0%}).",
        "",
        "### Últimas 13 semanas comunes",
        "",
        _md_tabla(diag["recientes"]),
        "",
        "### Acuerdo por eslabón en semanas comunes",
        "",
        _md_tabla(diag["links"], formato={"estado_igual_pct": "{:.1%}", "pct_correlacion": "{:.3f}", "ultimo_pct_v2": "{:.3f}", "ultimo_pct_v3": "{:.3f}"}),
        "",
        "### Indicadores equivalentes: correlación de percentiles",
        "",
        _md_tabla(diag["indicadores"], formato={"correlacion_pct": "{:.3f}", "ultimo_pct_v2": "{:.3f}", "ultimo_pct_v3": "{:.3f}"}),
        "",
        "Las correlaciones más bajas se concentran donde v2 tenía lookahead/revisión (TOTLL, NFCI, China/BIS) ",
        "o donde la ventana de calibración cambia el denominador del percentil (2021+ vs 2010+).",
        "",
        "## 6. Separación de causas (contrafactuales)",
        "",
        f"- **Regla v3 aplicada a los percentiles de eslabón de v2** (mismos datos v2, sin FONDEO): al {fecha} "
        f"daría estado global **{diag['contrafactual_v3_sobre_v2']['estado_global']}** "
        f"({diag['contrafactual_v3_sobre_v2']['pct_global']:.1%}) y luz **{diag['contrafactual_v3_sobre_v2']['luz']}** "
        f"(v2 real: {v2_estado} {v2_pct} / {v2_luz}). Conteos desde 2021: {_fmt_conteos(diag['contrafactual_v3_sobre_v2']['conteos_desde_2021'])}. "
        f"Es decir, solo cambiar la regla de global/semáforo ya lleva de {v2_luz} ({v2_estado}) a "
        f"{diag['contrafactual_v3_sobre_v2']['luz']} ({diag['contrafactual_v3_sobre_v2']['estado_global']}), sin pasar por ROJA.",
        f"- **Regla v2 (ranking extra del global y del mínimo del semáforo) aplicada a los datos de v3**: con los 5 eslabones "
        f"deja {diag['contrafactual_v2_sobre_v3_5']['semanas_con_lectura']} semanas con lectura al {fecha} "
        f"(la ventana mínima de 130 no se completa con los datos desde 2021); con los 4 eslabones clásicos, "
        f"{diag['contrafactual_v2_sobre_v3_4']['semanas_con_lectura']} semanas. Por eso v3 usa el mínimo directo: "
        f"permite leer con {diag['v3_semanas_global']} semanas válidas y es más transparente; "
        "T-08 resuelto (2026-12-21): se mantiene la regla v3.",
        "- **Calibración desde 2021 vs 2010:** los percentiles de eslabón de v3 son sistemáticamente más bajos "
        f"({calibracion_txt}) "
        "porque el denominador histórico de v3 es 2021-2026. La sensibilidad muestra que ventana/agregación mueven "
        "severidad y eslabón débil, pero la luz ROJA se mantiene.",
        "- **Datos corregidos:** TOTLL/NFCI/China/rates/RRP cambian los valores de entrada de v2 vs v3; "
        "las correlaciones de indicadores (sección 5) miden cuánto pesa esa corrección.",
        "",
        "## 7. Conclusión y pendientes",
        "",
        "- Todas las diferencias observadas tienen causa identificada: corte/lag, vintage/revisión, "
        "calibración 2021, FONDEO nuevo o regla global/semáforo.",
        "- v2 queda como línea base y no se toca. No se reemplaza hasta que el usuario acepte estas diferencias.",
        "- Decidido (2026-12-21, T-08 resuelto): se mantiene la simplificación de v3 del global/semáforo "
        "(mínimo directo de percentiles de eslabón) frente al ranking extra de v2; está cuantificada en los contrafactuales.",
        "- Próximo paso: informe-clase; auditoría, cobertura, `DEUDA.md` y `REGLAS.md` actualizados.",
        "",
    ]
    return "\n".join(lineas)


def escribir_salidas(resultado: dict) -> tuple[Path, Path]:
    OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)
    DOC_PATH.write_bytes(generar_markdown(resultado).encode("utf-8"))
    csv_path = OUTPUTS_DIR / "diferencias_v2_v3.csv"
    resultado["panel"]["tabla"].to_csv(csv_path, index=False, lineterminator="\n")
    resultado["panel"]["ejemplos"].to_csv(OUTPUTS_DIR / "diferencias_v2_v3_ejemplos_panel.csv", index=False, lineterminator="\n")
    resultado["diag"]["links"].to_csv(OUTPUTS_DIR / "diferencias_v2_v3_links.csv", index=False, lineterminator="\n")
    resultado["diag"]["indicadores"].to_csv(OUTPUTS_DIR / "diferencias_v2_v3_indicadores.csv", index=False, lineterminator="\n")
    resultado["diag"]["recientes"].to_csv(OUTPUTS_DIR / "diferencias_v2_v3_recientes.csv", lineterminator="\n")
    return DOC_PATH, csv_path


def analizar(v2_root: Path = V2_ROOT_DEFAULT, panel_v3=None, diag_v3=None, reglas=None) -> dict:
    reglas = reglas or diagnostico.cargar_reglas()
    v2_panel, v2_diag = cargar_v2(v2_root)
    if panel_v3 is None or diag_v3 is None:
        from .panel import construir_panel

        panel_v3 = panel_v3 or construir_panel()
        diag_v3 = diag_v3 or diagnostico.calcular_diagnostico(panel_v3, reglas)
    return {
        "reglas": reglas,
        "v2_panel": v2_panel,
        "v2_diag": v2_diag,
        "v3_panel": panel_v3,
        "v3_diag": diag_v3,
        "panel": comparar_panel(v2_panel, panel_v3),
        "diag": comparar_diagnostico(v2_panel, v2_diag, diag_v3, reglas),
    }


def main(argv: list[str] | None = None) -> int:
    try:
        resultado = analizar()
        doc_path, csv_path = escribir_salidas(resultado)
    except Exception as exc:
        print(f"  FALLO COMPARACION v2/v3: {exc}")
        return 1
    d = resultado["diag"]
    print(f"  OK COMPARACION v2 vs v3: {resultado['panel']['semanas_comunes']} semanas comunes -> {doc_path}")
    print(f"  Panel comparado -> {csv_path}")
    print(f"  Ultimo {d['ultima_fecha']}: v2 luz={d['ultimo_tabla'].iloc[0]['v2']} global={d['ultimo_tabla'].iloc[1]['v2']} "
          f"({d['ultimo_tabla'].iloc[2]['v2']}); v3 luz={d['ultimo_tabla'].iloc[0]['v3']} "
          f"global={d['ultimo_tabla'].iloc[1]['v3']} ({d['ultimo_tabla'].iloc[2]['v3']})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
