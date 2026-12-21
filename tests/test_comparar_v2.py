import pandas as pd
import pytest

from acueducto_v3 import comparar_v2

pytestmark = pytest.mark.skipif(
    not (comparar_v2.V2_ROOT_DEFAULT / comparar_v2.V2_PANEL_REL).exists(),
    reason="v2 no esta disponible para la corrida paralela",
)


@pytest.fixture(scope="session")
def comparacion(panel_construido, diag, reglas):
    return comparar_v2.analizar(panel_v3=panel_construido, diag_v3=diag, reglas=reglas)


def test_panel_comparacion_calendario_y_causas(comparacion):
    panel = comparacion["panel"]
    assert panel["semanas_comunes"] == 311
    assert panel["v2_total"] == 862
    assert panel["v3_total"] == 311
    assert panel["indices_iguales_desde_2021"] is True
    tabla = panel["tabla"].set_index("columna_v2")
    assert (tabla["causa"].astype(str).str.len() > 0).all()
    for igual in ("WALCL", "CO_OpenInterest", "CO_AssetMgr_Net", "CO_LevFunds_Net"):
        assert int(tabla.loc[igual, "con_diferencia"]) == 0
    assert int(tabla.loc["DRTSCILM", "con_diferencia"]) == 0
    for distinto in ("RRP", "TOTLL", "NFCI", "DGS10", "CN_CreditoPIB"):
        assert int(tabla.loc[distinto, "con_diferencia"]) > 0


def test_diagnostico_golden_corrida_paralela(comparacion):
    diag = comparacion["diag"]
    assert diag["ultima_fecha"] == "2026-12-18"
    ultimo = diag["ultimo_tabla"].set_index("aspecto")
    assert ultimo.loc["Luz", "v2"] == "VERDE"
    assert ultimo.loc["Luz", "v3"] == "ROJA"
    assert ultimo.loc["Estado global", "v2"] == "SANO"
    assert ultimo.loc["Estado global", "v3"] == "ESTRES"
    assert ultimo.loc["Percentil global", "v2"] == "78.1%"
    assert ultimo.loc["Percentil global", "v3"] == "14.8%"
    assert diag["semanas_luz_comparable"] == 41
    assert diag["coinciden_luz"] == 4
    assert diag["luces_v2"] == {"AMARILLA": 197, "VERDE": 80, "ROJA": 34}
    assert diag["links"].set_index("eslabon").loc["FUENTE", "ultimo_estado_v2"] == "SANO"
    assert diag["links"].set_index("eslabon").loc["FUENTE", "ultimo_estado_v3"] == "ESTRES"
    assert diag["links"].set_index("eslabon").loc["CONDUCTOS", "ultimo_estado_v2"] == "SANO"
    assert diag["links"].set_index("eslabon").loc["CONDUCTOS", "ultimo_estado_v3"] == "ESTRES"


def test_contrafactuales_separan_regla_y_calibracion(comparacion):
    diag = comparacion["diag"]
    contra = diag["contrafactual_v3_sobre_v2"]
    assert contra["luz"] == "AMARILLA"
    assert contra["estado_global"] == "SANO"
    assert contra["pct_global"] == pytest.approx(0.4423, abs=1e-3)
    assert contra["conteos_desde_2021"]["ROJA"] == 173
    assert diag["contrafactual_v2_sobre_v3_5"]["semanas_con_lectura"] == 0
    assert diag["contrafactual_v2_sobre_v3_4"]["semanas_con_lectura"] == 0


def test_replica_semaforo_v2_y_recientes(comparacion):
    d2 = comparacion["v2_diag"]
    luz2 = comparar_v2.luz_v2_desde_diagnostico(d2)
    assert luz2.loc["2026-12-18"] == "VERDE"
    recientes = comparacion["diag"]["recientes"]
    assert list(recientes["fecha"])[-1] == "2026-12-18"
    assert len(recientes) == 13
    assert (recientes["v3_luz"] == "ROJA").all()
    assert recientes["v2_luz"].isin(["VERDE", "AMARILLA"]).all()


def test_documento_diferencias_completo(comparacion):
    texto = comparar_v2.generar_markdown(comparacion, generado_en="2026-12-21 00:00 UTC")
    for clave in (
        "## 1. Resumen ejecutivo",
        "## 2. Comparación del panel",
        "## 3. Correcciones de datos en v3",
        "## 4. Diferencia de reglas de diagnóstico",
        "## 5. Comparación del diagnóstico",
        "## 6. Separación de causas",
        "## 7. Conclusión y pendientes",
        "TOTLL",
        "NFCI",
        "FONDEO",
        "AMARILLA",
        "contrafactual",
    ):
        assert clave in texto, clave
    assert "| fecha | v2_luz | v3_luz |" in texto
    assert "| 2026-12-18 | VERDE | ROJA |" in texto
    assert "nan%" not in texto
    assert "SLOOS." not in texto.split("Columnas nuevas de v3 sin equivalente en v2 (FONDEO y derivados):")[1].split(".")[0]
