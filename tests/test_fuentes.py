import copy

import pytest

from acueducto_v3.contracts.fuentes import CAMPOS_BASE, cargar_fuentes, validar_fuentes


def test_fuentes_catalogo_completo():
    fuentes = cargar_fuentes()
    assert fuentes["zona_horaria"] == "America/New_York"
    assert set(fuentes["fuentes"]) == {"NYFED_SOFR", "NYFED_SRP", "CFTC_COT_SP500"}
    for nombre, cfg in fuentes["fuentes"].items():
        for campo in CAMPOS_BASE:
            assert cfg.get(campo), f"{nombre} sin {campo}"


def test_fuentes_rechaza_campo_faltante():
    fuentes = copy.deepcopy(cargar_fuentes())
    del fuentes["fuentes"]["NYFED_SRP"]["operation_type_incluido"]
    with pytest.raises(RuntimeError, match="sin campos"):
        validar_fuentes(fuentes)


def test_fuentes_rechaza_fuente_desconocida():
    fuentes = copy.deepcopy(cargar_fuentes())
    fuentes["fuentes"]["OTRA"] = {"nombre": "x"}
    with pytest.raises(RuntimeError, match="desconocida"):
        validar_fuentes(fuentes)
