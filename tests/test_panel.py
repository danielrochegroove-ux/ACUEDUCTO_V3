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
    assert primera["RESERVAS"] == pytest.approx(3_163_778.0)
    assert primera["TGA"] == pytest.approx(1_607_396.0)
    assert (p.notna().any(axis=1)).all()


def test_panel_coincide_con_as_of_y_canario_de_futuro(panel_construido, catalogo, versiones, zona):
    p = panel_construido
    fechas = ["2021-01-08", "2026-12-04", "2026-12-18"]
    factor_rrp = float(catalogo["series"]["RRPONTSYD"].get("factor_a_millones", 1.0))
    for fecha in fechas:
        corte = timestamp_conocido(pd.Timestamp(fecha), panel.HORA_CORTE, zona)
        ref = panel.resolver_fuente(versiones, corte, zona, factor_rrp=factor_rrp)
        for codigo, columna in panel.PANEL_COLUMN.items():
            cfg = catalogo["series"][codigo]
            factor = float(cfg.get("factor_a_millones", 1.0))
            obtenido = p.loc[fecha, columna]
            if codigo == "RRPONTSYD":
                # En FUENTE se usa el ON RRP del mismo miércoles del H.4.1, no el del viernes.
                assert ref["fecha_rrp"] <= ref["fecha_h41"]
                assert (ref["fecha_h41"] - ref["fecha_rrp"]).days <= 1
                completo = ref["valores"]["RRPONTSYD"]
                recortado = versiones[codigo][versiones[codigo]["known_at"] <= corte]
                solo_pasado = ref["valores"]["RRPONTSYD"]
                assert obtenido == pytest.approx(completo), f"{codigo} {fecha}"
                assert solo_pasado == pytest.approx(completo), f"{codigo} {fecha}"
                continue
            completo = fred.value_as_of(versiones[codigo], corte, zona) * factor
            recortado = versiones[codigo][versiones[codigo]["known_at"] <= corte]
            solo_pasado = fred.value_as_of(recortado, corte, zona) * factor
            if np.isnan(completo):
                assert np.isnan(solo_pasado) and np.isnan(obtenido), f"{codigo} {fecha}"
            else:
                assert solo_pasado == pytest.approx(completo), f"{codigo} {fecha}"
                assert obtenido == pytest.approx(completo), f"{codigo} {fecha}"


def test_panel_fuente_misma_fecha_base(panel_construido, catalogo, versiones, zona):
    p = panel_construido
    factor_rrp = float(catalogo["series"]["RRPONTSYD"].get("factor_a_millones", 1.0))
    for fecha in p.index:
        corte = timestamp_conocido(pd.Timestamp(fecha), panel.HORA_CORTE, zona)
        ref = panel.resolver_fuente(versiones, corte, zona, factor_rrp=factor_rrp)
        f_h41 = ref["fecha_h41"]
        for codigo in ("WALCL", "WRBWFRBL", "WDTGAL"):
            res = fred.as_of(versiones[codigo], corte, zona)
            assert res["observation_date"] == f_h41, f"{codigo} {fecha}"
            assert ref["conocidos"][codigo] <= corte
        assert f_h41.dayofweek == 2
        assert (f_h41 <= pd.Timestamp(fecha)) and (pd.Timestamp(fecha) - f_h41).days == 2
        assert ref["fecha_rrp"] == f_h41 or (f_h41 - ref["fecha_rrp"]).days == 1
        assert ref["conocidos"]["RRPONTSYD"] <= corte
        assert p.loc[fecha, "WALCL"] == pytest.approx(ref["valores"]["WALCL"])
        assert p.loc[fecha, "RESERVAS"] == pytest.approx(ref["valores"]["WRBWFRBL"])
        assert p.loc[fecha, "TGA"] == pytest.approx(ref["valores"]["WDTGAL"])
        assert p.loc[fecha, "RRP"] == pytest.approx(ref["valores"]["RRPONTSYD"])


def test_panel_fuente_feriado_usa_rrp_dia_anterior(panel_construido, catalogo, versiones, zona):
    p = panel_construido
    factor_rrp = float(catalogo["series"]["RRPONTSYD"].get("factor_a_millones", 1.0))
    corte = timestamp_conocido(pd.Timestamp("2024-06-21"), panel.HORA_CORTE, zona)
    ref = panel.resolver_fuente(versiones, corte, zona, factor_rrp=factor_rrp)
    assert ref["fecha_h41"] == pd.Timestamp("2024-06-19")
    assert ref["fecha_rrp"] == pd.Timestamp("2024-06-18")
    assert p.loc["2024-06-21", "RRP"] == pytest.approx(ref["valores"]["RRPONTSYD"])


def test_panel_fuente_falla_si_componentes_h41_no_comparten_fecha(catalogo, versiones, zona):
    malas = {k: v.copy() for k, v in versiones.items()}
    desfasada = malas["WDTGAL"].copy()
    desfasada["observation_date"] = desfasada["observation_date"] + pd.Timedelta(days=7)
    malas["WDTGAL"] = desfasada
    corte = timestamp_conocido(pd.Timestamp("2026-12-18"), panel.HORA_CORTE, zona)
    factor_rrp = float(catalogo["series"]["RRPONTSYD"].get("factor_a_millones", 1.0))
    with pytest.raises(RuntimeError, match="no comparten fecha"):
        panel.resolver_fuente(malas, corte, zona, factor_rrp=factor_rrp)


