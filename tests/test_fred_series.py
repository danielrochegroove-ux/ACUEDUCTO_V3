import numpy as np
import pandas as pd
import pytest

from acueducto_v3.ingest import fred


def _fechas_unicas(versiones, codigo):
    return versiones[codigo]["observation_date"].drop_duplicates()


def test_contrato_dia_observacion_por_serie(versiones):
    habiles = ("SOFR", "EFFR", "DGS10", "DGS2", "BAA10Y", "VIXCLS", "RRPONTSYD", "DEXCHUS")
    for codigo in habiles:
        fechas = _fechas_unicas(versiones, codigo)
        assert (fechas.dt.dayofweek < 5).all(), f"{codigo} trae fin de semana"

    for codigo in ("WALCL", "WRBWFRBL", "WDTGAL", "TOTLL", "TLAACBW027SBOG"):
        fechas = _fechas_unicas(versiones, codigo)
        assert (fechas.dt.dayofweek == 2).all(), f"{codigo} no es miercoles"

    fechas_nfci = _fechas_unicas(versiones, "NFCI")
    assert (fechas_nfci.dt.dayofweek == 4).all(), "NFCI no es viernes"

    fechas_sloos = _fechas_unicas(versiones, "DRTSCILM")
    assert (fechas_sloos.dt.day == 1).all()
    assert set(fechas_sloos.dt.month.unique()) <= {1, 4, 7, 10}

    fechas_reservas = _fechas_unicas(versiones, "TRESEGCNM052N")
    assert (fechas_reservas.dt.day == 1).all()

    for codigo in ("QCNCAM770A", "QCNR628BIS"):
        fechas = _fechas_unicas(versiones, codigo)
        assert (fechas.dt.day == 1).all()
        assert set(fechas.dt.month.unique()) <= {1, 4, 7, 10}

    for codigo in ("IORB", "DFF"):
        assert not versiones[codigo].empty


def test_walcl_reservas_tga_dorados_y_hora_h41(versiones, zona):
    for codigo, valor_dic3 in (
        ("WALCL", 6_737_773.0),
        ("WRBWFRBL", 2_911_233.0),
        ("WDTGAL", 944_665.0),
    ):
        antes = fred.as_of(versiones[codigo], "2026-12-03 16:29", zona)
        assert antes["observation_date"] == pd.Timestamp("2026-11-25"), codigo
        justo = fred.as_of(versiones[codigo], "2026-12-03 16:30", zona)
        assert justo["observation_date"] == pd.Timestamp("2026-12-02"), codigo
        assert justo["value"] == pytest.approx(valor_dic3), codigo
    assert fred.value_as_of(versiones["WALCL"], "2026-12-18 16:30", zona) == pytest.approx(6_749_679.0)
    assert fred.value_as_of(versiones["WRBWFRBL"], "2026-12-18 16:30", zona) == pytest.approx(2_919_473.0)
    assert fred.value_as_of(versiones["WDTGAL"], "2026-12-18 16:30", zona) == pytest.approx(924_399.0)
    # Las tres series H.4.1 de FUENTE son nivel del miércoles (misma base).
    for codigo in ("WALCL", "WRBWFRBL", "WDTGAL"):
        fila = versiones[codigo][versiones[codigo]["observation_date"] == pd.Timestamp("2026-12-16")]
        assert not fila.empty


def test_totll_dorados_vintages_y_hora_h8(versiones, zona):
    totll = versiones["TOTLL"]
    antes = fred.as_of(totll, "2026-12-18 16:10", zona)
    assert antes["observation_date"] == pd.Timestamp("2026-12-02")
    assert antes["value"] == pytest.approx(14311.7429)
    justo = fred.as_of(totll, "2026-12-18 16:30", zona)
    assert justo["observation_date"] == pd.Timestamp("2026-12-09")
    assert justo["value"] == pytest.approx(14344.5328)

    nov25 = totll[totll["observation_date"] == pd.Timestamp("2026-11-25")]
    assert fred.value_as_of(nov25, "2026-12-04 16:30", zona) == pytest.approx(14289.0001)
    assert fred.value_as_of(nov25, "2026-12-11 16:30", zona) == pytest.approx(14295.1779)
    assert fred.value_as_of(nov25, "2026-12-18 16:30", zona) == pytest.approx(14304.9903)


def test_activos_bancarios_dorados_y_h8(versiones, zona):
    activos = versiones["TLAACBW027SBOG"]
    antes = fred.as_of(activos, "2026-12-18 16:14", zona)
    assert antes["value"] == pytest.approx(26_283.1398)
    justo = fred.as_of(activos, "2026-12-18 16:30", zona)
    assert justo["observation_date"] == pd.Timestamp("2026-12-09")
    assert justo["value"] == pytest.approx(26_406.2088)
    assert justo["known_at"] == pd.Timestamp("2026-12-18 16:15:00-05:00")


