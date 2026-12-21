import pytest

from acueducto_v3 import diagnostico, sensibilidad


@pytest.fixture(scope="session")
def resultado_sensibilidad(panel_construido, reglas):
    return sensibilidad.analizar_sensibilidad(panel_construido, reglas)


def test_variantes_cubren_umbrales_ventanas_y_agregacion(reglas):
    variantes = sensibilidad.variantes_sensibilidad(reglas)
    nombres = [v["nombre"] for v in variantes]
    assert nombres[0] == "base"
    for esperado in (
        "indicador_104",
        "indicador_130",
        "estado_min_104",
        "ventana_estado_156",
        "cortes_permisivos",
        "cortes_exigentes",
        "semaforo_permisivo",
        "semaforo_exigente",
        "agregacion_dos_peores",
        "salud_directa",
    ):
        assert esperado in nombres
    por_nombre = {v["nombre"]: v["reglas"] for v in variantes}
    assert por_nombre["indicador_104"]["ventana_minima_indicador_semanas"] == 104
    assert por_nombre["agregacion_dos_peores"]["agregacion_eslabon"] == "dos_peores"
    assert por_nombre["salud_directa"]["estado_eslabon_modo"] == "salud_directa"
    assert por_nombre["base"]["agregacion_eslabon"] == "peor"


def test_reglas_rechazan_agregacion_y_modo_invalidos(reglas):
    import copy

    mala = copy.deepcopy(reglas)
    mala["agregacion_eslabon"] = "promedio"
    with pytest.raises(RuntimeError, match="agregacion_eslabon"):
        diagnostico.validar_reglas(mala)

    mala2 = copy.deepcopy(reglas)
    mala2["estado_eslabon_modo"] = "otra"
    with pytest.raises(RuntimeError, match="estado_eslabon_modo"):
        diagnostico.validar_reglas(mala2)


def test_base_de_sensibilidad_coincide_con_diagnostico(resultado_sensibilidad, diag):
    base = resultado_sensibilidad["tabla"].set_index("variante").loc["base"]
    ultimo = diag.iloc[-1]
    assert base["luz_ultimo"] == ultimo["luz"]
    assert base["estado_ultimo"] == ultimo["estado_global"]
    assert base["debil_ultimo"] == ultimo["eslabon_debil"]
    assert base["pct_global_ultimo"] == pytest.approx(float(ultimo["pct_global"]))
    assert bool(base["sin_lectura_ultimo"]) is False
    assert bool(base["cambia_lectura_ultimo"]) is False
    assert base["coincide_luz_pct"] == pytest.approx(1.0)


def test_conclusiones_golden_de_sensibilidad(resultado_sensibilidad):
    tabla = resultado_sensibilidad["tabla"].set_index("variante")
    con_lectura = tabla[~tabla["sin_lectura_ultimo"]]
    assert set(con_lectura["luz_ultimo"]) == {"ROJA"}
    assert bool(tabla.loc["indicador_130", "sin_lectura_ultimo"]) is True
    assert bool(tabla.loc["indicador_130", "cambia_lectura_ultimo"]) is False

    assert tabla.loc["indicador_104", "estado_ultimo"] == "CRISIS"
    assert tabla.loc["indicador_104", "debil_ultimo"] == "CONDUCTOS"
    assert tabla.loc["ventana_estado_156", "estado_ultimo"] == "CRISIS"
    assert tabla.loc["ventana_estado_156", "debil_ultimo"] == "CONDUCTOS"
    assert tabla.loc["agregacion_dos_peores", "debil_ultimo"] == "CONDUCTOS"
    assert tabla.loc["agregacion_dos_peores", "pct_global_ultimo"] == pytest.approx(0.183, abs=1e-3)
    assert tabla.loc["salud_directa", "estado_ultimo"] == "CRISIS"
    assert tabla.loc["salud_directa", "pct_global_ultimo"] == pytest.approx(0.039, abs=1e-3)
    assert "FONDEO" in tabla.loc["cortes_exigentes", "links_cambiados_ultimo"]
    assert bool(tabla.loc["estado_min_104", "cambia_lectura_ultimo"]) is False
    assert bool(tabla.loc["semaforo_permisivo", "cambia_lectura_ultimo"]) is False
    assert bool(tabla.loc["semaforo_exigente", "cambia_lectura_ultimo"]) is False


def test_paradoja_fondeo_numeros(resultado_sensibilidad):
    fondeo = resultado_sensibilidad["fondeo"]
    assert fondeo["fecha"] == "2026-12-18"
    assert len(fondeo["metricas"]) == 5
    assert fondeo["peor_codigo_actual"] == "FONDEO_srp_prom_4s"
    assert fondeo["peor_salud_actual"] == pytest.approx(0.039, abs=1e-3)
    assert fondeo["pct_eslabon_actual"] == pytest.approx(0.4488, abs=1e-3)
    assert fondeo["estado_actual"] == "SANO"
    assert fondeo["peor_salud_actual"] < 0.10
    assert fondeo["pct_eslabon_actual"] > 0.40
    assert fondeo["degeneradas"] == []


def test_markdown_de_sensibilidad_limpio(resultado_sensibilidad):
    texto = sensibilidad.generar_markdown(resultado_sensibilidad, generado_en="2026-12-21 00:00 UTC")
    assert "# Sensibilidad del diagnóstico" in texto
    assert "Paradoja FONDEO" in texto
    assert "Variantes **sin lectura**" in texto
    assert "`indicador_130`" in texto
    assert "nan%" not in texto
    assert "luz nan" not in texto
    assert "| base |" in texto
    assert "| salud_directa |" in texto
