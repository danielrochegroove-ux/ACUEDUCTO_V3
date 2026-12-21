import copy

import numpy as np
import pandas as pd
import pytest

from acueducto_v3 import diagnostico
from acueducto_v3.metrics import registro


def test_reglas_validas(reglas):
    assert reglas["version"] == 1
    assert 0 < reglas["cortes_estado"]["estres"] < reglas["cortes_estado"]["atencion"] < reglas["cortes_estado"]["sano"]
    assert reglas["semaforo"]["roja_si_minimo_menor_que"] < reglas["semaforo"]["amarilla_si_minimo_menor_que"]
    assert reglas["ventana_estado_semanas"] >= reglas["minimo_estado_semanas"]

    malas = copy.deepcopy(reglas)
    malas["cortes_estado"]["atencion"] = 0.90
    with pytest.raises(RuntimeError, match="cortes de estado"):
        diagnostico.validar_reglas(malas)

    malas2 = copy.deepcopy(reglas)
    malas2["semaforo"]["roja_si_minimo_menor_que"] = 0.60
    with pytest.raises(RuntimeError, match="umbral rojo"):
        diagnostico.validar_reglas(malas2)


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
    validos = diag["pct_global"].notna()
    assert validos.any()
    for fecha in diag.index[validos]:
        fila = diag.loc[fecha]
        pcts = [fila[f"{e}_pct"] for e in links]
        assert fila["pct_global"] == pytest.approx(min(pcts))
        estados = [fila[f"{e}_estado"] for e in links]
        esperado = max(estados, key=diagnostico.orden_estado)
        assert fila["estado_global"] == esperado
        assert fila["eslabon_debil"] == links[int(np.argmin(pcts))]
        any_alerta = any(e in {"ATENCION", "ESTRES", "CRISIS"} for e in estados)
        if fila["estado_global"] in {"ESTRES", "CRISIS"}:
            assert fila["luz"] == "ROJA"
        elif any_alerta:
            assert fila["luz"] == "AMARILLA"
        if fila["luz"] == "VERDE":
            assert not any_alerta
            assert fila["estado_global"] == "SANO"
            assert fila["pct_global"] >= reglas["semaforo"]["amarilla_si_minimo_menor_que"]


def test_diagnostico_golden_2026_12_18(diag):
    fila = diag.loc["2026-12-18"]
    assert fila["luz"] == "ROJA"
    assert fila["estado_global"] == "ESTRES"
    assert fila["eslabon_debil"] == "FUENTE"
    assert fila["pct_global"] == pytest.approx(0.147826, abs=1e-4)
    assert fila["FUENTE_estado"] == "ESTRES"
    assert fila["FUENTE_peor"] == "FUENTE_transmision"
    assert fila["FONDEO_estado"] == "SANO"
    assert fila["FONDEO_peor"] == "FONDEO_srp_prom_4s"
    assert fila["CONDUCTOS_estado"] == "ESTRES"
    assert fila["CONDUCTOS_peor"] == "CONDUCTOS_fed_26s"
    assert fila["BANCOS_estado"] == "SANO"
    assert fila["MERCADOS_estado"] == "SANO"
    assert fila["CHINA_estado"] == "VIENTO_FAVOR"
    assert int(fila["semanas_global_en_estado"]) == 2
    assert int(fila["semanas_eslabon_debil"]) == 1
    assert diag.attrs.get("degeneradas") == []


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
        datos["WRESBAL"] = 1000.0 - 5.0 * pasos
        datos["DFF"] = 1.0 + 0.05 * pasos
        presion = np.linspace(0.0, 1.0, n)
        presion[-5:] = 50.0
        datos["SOFR_IORB_bp_sem_prom"] = presion
        srp = np.zeros(n)
        srp[-8:-4] = 5.0
        srp[-4:] = 10.0
        datos["SRP_prom_4s_millones"] = srp
    else:
        datos["RRP"] = 1000.0
        datos["TGA"] = 1000.0 - 10.0 * pasos
        datos["WRESBAL"] = 1000.0 + 5.0 * pasos
        datos["DFF"] = 5.0 - 0.05 * pasos
        datos["SOFR_IORB_bp_sem_prom"] = np.linspace(10.0, 1.0, n)
        datos["SRP_prom_4s_millones"] = 0.0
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
    assert v["fed_apretando"] is True
    assert v["fed_apretando_con_colchon_bajo"] is True
    assert v["presion_fondeo_alta"] is True
    assert v["srp_creciente"] is True
    assert v["activas"]


def test_resumen_ultimo(diag, reglas):
    resumen = diagnostico.resumen_ultimo(diag, reglas)
    assert resumen["fecha"] == "2026-12-18"
    assert resumen["luz"] == "ROJA"
    assert resumen["estado_global"] == "ESTRES"
    assert resumen["eslabon_debil"] == "FUENTE"
    assert set(resumen["eslabones"]) == set(registro.ESLABONES_PUNTUAN) | {"CHINA"}
    assert resumen["degeneradas"] == []
