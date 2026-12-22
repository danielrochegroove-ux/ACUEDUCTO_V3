import pandas as pd
import pytest

from acueducto_v3 import raw as crudo
from acueducto_v3.ingest import cftc


def test_crudo_cot_tiene_metadata_y_hash():
    documento = crudo.cargar_snapshot("cftc", "COT_SP500", clave_datos="payload")
    meta = documento["metadata"]
    for campo in ("source", "fuente_id", "url", "parametros", "retrieved_at", "hash", "mercado"):
        assert meta.get(campo), f"COT: falta {campo}"
    assert meta["hash"] == crudo.hash_payload(documento["payload"])


def test_cot_rechaza_vacio():
    with pytest.raises(RuntimeError, match="vacia"):
        cftc.parsear_cot([], {}, {})


def test_cot_contrato_de_fechas(fuentes, zona):
    cot = cftc.cargar_cot(fuentes)
    assert not cot.empty
    assert not cot["observation_date"].duplicated().any()
    assert (cot["observation_date"].dt.dayofweek < 5).all()
    assert cot["known_at"].dt.tz == zona
    assert (cot["known_at"].dt.strftime("%H:%M") == "15:30").all()
    assert (cot["known_at"] > cot["observation_date"].dt.tz_localize(zona)).all()
    for _, fila in cot.iterrows():
        obs = fila["observation_date"]
        conocido = fila["known_at"].tz_convert(zona).tz_localize(None)
        if obs >= pd.Timestamp("2026-12-14") and obs.dayofweek == 0:
            esperado = obs + pd.Timedelta(days=2)  # lunes -> miércoles
        else:
            esperado = obs + pd.Timedelta(days=(4 - obs.dayofweek) % 7 or 7)
        assert conocido.normalize() == esperado, (obs, conocido)
    # Las dos publicaciones nuevas y sus horas:
    f14 = cot[cot["observation_date"] == pd.Timestamp("2026-12-14")].iloc[0]
    f16 = cot[cot["observation_date"] == pd.Timestamp("2026-12-16")].iloc[0]
    assert str(f14["known_at"].tz_convert(zona)) == "2026-12-16 15:30:00-05:00"
    assert str(f16["known_at"].tz_convert(zona)) == "2026-12-18 15:30:00-05:00"


def test_cot_ingiere_ambas_publicaciones_semanales(fuentes, zona):
    cot = cftc.cargar_cot(fuentes)
    fila14 = cot[cot["observation_date"] == pd.Timestamp("2026-12-14")].iloc[0]
    assert fila14["open_interest"] == pytest.approx(2_563_693.0)
    assert fila14["lev_funds_net"] == pytest.approx(282_064.0 - 424_307.0)
    antes_miercoles = cftc.as_of_cot(cot, "2026-12-16 15:29", zona)
    assert antes_miercoles["observation_date"] == pd.Timestamp("2026-12-08")
    miercoles = cftc.as_of_cot(cot, "2026-12-16 15:30", zona)
    assert miercoles["observation_date"] == pd.Timestamp("2026-12-14")
    viernes_antes = cftc.as_of_cot(cot, "2026-12-18 15:29", zona)
    assert viernes_antes["observation_date"] == pd.Timestamp("2026-12-14")
    viernes = cftc.as_of_cot(cot, "2026-12-18 15:30", zona)
    assert viernes["observation_date"] == pd.Timestamp("2026-12-16")


def test_cot_valores_dorados(fuentes):
    cot = cftc.cargar_cot(fuentes)
    fila = cot[cot["observation_date"] == pd.Timestamp("2026-12-16")].iloc[0]
    assert fila["open_interest"] == pytest.approx(2_693_103.0)
    assert fila["asset_mgr_long"] == pytest.approx(1_126_117.0)
    assert fila["asset_mgr_short"] == pytest.approx(232_839.0)
    assert fila["asset_mgr_net"] == pytest.approx(893_278.0)
    assert fila["lev_funds_long"] == pytest.approx(284_082.0)
    assert fila["lev_funds_short"] == pytest.approx(441_643.0)
    assert fila["lev_funds_net"] == pytest.approx(-157_561.0)


def test_cot_publicacion_viernes_1530(fuentes, zona):
    cot = cftc.cargar_cot(fuentes)
    antes = cftc.as_of_cot(cot, "2026-12-18 15:29", zona)
    assert antes["observation_date"] == pd.Timestamp("2026-12-14")
    assert antes["open_interest"] == pytest.approx(2_563_693.0)
    justo = cftc.as_of_cot(cot, "2026-12-18 15:30", zona)
    assert justo["observation_date"] == pd.Timestamp("2026-12-16")
    assert justo["open_interest"] == pytest.approx(2_693_103.0)
    assert justo["asset_mgr_net"] == pytest.approx(893_278.0)


def test_cot_canario_de_futuro(fuentes, zona):
    cot = cftc.cargar_cot(fuentes)
    cortes = ["2026-11-27 16:30", "2026-12-04 16:30", "2026-12-11 16:30"]
    for corte in cortes:
        base = cftc.as_of_cot(cot, corte, zona)
        recortado = cot[cot["known_at"] <= pd.Timestamp(corte, tz=zona)]
        alterno = cftc.as_of_cot(recortado, corte, zona)
        assert base["observation_date"] == alterno["observation_date"]
        if pd.notna(base["observation_date"]):
            assert base["open_interest"] == alterno["open_interest"]
