"""Registro único de métricas del diagnóstico (una sola fórmula por cosa).

Cada métrica se declara una vez con:
- codigo, eslabon, nombre en criollo, descripcion;
- formula_texto (exacta y auditable) y funcion de calculo (unica calculadora);
- polaridad: alto_malo / bajo_malo (si puntua);
- puntua: True = indicador de estado; False = contexto/vulnerabilidad.

No hay pesos, ni scores compuestos, ni umbrales escondidos en este archivo.
Las convenciones de percentiles/estados viven en config/diagnostico.yml.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

import numpy as np
import pandas as pd

ESLABONES_PUNTUAN = ["FUENTE", "FONDEO", "CONDUCTOS", "BANCOS", "MERCADOS"]
ESLABON_SATELITE = "CHINA"


@dataclass(frozen=True)
class Metrica:
    codigo: str
    eslabon: str
    nombre: str
    descripcion: str
    formula_texto: str
    polaridad: str | None
    puntua: bool
    calcular: Callable[[pd.DataFrame], pd.Series]
    series: tuple[str, ...] = ()
    unidad: str = ""


def _corr_reservas_prestamos(panel: pd.DataFrame) -> pd.Series:
    reservas = panel["RESERVAS"].diff(4)
    prestamos = panel["TOTLL"].diff(4)
    return reservas.rolling(52, min_periods=52).corr(prestamos)


METRICAS: tuple[Metrica, ...] = (
    # ---------- FUENTE (el tanque) ----------
    Metrica(
        "FUENTE_liquidez_4s",
        "FUENTE",
        "Cambio de liquidez neta (4 semanas)",
        "Cambio en 4 semanas de la liquidez neta (WALCL - RRP - TGA), en millones de USD. "
        "WALCL, TGA y reservas son del mismo miércoles del H.4.1 y el ON RRP es de ese "
        "mismo miércoles. Si baja, el tanque se vacía.",
        "Liquidez_neta.diff(4)",
        "bajo_malo",
        True,
        lambda p: p["Liquidez_neta"].diff(4),
        series=("WALCL", "RRPONTSYD", "WDTGAL"),
        unidad="millones_usd",
    ),
    Metrica(
        "FUENTE_transmision",
        "FUENTE",
        "Llegada a reservas bancarias",
        "Reservas bancarias (nivel del miércoles) divididas por liquidez neta "
        "(WRBWFRBL / (WALCL - RRP - TGA)).",
        "RESERVAS / Liquidez_neta",
        "bajo_malo",
        True,
        lambda p: p["RESERVAS"] / p["Liquidez_neta"].replace(0, np.nan),
        series=("WRBWFRBL", "WALCL", "RRPONTSYD", "WDTGAL"),
        unidad="razon",
    ),
    Metrica(
        "FUENTE_tga_4s",
        "FUENTE",
        "Drenaje del Tesoro (TGA, 4 semanas)",
        "Cambio en 4 semanas de la cuenta del Tesoro (TGA, nivel del miércoles), en "
        "millones de USD. Si sube, chupa reservas.",
        "TGA.diff(4)",
        "alto_malo",
        True,
        lambda p: p["TGA"].diff(4),
        series=("WDTGAL",),
        unidad="millones_usd",
    ),
    # ---------- FONDEO (plomería fina / presión overnight) ----------
    Metrica(
        "FONDEO_sofr_iorb_prom",
        "FONDEO",
        "Presión SOFR-IORB (promedio semanal)",
        "SOFR menos IORB en puntos base, promedio de las últimas 5 observaciones "
        "conocidas al corte. Positivo = presión de fondeo por encima del piso.",
        "(SOFR - IORB) * 100, promedio de las últimas 5 observaciones conocidas",
        "alto_malo",
        True,
        lambda p: p["SOFR_IORB_bp_sem_prom"],
        series=("SOFR", "IORB"),
        unidad="puntos_base",
    ),
    Metrica(
        "FONDEO_sofr_iorb_max",
        "FONDEO",
        "Presión SOFR-IORB (máximo semanal)",
        "SOFR menos IORB en puntos base, máximo de las últimas 5 observaciones "
        "conocidas al corte.",
        "(SOFR - IORB) * 100, máximo de las últimas 5 observaciones conocidas",
        "alto_malo",
        True,
        lambda p: p["SOFR_IORB_bp_sem_max"],
        series=("SOFR", "IORB"),
        unidad="puntos_base",
    ),
    Metrica(
        "FONDEO_effr_iorb_prom",
        "FONDEO",
        "Presión EFFR-IORB (promedio semanal)",
        "EFFR menos IORB en puntos base, promedio de las últimas 5 observaciones "
        "conocidas al corte.",
        "(EFFR - IORB) * 100, promedio de las últimas 5 observaciones conocidas",
        "alto_malo",
        True,
        lambda p: p["EFFR_IORB_bp_sem_prom"],
        series=("EFFR", "IORB"),
        unidad="puntos_base",
    ),
    Metrica(
        "FONDEO_effr_iorb_max",
        "FONDEO",
        "Presión EFFR-IORB (máximo semanal)",
        "EFFR menos IORB en puntos base, máximo de las últimas 5 observaciones "
        "conocidas al corte.",
        "(EFFR - IORB) * 100, máximo de las últimas 5 observaciones conocidas",
        "alto_malo",
        True,
        lambda p: p["EFFR_IORB_bp_sem_max"],
        series=("EFFR", "IORB"),
        unidad="puntos_base",
    ),
    Metrica(
        "FONDEO_srp_prom_4s",
        "FONDEO",
        "Uso del SRP/SRF (promedio 4 semanas)",
        "Monto diario promedio aceptado en las operaciones repo de pie del NY Fed "
        "(SRP/SRF) en las últimas 4 semanas, en millones de USD. "
        "Si la serie es degenerada (sin variación histórica), no se le asigna percentil.",
        "SRP_prom_4s_millones",
        "alto_malo",
        True,
        lambda p: p["SRP_prom_4s_millones"],
        series=("SRP_SRF",),
        unidad="millones_usd",
    ),
    # ---------- CONDUCTOS (tasas y crédito) ----------
    Metrica(
        "CONDUCTOS_fed_26s",
        "CONDUCTOS",
        "Dirección de la Fed (26 semanas)",
        "Cambio en 26 semanas de la tasa efectiva de fondos federales (DFF), en puntos "
        "porcentuales. Si sube, la Fed aprieta.",
        "DFF.diff(26)",
        "alto_malo",
        True,
        lambda p: p["DFF"].diff(26),
        series=("DFF",),
        unidad="puntos_porcentuales",
    ),
    Metrica(
        "CONDUCTOS_curva_10y2y",
        "CONDUCTOS",
        "Curva de tasas 10y-2y",
        "Diferencia entre la tasa del Tesoro a 10 años y a 2 años (DGS10 - DGS2), "
        "en puntos porcentuales. Curva plana/invertida es señal de estrechez.",
        "DGS10 - DGS2",
        "bajo_malo",
        True,
        lambda p: p["Curva_10Y2Y"],
        series=("DGS10", "DGS2"),
        unidad="puntos_porcentuales",
    ),
    Metrica(
        "CONDUCTOS_baa10y",
        "CONDUCTOS",
        "Spread de crédito BAA",
        "Diferencia entre el rendimiento corporativo BAA y el Tesoro a 10 años (BAA10Y), "
        "en puntos porcentuales. Si sube, el crédito se estresa.",
        "BAA10Y",
        "alto_malo",
        True,
        lambda p: p["BAA10Y"],
        series=("BAA10Y",),
        unidad="puntos_porcentuales",
    ),
    # ---------- BANCOS (crédito bancario) ----------
    Metrica(
        "BANCOS_corr_52s",
        "BANCOS",
        "Sincronía reservas-préstamos (52 semanas)",
        "Correlación móvil de 52 semanas entre el cambio en 4 semanas de reservas "
        "(WRBWFRBL, nivel del miércoles) y el cambio en 4 semanas de préstamos bancarios (TOTLL).",
        "rolling_corr(RESERVAS.diff(4), TOTLL.diff(4), 52)",
        "bajo_malo",
        True,
        _corr_reservas_prestamos,
        series=("WRBWFRBL", "TOTLL"),
        unidad="indice",
    ),
    Metrica(
        "BANCOS_desincronia_8s",
        "BANCOS",
        "Desincronización reservas-préstamos (8 semanas)",
        "Caída de la sincronía reservas-préstamos en 8 semanas: correlación de hace "
        "8 semanas menos la correlación actual. Si sube, se desacoplan.",
        "BANCOS_corr_52s.shift(8) - BANCOS_corr_52s",
        "alto_malo",
        True,
        lambda p: _corr_reservas_prestamos(p).shift(8) - _corr_reservas_prestamos(p),
        series=("WRBWFRBL", "TOTLL"),
        unidad="indice",
    ),
    Metrica(
        "BANCOS_prestamos_4s",
        "BANCOS",
        "Crecimiento de préstamos (4 semanas)",
        "Cambio en 4 semanas de los préstamos totales de los bancos (TOTLL), en millones "
        "de USD.",
        "TOTLL.diff(4)",
        "bajo_malo",
        True,
        lambda p: p["TOTLL"].diff(4),
        series=("TOTLL",),
        unidad="millones_usd",
    ),
    Metrica(
        "BANCOS_sloos",
        "BANCOS",
        "Bancos endureciendo crédito (SLOOS)",
        "Porcentaje neto de bancos que endurecieron estándares de crédito (DRTSCILM). "
        "Si sube, prestan menos.",
        "DRTSCILM",
        "alto_malo",
        True,
        lambda p: p["SLOOS"],
        series=("DRTSCILM",),
        unidad="porcentaje",
    ),
    # ---------- MERCADOS (condiciones y posicionamiento) ----------
    Metrica(
        "MERCADOS_nfci",
        "MERCADOS",
        "Condiciones financieras (NFCI)",
        "Índice nacional de condiciones financieras de Chicago. Positivo = más tenso.",
        "NFCI",
        "alto_malo",
        True,
        lambda p: p["NFCI"],
        series=("NFCI",),
        unidad="indice",
    ),
    Metrica(
        "MERCADOS_nfci_vel_8s",
        "MERCADOS",
        "Tensión financiera subiendo (8 semanas)",
        "Cambio en 8 semanas del NFCI. Si sube, las condiciones se tensan.",
        "NFCI.diff(8)",
        "alto_malo",
        True,
        lambda p: p["NFCI"].diff(8),
        series=("NFCI",),
        unidad="indice",
    ),
    Metrica(
        "MERCADOS_vix",
        "MERCADOS",
        "Volatilidad (VIX)",
        "Índice VIX de cierre. Si sube, el mercado cobra más por el riesgo.",
        "VIX",
        "alto_malo",
        True,
        lambda p: p["VIX"],
        series=("VIXCLS",),
        unidad="indice",
    ),
    Metrica(
        "MERCADOS_cot_4s",
        "MERCADOS",
        "Posicionamiento institucional (4 semanas)",
        "Cambio en 4 semanas de la posición neta de fondos apalancados en el S&P 500 "
        "Consolidated (COT de la CFTC). Si baja, se están desarmando.",
        "CO_LevFunds_Net.diff(4)",
        "bajo_malo",
        True,
        lambda p: p["CO_LevFunds_Net"].diff(4),
        series=("CO_LevFunds_Net",),
        unidad="contratos",
    ),
    # ---------- SATÉLITE CHINA ----------
    Metrica(
        "CHINA_credito_52s",
        "CHINA",
        "Crédito chino (cambio anual)",
        "Cambio en 52 semanas del crédito total de China como porcentaje del PIB (BIS).",
        "CN_CreditoPIB.diff(52)",
        "bajo_malo",
        True,
        lambda p: p["CN_CreditoPIB"].diff(52),
        series=("QCNCAM770A",),
        unidad="puntos_porcentuales",
    ),
    Metrica(
        "CHINA_reservas_52s",
        "CHINA",
        "Reservas de China (cambio anual)",
        "Cambio en 52 semanas de las reservas internacionales de China (sin oro), FMI.",
        "CN_Reservas.diff(52)",
        "bajo_malo",
        True,
        lambda p: p["CN_Reservas"].diff(52),
        series=("TRESEGCNM052N",),
        unidad="millones_usd",
    ),
    Metrica(
        "CHINA_yuan_26s",
        "CHINA",
        "Yuan (26 semanas)",
        "Cambio en 26 semanas del tipo de cambio yuan por dólar (DEXCHUS). Si sube, "
        "el yuan se debilita frente al dólar.",
        "CN_Yuan.diff(26)",
        "alto_malo",
        True,
        lambda p: p["CN_Yuan"].diff(26),
        series=("DEXCHUS",),
        unidad="yuanes",
    ),
    Metrica(
        "CHINA_inmob_52s",
        "CHINA",
        "Inmobiliario chino (cambio anual)",
        "Cambio en 52 semanas de los precios inmobiliarios reales de China (BIS).",
        "CN_Inmob.diff(52)",
        "bajo_malo",
        True,
        lambda p: p["CN_Inmob"].diff(52),
        series=("QCNR628BIS",),
        unidad="indice",
    ),
    # ---------- CONTEXTO (no puntúa) ----------
    Metrica(
        "FONDEO_contexto_sofr_effr_bp",
        "FONDEO",
        "SOFR - EFFR (contexto)",
        "Diferencia entre SOFR y EFFR en puntos base; lectura derivada de repo tenso.",
        "(SOFR - EFFR) * 100",
        None,
        False,
        lambda p: p["SOFR_EFFR_bp"],
        series=("SOFR", "EFFR"),
        unidad="puntos_base",
    ),
    Metrica(
        "FONDEO_contexto_volumen_sofr",
        "FONDEO",
        "Volumen de SOFR (contexto)",
        "Volumen diario negociado en repo garantizado SOFR, en miles de millones de USD "
        "(NY Fed). Contexto; no puntúa por tendencia secular.",
        "SOFR_volumen_billones_usd",
        None,
        False,
        lambda p: p["SOFR_volumen_billones_usd"],
        series=("SOFR_NYFED",),
        unidad="miles_de_millones_usd",
    ),
    Metrica(
        "FONDEO_contexto_srp_uso_dia",
        "FONDEO",
        "Uso del SRP/SRF del día (contexto)",
        "Monto aceptado el último día conocido en operaciones repo de pie del NY Fed, "
        "en millones de USD.",
        "SRP_uso_dia_millones",
        None,
        False,
        lambda p: p["SRP_uso_dia_millones"],
        series=("SRP_SRF",),
        unidad="millones_usd",
    ),
    Metrica(
        "MERCADOS_contexto_cot_assetmgr_4s",
        "MERCADOS",
        "Posicionamiento de gestoras de activos (4 semanas, contexto)",
        "Cambio en 4 semanas de la posición neta de Asset Managers en el S&P 500 "
        "Consolidated (COT de la CFTC). Contexto.",
        "CO_AssetMgr_Net.diff(4)",
        None,
        False,
        lambda p: p["CO_AssetMgr_Net"].diff(4),
        series=("CO_AssetMgr_Net",),
        unidad="contratos",
    ),
    Metrica(
        "FUENTE_contexto_rrp_nivel",
        "FUENTE",
        "Nivel del ON RRP (contexto/vulnerabilidad)",
        "Saldo del ON RRP en millones de USD. Es el colchón de rebose; se evalúa como "
        "vulnerabilidad, no como puntaje lineal.",
        "RRP",
        None,
        False,
        lambda p: p["RRP"],
        series=("RRPONTSYD",),
        unidad="millones_usd",
    ),
)


def metricas_que_puntuan(eslabon: str | None = None) -> list[Metrica]:
    return [
        m for m in METRICAS
        if m.puntua and (eslabon is None or m.eslabon == eslabon)
    ]
