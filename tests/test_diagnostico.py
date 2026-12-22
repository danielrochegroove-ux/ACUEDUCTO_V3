import copy

import numpy as np
import pandas as pd
import pytest

from acueducto_v3 import diagnostico
from acueducto_v3.metrics import registro


def test_reglas_validas(reglas):
    assert reglas["version"] == 1
    assert 0 < reglas["cortes_estado"]["estres"] < reglas["cortes_estado"]["atencion"] < reglas["cortes_estado"]["sano"]
    eg = reglas["estado_global"]
    assert eg["indice"] in {"media_eslabones", "mediana_eslabones"}
    assert int(eg["minimo_semanas"]) >= 1
    cg = eg["cortes_estado_global"]
    assert 0 < cg["estres"] < cg["atencion"] < cg["sano"] <= 1
    fg = eg["frecuencias_objetivo"]
    assert fg == {"crisis": 0.10, "estres": 0.15, "atencion": 0.25, "sano": 0.50}
    assert cg["estres"] == pytest.approx(fg["crisis"])
    assert cg["atencion"] == pytest.approx(fg["crisis"] + fg["estres"])
    assert cg["sano"] == pytest.approx(fg["crisis"] + fg["estres"] + fg["atencion"])
    assert "semaforo" not in reglas
    assert reglas["ventana_estado_semanas"] >= reglas["minimo_estado_semanas"]

    malas = copy.deepcopy(reglas)
    malas["cortes_estado"]["atencion"] = 0.90
    with pytest.raises(RuntimeError, match="cortes de estado"):
        diagnostico.validar_reglas(malas)

    malas2 = copy.deepcopy(reglas)
    del malas2["estado_global"]["frecuencias_objetivo"]
    with pytest.raises(RuntimeError, match="falta estado_global.frecuencias_objetivo"):
        diagnostico.validar_reglas(malas2)

    malas3 = copy.deepcopy(reglas)
    malas3["estado_global"]["frecuencias_objetivo"]["sano"] = 0.60
    with pytest.raises(RuntimeError, match="deben sumar 1"):
        diagnostico.validar_reglas(malas3)

    malas4 = copy.deepcopy(reglas)
    malas4["estado_global"]["cortes_estado_global"]["atencion"] = 0.40
    with pytest.raises(RuntimeError, match="no coinciden con frecuencias"):
        diagnostico.validar_reglas(malas4)

    malas5 = copy.deepcopy(reglas)
    malas5["estado_global"]["indice"] = "minimo"
    with pytest.raises(RuntimeError, match="indice invalido"):
        diagnostico.validar_reglas(malas5)

    malas6 = copy.deepcopy(reglas)
    malas6["estado_global"]["tope_luz"]["no_verde_si_eslabon_estado"] = "TODO"
    with pytest.raises(RuntimeError, match="tope_luz"):
        diagnostico.validar_reglas(malas6)


def test_registro_metricas_completo():
    codigos = [m.codigo for m in registro.METRICAS]
    assert len(codigos) == len(set(codigos))
    for metrica in registro.METRICAS:
        assert metrica.nombre and metrica.descripcion and metrica.formula_texto
        assert callable(metrica.calcular)
        if metrica.puntua:
            assert metrica.polaridad in {"alto_malo", "bajo_malo"}
            assert metrica.eslabon in set(registro.ESLABONES_PUNTUAN) | {registro.ESLABON_SATELITE}
        else:
            assert metrica.polaridad is None

    for eslabon in registro.ESLABONES_PUNTUAN + [registro.ESLABON_SATELITE]:
        assert registro.metricas_que_puntuan(eslabon), f"{eslabon} sin metricas"

    fondeo = {m.codigo for m in registro.metricas_que_puntuan("FONDEO")}
    assert fondeo == {
        "FONDEO_sofr_iorb_prom",
        "FONDEO_sofr_iorb_max",
        "FONDEO_effr_iorb_prom",
        "FONDEO_effr_iorb_max",
        "FONDEO_srp_prom_4s",
    }
    contexto = {m.codigo for m in registro.METRICAS if not m.puntua}
    assert "FONDEO_contexto_volumen_sofr" in contexto
    assert "FUENTE_contexto_rrp_nivel" in contexto


