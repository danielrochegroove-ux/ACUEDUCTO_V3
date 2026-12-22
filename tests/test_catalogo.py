import copy

import pytest

from acueducto_v3.contracts.catalogo import CAMPOS_SERIE, cargar_catalogo, validar_catalogo

SERIES_ESPERADAS = {
    "SOFR", "EFFR", "IORB",
    "WALCL", "WRBWFRBL", "WDTGAL", "RRPONTSYD",
    "DFF", "DGS10", "DGS2",
    "TOTLL", "TLAACBW027SBOG", "DRTSCILM",
    "NFCI", "VIXCLS", "BAA10Y",
    "TRESEGCNM052N", "DEXCHUS", "QCNCAM770A", "QCNR628BIS",
}


def test_catalogo_completo(catalogo):
    assert catalogo["version"] == 1
    assert catalogo["zona_horaria"] == "America/New_York"
    assert catalogo["inicio_calibracion"] == "2021-01-01"
    assert set(catalogo["series"]) == SERIES_ESPERADAS
    for codigo, cfg in catalogo["series"].items():
        for campo in CAMPOS_SERIE:
            assert campo in cfg, f"{codigo} sin {campo}"
        assert cfg["unidades"], f"{codigo} sin unidades"
        assert cfg["vintages"] is True
        tiene_habiles = "lag_dias_habiles" in cfg
        tiene_calendario = "lag_dias_calendario" in cfg
        assert tiene_habiles != tiene_calendario, f"{codigo} debe tener un solo tipo de lag"


def test_catalogo_piloto_fondeo(catalogo):
    for codigo in ("SOFR", "EFFR", "IORB"):
        cfg = catalogo["series"][codigo]
        assert cfg["eslabon"] == "FONDEO"
        assert cfg["unidades"] == "porcentaje"
        assert cfg["lag_dias_habiles"] == 1
        assert cfg["hora_conocido"] == "08:00"


def test_catalogo_rechaza_campo_faltante():
    catalogo = copy.deepcopy(cargar_catalogo())
    del catalogo["series"]["SOFR"]["hora_conocido"]
    with pytest.raises(RuntimeError, match="sin campos"):
        validar_catalogo(catalogo)


def test_catalogo_rechaza_frecuencia_invalida():
    catalogo = copy.deepcopy(cargar_catalogo())
    catalogo["series"]["SOFR"]["frecuencia"] = "cada_rato"
    with pytest.raises(RuntimeError, match="frecuencia invalida"):
        validar_catalogo(catalogo)


def test_catalogo_exige_exactamente_un_lag():
    base = cargar_catalogo()

    sin_lag = copy.deepcopy(base)
    del sin_lag["series"]["SOFR"]["lag_dias_habiles"]
    with pytest.raises(RuntimeError, match="exactamente uno"):
        validar_catalogo(sin_lag)

    doble_lag = copy.deepcopy(base)
    doble_lag["series"]["SOFR"]["lag_dias_calendario"] = 1
    with pytest.raises(RuntimeError, match="exactamente uno"):
        validar_catalogo(doble_lag)