def test_nfci_primera_publicacion_y_sin_lookahead(versiones, zona):
    nfci = versiones["NFCI"]
    viernes = fred.as_of(nfci, "2026-12-04 16:30", zona)
    assert viernes["observation_date"] == pd.Timestamp("2026-11-27")
    assert viernes["value"] == pytest.approx(-0.407)

    antes_miercoles = fred.as_of(nfci, "2026-12-09 08:29", zona)
    assert antes_miercoles["observation_date"] == pd.Timestamp("2026-11-27")
    miercoles = fred.as_of(nfci, "2026-12-09 08:30", zona)
    assert miercoles["observation_date"] == pd.Timestamp("2026-12-04")
    assert miercoles["value"] == pytest.approx(-0.422)

    obs_dic4 = nfci[nfci["observation_date"] == pd.Timestamp("2026-12-04")]
    assert fred.value_as_of(obs_dic4, "2026-12-09 08:30", zona) == pytest.approx(-0.422)
    assert fred.value_as_of(obs_dic4, "2026-12-16 08:30", zona) == pytest.approx(-0.429)


def test_diarias_dff_dgs_baa_vix(versiones, zona):
    vix = fred.as_of(versiones["VIXCLS"], "2026-12-04 16:30", zona)
    assert vix["observation_date"] == pd.Timestamp("2026-12-04")
    assert vix["value"] == pytest.approx(21.67)

    dgs10 = fred.as_of(versiones["DGS10"], "2026-12-04 16:30", zona)
    assert dgs10["observation_date"] == pd.Timestamp("2026-12-03")
    assert dgs10["value"] == pytest.approx(5.08)
    dgs10_lunes = fred.as_of(versiones["DGS10"], "2026-12-07 16:30", zona)
    assert dgs10_lunes["observation_date"] == pd.Timestamp("2026-12-04")
    assert dgs10_lunes["value"] == pytest.approx(5.01)

    dgs2_lunes = fred.as_of(versiones["DGS2"], "2026-12-07 16:30", zona)
    assert dgs2_lunes["value"] == pytest.approx(4.79)
    baa_lunes = fred.as_of(versiones["BAA10Y"], "2026-12-07 16:30", zona)
    assert baa_lunes["value"] == pytest.approx(1.56)

    dff_finde = fred.as_of(versiones["DFF"], "2026-12-04 16:30", zona)
    assert dff_finde["observation_date"] == pd.Timestamp("2026-12-03")
    dff_11 = fred.as_of(versiones["DFF"], "2026-12-11 16:30", zona)
    assert dff_11["observation_date"] == pd.Timestamp("2026-12-10")
    assert dff_11["value"] == pytest.approx(4.14)


def test_rrpon_tsyd_mismo_dia_con_hora(versiones, zona):
    rrp = versiones["RRPONTSYD"]
    antes = fred.as_of(rrp, "2026-12-04 16:29", zona)
    assert antes["observation_date"] == pd.Timestamp("2026-12-03")
    assert antes["value"] == pytest.approx(0.94)
    justo = fred.as_of(rrp, "2026-12-04 16:30", zona)
    assert justo["observation_date"] == pd.Timestamp("2026-12-04")
    assert justo["value"] == pytest.approx(0.504)
    final = fred.as_of(rrp, "2026-12-18 16:30", zona)
    assert final["observation_date"] == pd.Timestamp("2026-12-18")
    assert final["value"] == pytest.approx(0.468)


def test_sloos_fecha_real_de_publicacion(versiones, zona):
    sloos = versiones["DRTSCILM"]
    antes = fred.as_of(sloos, "2026-11-02 13:59", zona)
    assert antes["observation_date"] == pd.Timestamp("2026-07-01")
    assert antes["value"] == pytest.approx(0.0)
    justo = fred.as_of(sloos, "2026-11-02 14:00", zona)
    assert justo["observation_date"] == pd.Timestamp("2026-10-01")
    assert justo["value"] == pytest.approx(1.7)
    # known_at usa la fecha realtime real de publicación a las 14:00 ET (sin lag fijo de 45 dias).
    assert (sloos["known_at"].dt.strftime("%H:%M") == "14:00").all()
    assert (sloos["known_at"].dt.tz_convert(zona).dt.normalize().dt.tz_localize(None) == sloos["realtime_start"]).all()
    nov = sloos[sloos["observation_date"] == pd.Timestamp("2026-10-01")].iloc[0]
    assert str(nov["known_at"].tz_convert(zona)) == "2026-11-02 14:00:00-05:00"