def test_percentil_propio_degenerado_y_sin_lookahead():
    indice = pd.date_range("2025-01-03", periods=120, freq="W-FRI")
    constante = pd.Series([5.0] * 120, index=indice)
    pct, degenerada = diagnostico.percentil_propio(constante, 78)
    assert degenerada is True
    assert pct.isna().all()

    serie = pd.Series(np.arange(120, dtype=float), index=indice)
    pct_completo, degenerada2 = diagnostico.percentil_propio(serie, 78)
    assert degenerada2 is False
    assert pct_completo.iloc[:77].isna().all()
    assert pct_completo.iloc[77:].notna().all()
    assert ((pct_completo.dropna() >= 0) & (pct_completo.dropna() <= 1)).all()

    futuro_agregado = pd.concat(
        [serie, pd.Series([-1000.0] * 50, index=pd.date_range("2027-04-23", periods=50, freq="W-FRI"))]
    )
    pct_con_futuro, _ = diagnostico.percentil_propio(futuro_agregado, 78)
    assert pct_con_futuro.iloc[:120].equals(pct_completo)


def test_estados_y_eslabon_debil_coherentes(diag, reglas):
    links = registro.ESLABONES_PUNTUAN
    eg = reglas["estado_global"]
    cg = eg["cortes_estado_global"]
    peor = diag[[f"{e}_peor_salud" for e in links]]
    indice_esperado = (
        peor.mean(axis=1, skipna=False)
        if eg["indice"] == "media_eslabones"
        else peor.median(axis=1, skipna=False)
    )
    pct_esperado = indice_esperado.expanding(min_periods=int(eg["minimo_semanas"])).rank(pct=True)
    validos = pct_esperado.notna()
    assert validos.any()
    pd.testing.assert_series_equal(
        diag["indice_global"].dropna(), indice_esperado.dropna(), check_names=False
    )
    pd.testing.assert_series_equal(
        diag["pct_global"].dropna(), pct_esperado.dropna(), check_names=False
    )
    for fecha in diag.index[validos]:
        fila = diag.loc[fecha]
        pcts = [fila[f"{e}_pct"] for e in links]
        assert fila["eslabon_debil"] == links[int(np.argmin(pcts))]
        estado = diagnostico.pct_a_estado_cortes(fila["pct_global"], cg)
        assert fila["estado_global"] == estado
        hay_crisis = any(fila[f"{e}_estado"] == "CRISIS" for e in links)
        if estado in {"ESTRES", "CRISIS"}:
            assert fila["luz"] == "ROJA"
        elif estado == "ATENCION":
            assert fila["luz"] == "AMARILLA"
        else:
            assert fila["luz"] == ("AMARILLA" if hay_crisis else "VERDE")
        if fila["luz"] == "VERDE":
            assert not hay_crisis
    # El cálculo global solo usa información conocida hasta cada fecha (sin futuro).
    futuro = pd.concat([
        diag["indice_global"],
        pd.Series([-1000.0] * 50, index=pd.date_range("2027-04-23", periods=50, freq="W-FRI")),
    ])
    pct_con_futuro = futuro.expanding(min_periods=int(eg["minimo_semanas"])).rank(pct=True)
    pd.testing.assert_series_equal(
        pct_con_futuro.loc[diag["pct_global"].dropna().index],
        diag["pct_global"].dropna(),
        check_names=False,
    )


def test_diagnostico_golden_2026_12_18(diag):
    fila = diag.loc["2026-12-18"]
    assert fila["luz"] == "ROJA"
    assert fila["estado_global"] == "CRISIS"
    assert fila["eslabon_debil"] == "FUENTE"
    assert fila["indice_global"] == pytest.approx(0.157471, abs=1e-4)
    assert fila["pct_global"] == pytest.approx(0.064706, abs=1e-4)
    assert fila["FUENTE_estado"] == "CRISIS"
    assert fila["FUENTE_peor"] == "FUENTE_transmision"
    assert fila["FONDEO_estado"] == "CRISIS"
    assert fila["FONDEO_peor"] == "FONDEO_srp_prom_4s"
    assert fila["CONDUCTOS_estado"] == "ATENCION"
    assert fila["CONDUCTOS_peor"] == "CONDUCTOS_fed_26s"
    assert fila["BANCOS_estado"] == "ATENCION"
    assert fila["BANCOS_peor"] == "BANCOS_desincronia_8s"
    assert fila["MERCADOS_estado"] == "ESTRES"
    assert fila["MERCADOS_peor"] == "MERCADOS_nfci_vel_8s"
    assert fila["CHINA_estado"] == "NEUTRO"
    assert int(fila["semanas_global_en_estado"]) == 13
    assert int(fila["semanas_eslabon_debil"]) == 1
    assert diag.attrs.get("degeneradas") == []
    assert diag["estado_global"].first_valid_index() == pd.Timestamp("2024-09-13")
    assert int(diag["estado_global"].notna().sum()) == 119
    assert int(diag["estado_global"].notna().sum()) == 119
    # Frecuencias realizadas en el histórico PIT (no 92% CRISIS).
    conteos = diag["estado_global"].dropna().value_counts().to_dict()
    assert conteos == {"SANO": 62, "CRISIS": 22, "ATENCION": 18, "ESTRES": 17}
    assert diag["luz"].dropna().value_counts().to_dict() == {
        "AMARILLA": 70, "ROJA": 39, "VERDE": 10,
    }
    # Tope anti-escondite: ninguna semana VERDE tiene un eslabon en CRISIS; hay
    # semanas SANO que bajan a AMARILLA por tener un eslabon en CRISIS.
    verde = diag[diag["luz"] == "VERDE"]
    assert len(verde) > 0
    for _, fila_v in verde.iterrows():
        assert not any(fila_v[f"{e}_estado"] == "CRISIS" for e in ("FUENTE", "FONDEO", "CONDUCTOS", "BANCOS", "MERCADOS"))
    tapadas = diag[(diag["luz"] == "AMARILLA") & (diag["estado_global"] == "SANO")]
    assert len(tapadas) > 0
    for _, fila_t in tapadas.iterrows():
        assert any(fila_t[f"{e}_estado"] == "CRISIS" for e in ("FUENTE", "FONDEO", "CONDUCTOS", "BANCOS", "MERCADOS"))
    # Con salud directa, el percentil del eslabón es la salud del peor indicador.
    for eslabon in ("FUENTE", "FONDEO", "CONDUCTOS", "BANCOS", "MERCADOS", "CHINA"):
        assert fila[f"{eslabon}_pct"] == pytest.approx(fila[f"{eslabon}_peor_salud"])