def test_panel_golden_2026_12_04(panel_construido):
    r = panel_construido.loc["2026-12-04"]
    assert r["WALCL"] == pytest.approx(6_737_773.0)
    assert r["RESERVAS"] == pytest.approx(2_911_233.0)
    assert r["TGA"] == pytest.approx(944_665.0)
    assert r["RRP"] == pytest.approx(876.0)
    assert r["Liquidez_neta"] == pytest.approx(6_737_773.0 - 876.0 - 944_665.0)
    assert r["Transmision"] == pytest.approx(2_911_233.0 / (6_737_773.0 - 876.0 - 944_665.0))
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
    assert r["RESERVAS"] == pytest.approx(2_919_473.0)
    assert r["TGA"] == pytest.approx(924_399.0)
    assert r["RRP"] == pytest.approx(9_871.0)
    assert r["Liquidez_neta"] == pytest.approx(6_749_679.0 - 9_871.0 - 924_399.0)
    assert r["Transmision"] == pytest.approx(2_919_473.0 / (6_749_679.0 - 9_871.0 - 924_399.0))
    assert panel_construido["Liquidez_neta"].diff(4).loc["2026-12-18"] == pytest.approx(-33_402.0)
    assert panel_construido["TGA"].diff(4).loc["2026-12-18"] == pytest.approx(32_089.0)
    assert panel_construido["RESERVAS"].diff(4).loc["2026-12-18"] == pytest.approx(-82_317.0)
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
    assert r["VIX"] == pytest.approx(17.39)
    assert r["CO_OpenInterest"] == pytest.approx(2_693_103.0)
    assert r["CN_CreditoPIB"] == pytest.approx(303.8)
    assert r["CN_Yuan"] == pytest.approx(6.6808)
    assert r["SOFR_volumen_billones_usd"] == pytest.approx(3257.0)


def test_panel_cot_se_publica_viernes_1530(panel_construido):
    p = panel_construido
    assert p.loc["2026-12-11", "CO_OpenInterest"] == pytest.approx(2_195_333.0)
    assert p.loc["2026-12-18", "CO_OpenInterest"] == pytest.approx(2_693_103.0)
    # La publicación del miércoles (datos del lunes) no crea una fila semanal extra.
    assert pd.Timestamp("2026-12-16") not in p.index
    assert (p.index.dayofweek == 4).all()


def test_panel_transmision_activos_alineada_misma_fecha(panel_construido, zona):
    p = panel_construido
    r = p.loc["2026-12-18"]
    assert r["Transmision_activos"] == pytest.approx(0.115235, abs=1e-4)
    # Está alineada a la fecha del H.8 (2026-12-09), no a la del H.4.1 (2026-12-16):
    assert r["Activos_bancos"] == pytest.approx(26_406_208.8, abs=0.1)
    assert r["Transmision"] == pytest.approx(0.502024, abs=1e-4)
    assert r["RESERVAS"] / r["Activos_bancos"] == pytest.approx(0.110557, abs=1e-4)
    assert r["Transmision_activos"] != pytest.approx(r["RESERVAS"] / r["Activos_bancos"])
    # La reserva usada es la del 2026-12-09 (conocida antes del corte).
    from acueducto_v3.contracts.catalogo import cargar_catalogo
    cat = cargar_catalogo()
    vr = fred.cargar_versiones("WRBWFRBL", cat)
    corte = timestamp_conocido(pd.Timestamp("2026-12-18"), panel.HORA_CORTE, zona)
    cand = vr[(vr["observation_date"] == pd.Timestamp("2026-12-09")) & (vr["known_at"] <= corte)]
    assert cand.sort_values("realtime_start").iloc[-1]["value"] == pytest.approx(3_042_910.0)


def test_panel_sloos_conocido_en_su_fecha_real(panel_construido):
    p = panel_construido
    assert p.loc["2026-10-30", "SLOOS"] == pytest.approx(0.0)
    assert p.loc["2026-11-06", "SLOOS"] == pytest.approx(1.7)
    assert p.loc["2026-11-13", "SLOOS"] == pytest.approx(1.7)
    assert p.loc["2026-12-04", "SLOOS"] == pytest.approx(1.7)
    assert p.loc["2026-12-18", "SLOOS"] == pytest.approx(1.7)


def test_panel_cot_cambio_4_semanas_por_fechas(panel_construido):
    p = panel_construido
    assert (p.index[-1] - p.index[-5]).days == 28
    cambio = p["CO_LevFunds_Net"].diff(4).loc["2026-12-18"]
    esperado = p.loc["2026-12-18", "CO_LevFunds_Net"] - p.loc["2026-11-20", "CO_LevFunds_Net"]
    assert cambio == pytest.approx(esperado)
    assert cambio == pytest.approx(67_713.0)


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
    fila_max = ventana.loc[ventana["total_accepted_millones_usd"].idxmax()]
    assert pd.Timestamp(fila["SRP_max_4s_fecha"]) == pd.Timestamp(fila_max["operation_date"])
    assert pd.Timestamp(panel_construido.loc["2026-12-18", "SRP_max_4s_fecha"]) == pd.Timestamp("2026-11-30")
    assert pd.Timestamp(panel_construido.loc["2026-12-04", "SRP_max_4s_fecha"]) == pd.Timestamp("2026-11-30")
