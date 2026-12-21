import numpy as np
import pandas as pd
import pytest

from acueducto_v3 import panel
from acueducto_v3.ingest import cftc, fred, nyfed
from acueducto_v3.tiempo import timestamp_conocido


@pytest.fixture(scope="session")
def srp_diario(fuentes):
    return nyfed.cargar_srp_diario(fuentes)


def test_calendario_anclado_al_cot(panel_construido, fuentes, zona):
    p = panel_construido
    assert p.index.is_monotonic_increasing
    assert not p.index.has_duplicates
    assert (p.index.dayofweek == 4).all()
    assert p.index.min() == pd.Timestamp("2021-01-08")
    assert p.index.max() == pd.Timestamp("2026-12-18")
    cot = cftc.cargar_cot(fuentes)
    esperadas = [f for f in panel.fechas_panel(cot, zona)]
    assert list(p.index) == esperadas
    assert list(p.columns) == panel.COLUMNAS_ORDEN


def test_panel_sin_relleno_en_faltantes(panel_construido):
    p = panel_construido
    primera = p.loc["2021-01-08"]
    assert np.isnan(primera["IORB"])
    assert np.isnan(primera["TOTLL"])
    assert np.isnan(primera["SRP_uso_dia_millones"])
    assert np.isnan(primera["CN_Reservas"])
    assert not np.isnan(primera["WALCL"])
    assert primera["WRESBAL"] == pytest.approx(3_068_284.0)
    assert primera["TGA"] == pytest.approx(1_669_327.0)
    assert (p.notna().any(axis=1)).all()


def test_panel_coincide_con_as_of_y_canario_de_futuro(panel_construido, catalogo, versiones, zona):
    p = panel_construido
    fechas = ["2021-01-08", "2026-12-04", "2026-12-18"]
    for fecha in fechas:
        corte = timestamp_conocido(pd.Timestamp(fecha), panel.HORA_CORTE, zona)
        for codigo, columna in panel.PANEL_COLUMN.items():
            cfg = catalogo["series"][codigo]
            factor = float(cfg.get("factor_a_millones", 1.0))
            completo = fred.value_as_of(versiones[codigo], corte, zona) * factor
            recortado = versiones[codigo][versiones[codigo]["known_at"] <= corte]
            solo_pasado = fred.value_as_of(recortado, corte, zona) * factor
            obtenido = p.loc[fecha, columna]
            if np.isnan(completo):
                assert np.isnan(solo_pasado) and np.isnan(obtenido), f"{codigo} {fecha}"
            else:
                assert solo_pasado == pytest.approx(completo), f"{codigo} {fecha}"
                assert obtenido == pytest.approx(completo), f"{codigo} {fecha}"


def test_panel_golden_2026_12_04(panel_construido):
    r = panel_construido.loc["2026-12-04"]
    assert r["WALCL"] == pytest.approx(6_737_773.0)
    assert r["WRESBAL"] == pytest.approx(2_905_422.0)
    assert r["TGA"] == pytest.approx(962_700.0)
    assert r["RRP"] == pytest.approx(504.0)
    assert r["Liquidez_neta"] == pytest.approx(6_737_773.0 - 504.0 - 962_700.0)
    assert r["SOFR"] == pytest.approx(3.93)
    assert r["EFFR"] == pytest.approx(3.89)
    assert r["IORB"] == pytest.approx(3.90)
    assert r["SOFR_IORB_bp"] == pytest.approx(3.0)
    assert r["EFFR_IORB_bp"] == pytest.approx(-1.0)
    assert r["SOFR_EFFR_bp"] == pytest.approx(4.0)
    assert r["SOFR_IORB_bp_sem_prom"] == pytest.approx(9.0)
    assert r["SOFR_IORB_bp_sem_max"] == pytest.approx(13.0)
    assert r["EFFR_IORB_bp_sem_prom"] == pytest.approx(-1.2)
    assert r["EFFR_IORB_bp_sem_max"] == pytest.approx(-1.0)
    assert r["SOFR_EFFR_bp_sem_prom"] == pytest.approx(10.2)
    assert r["SOFR_EFFR_bp_sem_max"] == pytest.approx(14.0)
    assert r["SRP_uso_dia_millones"] == pytest.approx(1.0)
    assert r["SOFR_volumen_billones_usd"] == pytest.approx(3298.0)
    assert r["DFF"] == pytest.approx(3.89)
    assert r["DGS10"] == pytest.approx(5.08)
    assert r["DGS2"] == pytest.approx(4.86)
    assert r["Curva_10Y2Y"] == pytest.approx(0.22)
    assert r["BAA10Y"] == pytest.approx(1.52)
    assert r["TOTLL"] == pytest.approx(14_289_000.1)
    assert r["SLOOS"] == pytest.approx(1.7)
    assert r["NFCI"] == pytest.approx(-0.407)
    assert r["VIX"] == pytest.approx(21.67)
    assert r["CO_OpenInterest"] == pytest.approx(2_130_421.0)
    assert r["CO_AssetMgr_Net"] == pytest.approx(933_431.0)
    assert r["CO_LevFunds_Net"] == pytest.approx(-232_337.0)
    assert r["CN_CreditoPIB"] == pytest.approx(305.2)
    assert r["CN_Inmob"] == pytest.approx(84.37)
    assert r["CN_Yuan"] == pytest.approx(6.6643)