def test_diagnostico_respeta_registro_personalizado(panel_construido, reglas):
    extra = registro.Metrica(
        "FUENTE_prueba_extra",
        "FUENTE",
        "Prueba de registro personalizado",
        "Serie creciente de prueba para verificar que el registro parametrizado se usa.",
        "indice(panel)",
        "bajo_malo",
        True,
        lambda p: pd.Series(np.arange(len(p), dtype=float), index=p.index),
    )
    diag_custom = diagnostico.calcular_diagnostico(panel_construido, reglas, registro.METRICAS + (extra,))
    assert "FUENTE_prueba_extra_pct" in diag_custom.columns
    assert pd.isna(diag_custom["FUENTE_prueba_extra_pct"].iloc[0])


def test_reglas_validan_china_vulnerabilidad_y_ventanas(reglas):
    malas_china = copy.deepcopy(reglas)
    del malas_china["china"]["neutro_menor_que"]
    with pytest.raises(RuntimeError, match="china.neutro_menor_que"):
        diagnostico.validar_reglas(malas_china)

    malas_vuln = copy.deepcopy(reglas)
    del malas_vuln["vulnerabilidad"]["presion_minimo_semanas"]
    with pytest.raises(RuntimeError, match="vulnerabilidad.presion_minimo_semanas"):
        diagnostico.validar_reglas(malas_vuln)

    malas_ventana = copy.deepcopy(reglas)
    malas_ventana["minimo_estado_semanas"] = 999
    with pytest.raises(RuntimeError, match="ventanas de estado"):
        diagnostico.validar_reglas(malas_ventana)


def test_formato_pct_max_historico_distingue_muy_bajo():
    assert diagnostico.formato_pct_max_historico(float("nan")) == "sin dato"
    assert diagnostico.formato_pct_max_historico(0.0) == "0.0%"
    assert diagnostico.formato_pct_max_historico(0.000183) == "<0.1%"
    assert diagnostico.formato_pct_max_historico(0.001) == "0.1%"
    assert diagnostico.formato_pct_max_historico(0.25) == "25.0%"


def test_vulnerabilidad_falla_si_falta_dato_al_corte(reglas):
    panel = _panel_sintetico_vulnerabilidad(False).copy()
    panel.iloc[-1, panel.columns.get_loc("RRP")] = np.nan
    with pytest.raises(RuntimeError, match="faltan datos al corte"):
        diagnostico.evaluar_vulnerabilidad(panel, reglas)


def test_canario_de_futuro_en_diagnostico(panel_construido, diag, reglas):
    fecha_corte = pd.Timestamp("2026-12-04")
    panel_corto = panel_construido.loc[:fecha_corte]
    diag_corto = diagnostico.calcular_diagnostico(panel_corto, reglas)
    comun = diag_corto.index
    for columna in diag_corto.columns:
        a = diag_corto[columna]
        b = diag.loc[comun, columna]
        if pd.api.types.is_numeric_dtype(a):
            np.testing.assert_allclose(a.to_numpy(dtype=float), b.to_numpy(dtype=float), rtol=1e-12, atol=1e-12, equal_nan=True)
        else:
            assert list(a.fillna("<NA>")) == list(b.fillna("<NA>")), columna


