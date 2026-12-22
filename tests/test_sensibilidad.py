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
        "doble_capa_min_104",
        "doble_capa_ventana_156",
        "cortes_permisivos",
        "cortes_exigentes",
        "global_indice_mediana",
        "global_min_78",
        "global_min_104",
        "agregacion_dos_peores",
        "doble_capa",
    ):
        assert esperado in nombres
    por_nombre = {v["nombre"]: v["reglas"] for v in variantes}
    assert por_nombre["indicador_104"]["ventana_minima_indicador_semanas"] == 104
    assert por_nombre["agregacion_dos_peores"]["agregacion_eslabon"] == "dos_peores"
    assert por_nombre["base"]["estado_eslabon_modo"] == "salud_directa"
    assert por_nombre["base"]["estado_global"]["indice"] == "media_eslabones"
    assert por_nombre["base"]["estado_global"]["minimo_semanas"] == 52
    assert por_nombre["doble_capa"]["estado_eslabon_modo"] == "percentil_historico"
    assert por_nombre["doble_capa_min_104"]["minimo_estado_semanas"] == 104
    assert por_nombre["doble_capa_ventana_156"]["ventana_estado_semanas"] == 156
    assert por_nombre["global_indice_mediana"]["estado_global"]["indice"] == "mediana_eslabones"
    assert por_nombre["global_min_78"]["estado_global"]["minimo_semanas"] == 78
    assert por_nombre["global_min_104"]["estado_global"]["minimo_semanas"] == 104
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
    assert set(con_lectura["luz_ultimo"]) == {"ROJA", "AMARILLA"}
    assert not tabla["sin_lectura_ultimo"].any()
    assert tabla.loc["base", "modo_estado"] == "salud_directa"
    assert tabla.loc["base", "indice_global"] == "media_eslabones"
    assert int(tabla.loc["base", "min_global"]) == 52
    assert tabla.loc["base", "estado_ultimo"] == "CRISIS"
    assert tabla.loc["base", "pct_global_ultimo"] == pytest.approx(0.0647, abs=1e-3)
    assert tabla.loc["base", "primer_global"] == "2024-09-13"
    assert int(tabla.loc["base", "n_global"]) == 119
    assert tabla.loc["indicador_104", "debil_ultimo"] == "FUENTE"
    assert bool(tabla.loc["indicador_104", "cambia_lectura_ultimo"]) is False
    assert tabla.loc["doble_capa", "modo_estado"] == "percentil_historico"
    assert tabla.loc["doble_capa", "pct_global_ultimo"] == pytest.approx(0.0647, abs=1e-3)
    assert bool(tabla.loc["doble_capa", "cambia_lectura_ultimo"]) is True
    for link in ("FONDEO", "CONDUCTOS", "BANCOS", "MERCADOS"):
        assert link in tabla.loc["doble_capa", "links_cambiados_ultimo"]
    assert tabla.loc["doble_capa_ventana_156", "debil_ultimo"] == "CONDUCTOS"
    assert tabla.loc["doble_capa_min_104", "estado_ultimo"] == "CRISIS"
    assert tabla.loc["global_indice_mediana", "estado_ultimo"] == "SANO"
    assert tabla.loc["global_indice_mediana", "luz_ultimo"] == "AMARILLA"
    assert tabla.loc["global_indice_mediana", "pct_global_ultimo"] == pytest.approx(0.594, abs=1e-3)
    assert bool(tabla.loc["global_indice_mediana", "cambia_lectura_ultimo"]) is True
    assert bool(tabla.loc["global_min_78", "cambia_lectura_ultimo"]) is False
    assert bool(tabla.loc["global_min_104", "cambia_lectura_ultimo"]) is False
    assert int(tabla.loc["global_min_78", "n_global"]) == 93
    assert int(tabla.loc["global_min_104", "n_global"]) == 67
    assert tabla.loc["agregacion_dos_peores", "debil_ultimo"] == "FONDEO"
    assert tabla.loc["agregacion_dos_peores", "pct_global_ultimo"] == pytest.approx(0.029, abs=1e-3)
    assert "CONDUCTOS" in tabla.loc["cortes_exigentes", "links_cambiados_ultimo"]
    assert bool(tabla.loc["cortes_exigentes", "cambia_lectura_ultimo"]) is True


def test_paradoja_fondeo_numeros(resultado_sensibilidad):
    fondeo = resultado_sensibilidad["fondeo"]
    assert fondeo["fecha"] == "2026-12-18"
    assert len(fondeo["metricas"]) == 5
    assert fondeo["peor_codigo_actual"] == "FONDEO_srp_prom_4s"
    assert fondeo["peor_salud_actual"] == pytest.approx(0.039, abs=1e-3)
    assert fondeo["pct_eslabon_actual"] == pytest.approx(0.039, abs=1e-3)
    assert fondeo["estado_actual"] == "CRISIS"
    assert fondeo["pct_eslabon_doble"] == pytest.approx(0.4488, abs=1e-3)
    assert fondeo["estado_doble"] == "SANO"
    assert fondeo["peor_salud_actual"] < 0.10
    assert fondeo["pct_eslabon_doble"] > 0.40
    assert fondeo["degeneradas"] == []


def test_frecuencias_globales_por_epoca(resultado_sensibilidad):
    frec = resultado_sensibilidad["frecuencias"].set_index("epoca")
    assert frec.loc["2021-2022", "n_semanas"] == "0"
    assert frec.loc["2021-2022", "CRISIS"] == "sin diagnostico"
    assert frec.loc["2023-2024", "n_semanas"] == "16"
    assert frec.loc["2023-2024", "SANO"] == "93.8%"
    assert frec.loc["2023-2024", "ESTRES"] == "6.2%"
    assert frec.loc["2025-2026", "n_semanas"] == "103"
    assert frec.loc["2025-2026", "CRISIS"] == "21.4%"
    assert frec.loc["2025-2026", "SANO"] == "45.6%"
    assert frec.loc["Total", "n_semanas"] == "119"
    assert frec.loc["Total", "CRISIS"] == "18.5%"
    assert frec.loc["Total", "ESTRES"] == "14.3%"
    assert frec.loc["Total", "ATENCION"] == "15.1%"
    assert frec.loc["Total", "SANO"] == "52.1%"
    assert frec.loc["Objetivo (pre-fijado)", "CRISIS"] == "10.0%"
    assert frec.loc["Objetivo (pre-fijado)", "SANO"] == "50.0%"


def test_markdown_de_sensibilidad_limpio(resultado_sensibilidad):
    texto = sensibilidad.generar_markdown(resultado_sensibilidad, generado_en="2026-12-21 00:00 UTC")
    assert "# Sensibilidad del diagnóstico" in texto
    assert "Paradoja FONDEO" in texto
    assert "Frecuencias globales por época" in texto
    assert "| 2023-2024 | 16 | 0.0% | 6.2% | 0.0% | 93.8% |" in texto
    assert "| Objetivo (pre-fijado) | - | 10.0% | 15.0% | 25.0% | 50.0% |" in texto
    assert "Frecuencias objetivo global" in texto
    assert "Realizadas en el histórico PIT" in texto
    assert "`doble_capa`" in texto
    assert "| base |" in texto
    assert "| doble_capa |" in texto
    assert "| doble_capa_min_104 |" in texto
    assert "| doble_capa_ventana_156 |" in texto
    assert "| global_indice_mediana |" in texto
    assert "nan%" not in texto
    assert "luz nan" not in texto