def test_panel_golden_2026_12_18(panel_construido):
    r = panel_construido.loc["2026-12-18"]
    assert r["WALCL"] == pytest.approx(6_749_679.0)
    assert r["WRESBAL"] == pytest.approx(2_995_713.0)
    assert r["TGA"] == pytest.approx(849_676.0)
    assert r["RRP"] == pytest.approx(468.0)
    assert r["Liquidez_neta"] == pytest.approx(6_749_679.0 - 468.0 - 849_676.0)
    assert r["TOTLL"] == pytest.approx(14_344_532.8)
    assert r["SOFR"] == pytest.approx(4.17)
    assert r["IORB"] == pytest.approx(4.15)
    assert r["SOFR_IORB_bp"] == pytest.approx(2.0)
    assert r["SOFR_IORB_bp_sem_prom"] == pytest.approx(1.4)
    assert r["SOFR_IORB_bp_sem_max"] == pytest.approx(5.0)
    assert r["DFF"] == pytest.approx(4.14)
    assert r["DGS10"] == pytest.approx(4.99)
    assert r["DGS2"] == pytest.approx(4.81)
    assert r["Curva_10Y2Y"] == pytest.approx(0.18)
    assert r["BAA10Y"] == pytest.approx(1.59)
    assert r["NFCI"] == pytest.approx(-0.433)
    assert r["VIX"] == pytest.approx(20.38)
    assert r["CO_OpenInterest"] == pytest.approx(2_693_103.0)
    assert r["CN_CreditoPIB"] == pytest.approx(303.8)
    assert r["CN_Yuan"] == pytest.approx(6.6808)
    assert r["SOFR_volumen_billones_usd"] == pytest.approx(3257.0)


def test_panel_cot_se_publica_viernes_1530(panel_construido):
    p = panel_construido
    assert p.loc["2026-12-11", "CO_OpenInterest"] == pytest.approx(2_195_333.0)
    assert p.loc["2026-12-18", "CO_OpenInterest"] == pytest.approx(2_693_103.0)


def test_panel_srp_promedio_4_semanas(panel_construido, srp_diario):
    fecha = pd.Timestamp("2026-12-11")
    from zoneinfo import ZoneInfo
    zona = ZoneInfo("America/New_York")
    corte = timestamp_conocido(fecha, panel.HORA_CORTE, zona)
    elegible = srp_diario[srp_diario["known_at"] <= corte]
    ultimo = elegible.sort_values("operation_date").iloc[-1]
    inicio = fecha - pd.Timedelta(days=panel.DIAS_VENTANA_SRP - 1)
    ventana = elegible[
        (elegible["operation_date"] >= inicio) & (elegible["operation_date"] <= fecha)
    ]
    fila = panel_construido.loc["2026-12-11"]
    assert fila["SRP_uso_dia_millones"] == pytest.approx(float(ultimo["total_accepted_millones_usd"]))
    assert fila["SRP_prom_4s_millones"] == pytest.approx(float(ventana["total_accepted_millones_usd"].mean()))
    assert fila["SRP_max_4s_millones"] == pytest.approx(float(ventana["total_accepted_millones_usd"].max()))