def _panel_sintetico_vulnerabilidad(estres: bool) -> pd.DataFrame:
    n = 60
    indice = pd.date_range("2025-01-03", periods=n, freq="W-FRI")
    datos = pd.DataFrame(index=indice)
    pasos = np.arange(n, dtype=float)
    if estres:
        datos["RRP"] = np.where(pasos == 0, 1000.0, 10.0)
        datos["TGA"] = 1000.0 + 10.0 * pasos
        datos["RESERVAS"] = 1000.0 - 5.0 * pasos
        datos["DFF"] = 1.0 + 0.05 * pasos
        presion = np.linspace(0.0, 1.0, n)
        presion[-5:] = 50.0
        datos["SOFR_IORB_bp_sem_prom"] = presion
        srp = np.zeros(n)
        srp[-8:-4] = 5.0
        srp[-4:] = 10.0
        datos["SRP_prom_4s_millones"] = srp
        datos["SRP_uso_dia_millones"] = 10.0
        datos["SRP_max_4s_millones"] = 10.0
        datos["SRP_max_4s_fecha"] = indice[-1]
    else:
        datos["RRP"] = 1000.0
        datos["TGA"] = 1000.0 - 10.0 * pasos
        datos["RESERVAS"] = 1000.0 + 5.0 * pasos
        datos["DFF"] = 5.0 - 0.05 * pasos
        datos["SOFR_IORB_bp_sem_prom"] = np.linspace(10.0, 1.0, n)
        datos["SRP_prom_4s_millones"] = 0.0
        datos["SRP_uso_dia_millones"] = 0.0
        datos["SRP_max_4s_millones"] = 0.0
        datos["SRP_max_4s_fecha"] = indice[-1]
    return datos


def test_vulnerabilidad_sintetica_estres_y_calma(reglas):
    estres = diagnostico.evaluar_vulnerabilidad(_panel_sintetico_vulnerabilidad(True), reglas)
    assert estres["colchon_rrp_agotado"] is True
    assert estres["colchon_rrp_bajo"] is True
    assert estres["drenaje_tga_reservas"] is True
    assert estres["fed_apretando"] is True
    assert estres["fed_apretando_con_colchon_bajo"] is True
    assert estres["presion_fondeo_alta"] is True
    assert estres["srp_creciente"] is True
    assert estres["uso_srp_o_presion_alta"] is True
    assert len(estres["activas"]) >= 4

    calma = diagnostico.evaluar_vulnerabilidad(_panel_sintetico_vulnerabilidad(False), reglas)
    assert calma["colchon_rrp_agotado"] is False
    assert calma["colchon_rrp_bajo"] is False
    assert calma["drenaje_tga_reservas"] is False
    assert calma["fed_apretando_con_colchon_bajo"] is False
    assert calma["presion_fondeo_alta"] is False
    assert calma["srp_creciente"] is False
    assert calma["activas"] == []


def test_vulnerabilidad_real_ultimo_corte(panel_construido, reglas):
    v = diagnostico.evaluar_vulnerabilidad(panel_construido, reglas)
    assert v["fecha"] == "2026-12-18"
    assert v["colchon_rrp_agotado"] is True
    assert v["colchon_rrp_bajo"] is True
    assert v["drenaje_tga_reservas"] is True
    assert v["tga_4s_millones"] == pytest.approx(32_089.0)
    assert v["reservas_4s_millones"] == pytest.approx(-82_317.0)
    assert v["fed_apretando"] is True
    assert v["fed_apretando_con_colchon_bajo"] is True
    assert v["presion_fondeo_alta"] is True
    assert v["srp_creciente"] is True
    assert v["srp_uso_dia_millones"] == pytest.approx(1_002.0)
    assert v["srp_max_4s_millones"] == pytest.approx(41_668.0)
    assert v["srp_max_4s_fecha"] == "2026-11-30"
    assert any("pico diario en las últimas 4 semanas 41,668 M USD el 2026-11-30" in a for a in v["activas"])
    assert any("último día 1,002 M USD" in a for a in v["activas"])
    assert v["activas"]


def test_resumen_ultimo(diag, reglas):
    resumen = diagnostico.resumen_ultimo(diag, reglas)
    assert resumen["fecha"] == "2026-12-18"
    assert resumen["luz"] == "ROJA"
    assert resumen["estado_global"] == "CRISIS"
    assert resumen["eslabon_debil"] == "FUENTE"
    assert set(resumen["eslabones"]) == set(registro.ESLABONES_PUNTUAN) | {"CHINA"}
    assert resumen["degeneradas"] == []