def test_china_reservas_yuan_credito_inmobiliario(versiones, zona):
    reservas = versiones["TRESEGCNM052N"]
    antes = fred.as_of(reservas, "2026-07-27 16:29", zona)
    assert antes["observation_date"] == pd.Timestamp("2026-04-01")
    assert antes["value"] == pytest.approx(3477516.923138242)
    despues = fred.as_of(reservas, "2026-07-27 16:31", zona)
    assert despues["observation_date"] == pd.Timestamp("2026-06-01")
    assert despues["value"] == pytest.approx(3482385.620113452)

    yuan = versiones["DEXCHUS"]
    y_antes = fred.as_of(yuan, "2026-12-07 16:29", zona)
    assert y_antes["observation_date"] == pd.Timestamp("2026-11-23")
    assert y_antes["value"] == pytest.approx(6.6643)
    y_despues = fred.as_of(yuan, "2026-12-07 16:31", zona)
    assert y_despues["observation_date"] == pd.Timestamp("2026-12-04")
    assert y_despues["value"] == pytest.approx(6.6701)

    credito = versiones["QCNCAM770A"]
    c_antes = fred.as_of(credito, "2026-12-04 16:30", zona)
    assert c_antes["observation_date"] == pd.Timestamp("2026-01-01")
    assert c_antes["value"] == pytest.approx(305.2)
    c_despues = fred.as_of(credito, "2026-12-07 16:30", zona)
    assert c_despues["observation_date"] == pd.Timestamp("2026-04-01")
    assert c_despues["value"] == pytest.approx(303.8)

    inmob = versiones["QCNR628BIS"]
    i_antes = fred.as_of(inmob, "2026-10-29 16:29", zona)
    assert i_antes["observation_date"] == pd.Timestamp("2026-01-01")
    assert i_antes["value"] == pytest.approx(85.1336)
    i_despues = fred.as_of(inmob, "2026-10-29 16:31", zona)
    assert i_despues["observation_date"] == pd.Timestamp("2026-04-01")
    assert i_despues["value"] == pytest.approx(84.37)


def test_unidades_nuevas_y_china_normalizadas_sin_tocar_crudo(catalogo, versiones):
    # WRBWFRBL y WDTGAL ya se publican en millones de USD (nivel del miércoles).
    for codigo, esperado in (("WRBWFRBL", 3_163_778.0), ("WDTGAL", 1_607_396.0)):
        obs = versiones[codigo][versiones[codigo]["observation_date"] == pd.Timestamp("2021-01-06")]
        assert not obs.empty
        assert np.allclose(obs["value"].to_numpy(), esperado)
        assert "normalizacion_unidades" not in catalogo["series"][codigo]
    assert catalogo["series"]["WALCL"]["dia_observacion"] == "miercoles"
    assert catalogo["series"]["WRBWFRBL"]["dia_observacion"] == "miercoles"
    assert catalogo["series"]["WDTGAL"]["dia_observacion"] == "miercoles"

    crudo_reservas = fred.cargar_snapshot("TRESEGCNM052N")["observations"]
    vieja = next(
        r for r in crudo_reservas
        if r["date"] == "2021-01-01" and r["realtime_start"] == "2021-03-08"
    )
    assert float(vieja["value"]) == pytest.approx(3232949760553.15)
    reservas = versiones["TRESEGCNM052N"]
    obs_res = reservas[reservas["observation_date"] == pd.Timestamp("2021-01-01")]
    assert np.allclose(obs_res["value"].to_numpy(), 3232949.76055315)
    assert catalogo["series"]["TRESEGCNM052N"]["normalizacion_unidades"][0]["factor"] == pytest.approx(0.000001)
    # Los crudos viejos de WRESBAL/WTREGEN siguen intactos (no se borran).
    assert fred.cargar_snapshot("WRESBAL")["observations"]
    assert fred.cargar_snapshot("WTREGEN")["observations"]


def test_valores_as_of_vectorizado_coincide_con_individual(versiones, zona):
    cortes = [
        pd.Timestamp("2021-01-08 16:30", tz=zona),
        pd.Timestamp("2024-06-07 16:30", tz=zona),
        pd.Timestamp("2026-12-04 16:30", tz=zona),
        pd.Timestamp("2026-12-18 16:30", tz=zona),
    ]
    for codigo in versiones:
        rapido = fred.valores_as_of(versiones[codigo], cortes, zona)
        lento = [fred.value_as_of(versiones[codigo], corte, zona) for corte in cortes]
        for a, b in zip(rapido, lento):
            if pd.isna(a) and pd.isna(b):
                continue
            assert a == pytest.approx(b), codigo
