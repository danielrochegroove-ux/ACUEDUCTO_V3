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
    assert (cot["known_at"].dt.dayofweek == 4).all()
    assert (cot["known_at"].dt.strftime("%H:%M") == "15:30").all()
    assert (cot["known_at"] > cot["observation_date"].dt.tz_localize(zona)).all()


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
    assert antes["observation_date"] == pd.Timestamp("2026-12-08")
    assert antes["open_interest"] == pytest.approx(2_195_333.0)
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
