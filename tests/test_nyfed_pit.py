import pandas as pd
import pytest

from acueducto_v3 import raw as crudo
from acueducto_v3.contracts.fuentes import cargar_fuentes
from acueducto_v3.ingest import fred, nyfed


@pytest.fixture(scope="session")
def sofr_nyfed(fuentes):
    return nyfed.cargar_sofr(fuentes)


@pytest.fixture(scope="session")
def srp_ops(fuentes):
    return nyfed.cargar_operaciones_srp(fuentes)


@pytest.fixture(scope="session")
def srp_dia(srp_ops):
    return nyfed.srp_diario(srp_ops)


def test_crudos_nyfed_tienen_metadata_y_hash():
    for codigo in ("SOFR", "SRP"):
        documento = crudo.cargar_snapshot("nyfed", codigo, clave_datos="payload")
        meta = documento["metadata"]
        for campo in ("source", "fuente_id", "url", "parametros", "retrieved_at", "hash"):
            assert meta.get(campo), f"{codigo}: falta {campo}"
        assert meta["hash"] == crudo.hash_payload(documento["payload"])


def test_sofr_rechaza_vacio():
    with pytest.raises(RuntimeError, match="vacia"):
        nyfed.parsear_sofr({}, cargar_fuentes()["fuentes"]["NYFED_SOFR"], None)


def test_srp_rechaza_vacio():
    with pytest.raises(RuntimeError, match="vacia"):
        nyfed.parsear_srp({"repo": {"operations": []}}, cargar_fuentes()["fuentes"]["NYFED_SRP"], None)


def test_sofr_contrato_de_fechas(sofr_nyfed, zona):
    assert not sofr_nyfed.empty
    assert not sofr_nyfed["effective_date"].duplicated().any()
    assert (sofr_nyfed["effective_date"].dt.dayofweek < 5).all()
    assert sofr_nyfed["known_at"].dt.tz == zona
    assert (sofr_nyfed["known_at"] > sofr_nyfed["effective_date"].dt.tz_localize(zona)).all()


def test_sofr_valores_dorados_y_hora_conocida(sofr_nyfed, zona):
    claves = sofr_nyfed.set_index("effective_date")
    assert claves.loc[pd.Timestamp("2026-11-30"), "rate_pct"] == pytest.approx(4.03)
    assert claves.loc[pd.Timestamp("2026-12-04"), "rate_pct"] == pytest.approx(3.91)
    assert claves.loc[pd.Timestamp("2026-12-10"), "rate_pct"] == pytest.approx(4.15)
    assert claves.loc[pd.Timestamp("2026-12-17"), "rate_pct"] == pytest.approx(4.17)
    assert claves.loc[pd.Timestamp("2026-12-04"), "known_at"] == pd.Timestamp(
        "2026-12-07 08:00", tz=zona
    )
    assert claves.loc[pd.Timestamp("2026-11-30"), "known_at"] == pd.Timestamp(
        "2026-12-01 08:00", tz=zona
    )


def test_sofr_volumen_como_contexto(sofr_nyfed):
    claves = sofr_nyfed.set_index("effective_date")
    assert claves.loc[pd.Timestamp("2026-12-04"), "volume_billions"] == pytest.approx(3243.0)
    assert (sofr_nyfed["volume_billions"] > 0).all()


def test_sofr_doble_verificacion_fred_vs_nyfed(sofr_nyfed, versiones):
    latest_fred = (
        versiones["SOFR"]
        .sort_values(["observation_date", "realtime_start"])
        .groupby("observation_date")
        .tail(1)
    )
    comun = sofr_nyfed.merge(
        latest_fred[["observation_date", "value"]],
        left_on="effective_date",
        right_on="observation_date",
        how="inner",
    )
    assert len(comun) > 1000
    assert (comun["rate_pct"] - comun["value"]).abs().max() == pytest.approx(0.0)


def test_srp_solo_incluye_repo_y_no_reverse_repo(srp_ops):
    assert set(srp_ops["operation_type"]) == {"Repo"}
    assert not srp_ops["operation_id"].duplicated().any()
    assert (srp_ops["operation_date"].dt.dayofweek < 5).all()
    assert srp_ops["operation_date"].min() == pd.Timestamp("2021-07-28")
    assert len(srp_ops) > 1000


def test_srp_known_at_coherente(srp_ops, zona):
    assert srp_ops["known_at"].dt.tz == zona
    assert (srp_ops["known_at"] >= srp_ops["operation_date"].dt.tz_localize(zona)).all()


def test_srp_diario_valores_dorados(srp_dia, srp_ops):
    claves = srp_dia.set_index("operation_date")
    assert claves.loc[pd.Timestamp("2026-12-07"), "total_accepted_usd"] == pytest.approx(8_000_000.0)
    assert claves.loc[pd.Timestamp("2026-12-08"), "total_accepted_usd"] == pytest.approx(106_000_000.0)
    assert claves.loc[pd.Timestamp("2026-12-09"), "total_accepted_usd"] == pytest.approx(9_000_000.0)
    assert claves.loc[pd.Timestamp("2026-12-08"), "total_accepted_millones_usd"] == pytest.approx(106.0)
    assert claves.loc[pd.Timestamp("2026-12-08"), "n_operaciones"] == 2
    assert claves["total_accepted_usd"].sum() == pytest.approx(srp_ops["total_accepted_usd"].sum())


def test_srp_diario_agrupa_varias_operaciones():
    ops = pd.DataFrame(
        [
            {"operation_id": "A", "operation_date": pd.Timestamp("2026-12-08"), "total_accepted_usd": 1e6,
             "total_submitted_usd": 1e6, "known_at": pd.Timestamp("2026-12-08 08:30", tz="America/New_York")},
            {"operation_id": "B", "operation_date": pd.Timestamp("2026-12-08"), "total_accepted_usd": 2e6,
             "total_submitted_usd": 2e6, "known_at": pd.Timestamp("2026-12-08 13:45", tz="America/New_York")},
        ]
    )
    diario = nyfed.srp_diario(ops)
    assert len(diario) == 1
    assert diario.iloc[0]["total_accepted_usd"] == pytest.approx(3e6)
    assert diario.iloc[0]["n_operaciones"] == 2
