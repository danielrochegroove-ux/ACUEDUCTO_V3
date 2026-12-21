import pandas as pd
import pytest

from acueducto_v3.ingest import fred


def test_parseo_rechaza_vacio():
    with pytest.raises(RuntimeError, match="vacia"):
        fred.parsear_observaciones([])


def test_parseo_rechaza_valor_no_numerico():
    rows = [
        {
            "date": "2026-12-01",
            "realtime_start": "2026-12-02",
            "realtime_end": "9999-12-31",
            "value": "abc",
        }
    ]
    with pytest.raises(RuntimeError, match="no numericos"):
        fred.parsear_observaciones(rows)


def test_parseo_ignora_faltantes_punto_pero_no_rellena():
    rows = [
        {"date": "2026-11-26", "realtime_start": "2026-11-27", "realtime_end": "9999-12-31", "value": "."},
        {"date": "2026-11-27", "realtime_start": "2026-11-30", "realtime_end": "9999-12-31", "value": "3.98"},
    ]
    frame = fred.parsear_observaciones(rows)
    assert len(frame) == 1
    assert frame.iloc[0]["observation_date"] == pd.Timestamp("2026-11-27")


def test_crudo_tiene_metadata_y_hash_valido(catalogo):
    for codigo in catalogo["series"]:
        documento = fred.cargar_snapshot(codigo)
        meta = documento["metadata"]
        for campo in ("source", "series_id", "url", "parametros", "unidades", "frecuencia", "retrieved_at"):
            assert meta.get(campo), f"{codigo}: falta metadata {campo}"
        assert meta["series_id"] == codigo
        assert meta["hash_algoritmo"] == "sha256"
        assert meta["hash"] == fred.hash_observaciones(documento["observations"])
        assert "api_key" not in meta["parametros"]


def test_crudo_alterado_se_detecta(catalogo):
    documento = fred.cargar_snapshot("SOFR")
    documento["observations"][0]["value"] = "999.99"
    assert documento["metadata"]["hash"] != fred.hash_observaciones(documento["observations"])


def test_versiones_contrato_de_fechas(versiones, catalogo, zona):
    for codigo, frame in versiones.items():
        assert not frame.empty
        assert (frame["realtime_start"] <= frame["realtime_end"]).all()
        assert not frame.duplicated(subset=["observation_date", "realtime_start"]).any()
        assert (frame["observation_date"] >= pd.Timestamp(catalogo["inicio_calibracion"])).all()
        assert frame["known_at"].dt.tz is not None
        assert frame["known_at"].dt.tz == zona
        assert (frame["known_at"] > frame["observation_date"].dt.tz_localize(zona)).all()


def test_sofr_effr_solo_dias_habiles(versiones):
    for codigo in ("SOFR", "EFFR"):
        fechas = versiones[codigo]["observation_date"]
        assert (fechas.dt.dayofweek < 5).all(), f"{codigo} trae fin de semana"


def test_valores_dorados_sofr(versiones, zona):
    sofr = versiones["SOFR"]
    assert fred.as_of(sofr, "2026-12-01 08:30", zona)["value"] == pytest.approx(4.03)
    assert fred.as_of(sofr, "2026-12-07 08:30", zona)["value"] == pytest.approx(3.91)
    assert fred.as_of(sofr, "2026-12-18 16:30", zona)["value"] == pytest.approx(4.17)


def test_sofr_no_usa_el_dato_del_viernes_antes_de_su_publicacion(versiones, zona):
    sofr = versiones["SOFR"]
    antes = fred.as_of(sofr, "2026-12-04 16:30", zona)
    assert antes["observation_date"] == pd.Timestamp("2026-12-03")
    assert antes["value"] == pytest.approx(3.93)
    assert antes["observation_date"] != pd.Timestamp("2026-12-04")


def test_valores_dorados_effr(versiones, zona):
    effr = versiones["EFFR"]
    antes = fred.as_of(effr, "2026-12-04 16:30", zona)
    assert antes["observation_date"] == pd.Timestamp("2026-12-03")
    assert antes["value"] == pytest.approx(3.89)
    despues = fred.as_of(effr, "2026-12-07 08:30", zona)
    assert despues["observation_date"] == pd.Timestamp("2026-12-04")
    assert despues["value"] == pytest.approx(3.89)


def test_iorb_no_filtra_el_dato_del_dia_siguiente(versiones, zona):
    iorb = versiones["IORB"]
    v09 = fred.as_of(iorb, "2026-12-09 16:30", zona)
    assert v09["observation_date"] == pd.Timestamp("2026-12-08")
    assert v09["value"] == pytest.approx(3.90)

    v10 = fred.as_of(iorb, "2026-12-10 16:30", zona)
    assert v10["observation_date"] == pd.Timestamp("2026-12-09")
    assert v10["value"] == pytest.approx(3.90)

    v11 = fred.as_of(iorb, "2026-12-11 08:30", zona)
    assert v11["observation_date"] == pd.Timestamp("2026-12-10")
    assert v11["value"] == pytest.approx(4.15)

    v18 = fred.as_of(iorb, "2026-12-18 16:30", zona)
    assert v18["observation_date"] == pd.Timestamp("2026-12-17")
    assert v18["value"] == pytest.approx(4.15)


def test_canario_de_futuro(versiones, zona):
    cortes = ["2026-11-30 16:30", "2026-12-04 16:30", "2026-12-10 16:30", "2026-12-17 16:30"]
    for codigo, frame in versiones.items():
        for corte in cortes:
            base = fred.as_of(frame, corte, zona)
            futuro_conocido = pd.Timestamp(corte)
            futuro_conocido = (
                futuro_conocido.tz_localize(zona)
                if futuro_conocido.tzinfo is None
                else futuro_conocido.tz_convert(zona)
            )
            recortado = frame[frame["known_at"] <= futuro_conocido]
            alterno = fred.as_of(recortado, corte, zona)
            assert base["value"] == alterno["value"], f"{codigo} cambio al agregar futuro en {corte}"
            assert base["observation_date"] == alterno["observation_date"]


def test_revision_tardia_no_cambia_el_pasado(zona):
    rows = [
        {"date": "2026-11-25", "realtime_start": "2026-12-04", "realtime_end": "9999-12-31", "value": "100.0"},
        {"date": "2026-11-25", "realtime_start": "2026-12-18", "realtime_end": "9999-12-31", "value": "120.0"},
    ]
    frame = fred.parsear_observaciones(rows)
    frame["known_at"] = [
        pd.Timestamp("2026-12-04 08:00", tz=zona),
        pd.Timestamp("2026-12-18 08:00", tz=zona),
    ]
    assert fred.value_as_of(frame, "2026-12-10 16:30", zona) == pytest.approx(100.0)
    assert fred.value_as_of(frame, "2026-12-18 16:30", zona) == pytest.approx(120.0)
