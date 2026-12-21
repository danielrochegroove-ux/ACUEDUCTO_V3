import copy
import re

import pandas as pd
import pytest

from acueducto_v3 import auditoria, diagnostico
from acueducto_v3.ingest import cftc, nyfed
from acueducto_v3.metrics import registro
from acueducto_v3.report import generador


@pytest.fixture(scope="session")
def glosario():
    return generador.cargar_glosario()


@pytest.fixture(scope="session")
def syllabus(glosario):
    syllabus = generador.cargar_syllabus()
    generador.validar_syllabus_glosario(syllabus, glosario)
    return syllabus


@pytest.fixture(scope="session")
def cobertura(catalogo, fuentes, panel_construido, versiones):
    cot = cftc.cargar_cot(fuentes)
    sofr_nyfed = nyfed.cargar_sofr(fuentes)
    srp_diario = nyfed.cargar_srp_diario(fuentes)
    return auditoria.construir_cobertura(
        catalogo, panel_construido, versiones, sofr_nyfed, srp_diario, cot
    )


@pytest.fixture(scope="session")
def slots(panel_construido, diag, catalogo, reglas, syllabus):
    indicadores, _, _ = diagnostico.evaluar_indicadores(panel_construido, reglas)
    vuln = diagnostico.evaluar_vulnerabilidad(panel_construido, reglas)
    return generador.construir_slots(
        panel_construido, diag, indicadores, vuln, reglas, catalogo, syllabus
    )


@pytest.fixture(scope="session")
def informe_resultado(panel_construido, diag, cobertura, reglas, catalogo, syllabus, glosario):
    return generador.generar_informe(
        panel_construido,
        diag,
        cobertura,
        reglas=reglas,
        catalogo=catalogo,
        syllabus=syllabus,
        glosario=glosario,
    )


def _cadenas(objeto):
    if isinstance(objeto, str):
        yield objeto
    elif isinstance(objeto, dict):
        for valor in objeto.values():
            yield from _cadenas(valor)
    elif isinstance(objeto, list):
        for valor in objeto:
            yield from _cadenas(valor)


def test_ciclo_de_12_semanas(syllabus):
    assert generador.semana_ciclo("2021-01-08", syllabus) == 1
    assert generador.semana_ciclo("2021-01-15", syllabus) == 2
    assert generador.semana_ciclo("2021-03-26", syllabus) == 12
    assert generador.semana_ciclo("2021-04-02", syllabus) == 1
    assert generador.semana_ciclo("2026-12-18", syllabus) == 11
    with pytest.raises(RuntimeError, match="anterior al inicio"):
        generador.semana_ciclo("2020-12-31", syllabus)
    for semana in range(1, 13):
        repaso = generador.lecciones_repaso(syllabus, semana)
        assert 2 <= len(repaso) <= 3
        ids = [lec["id"] for lec in repaso]
        assert semana not in ids
        assert all(1 <= lid <= 12 for lid in ids)


def test_configs_completos_y_validaciones(syllabus, glosario):
    assert syllabus["version"] == 1
    assert len(syllabus["lecciones"]) == 12
    assert sorted(l["id"] for l in syllabus["lecciones"]) == list(range(1, 13))
    for leccion in syllabus["lecciones"]:
        for campo in generador.CAMPOS_LECCION:
            assert campo in leccion
        assert 2 <= len(leccion["ejercicio"]) <= 3
        assert {e["tipo"] for e in leccion["ejercicio"]} == {"nuevo", "repaso"}
        for termino in leccion["terminos"]:
            assert termino in glosario["terminos"]
    assert len(syllabus["decision"]) == 3
    for eslabon in generador.ESLABONES:
        assert syllabus["eslabones"][eslabon]["explicacion"].strip()
    for unidad in {m.unidad for m in registro.METRICAS}:
        assert unidad in generador.UNIDADES
    for metrica in registro.METRICAS:
        assert metrica.series, metrica.codigo
        assert metrica.unidad in generador.UNIDADES, metrica.codigo

    malo = copy.deepcopy(syllabus)
    malo["lecciones"][0]["terminos"].append("termino inventado")
    with pytest.raises(RuntimeError, match="fuera del glosario"):
        generador.validar_syllabus_glosario(malo, glosario)


def test_todos_los_textos_y_slots_se_resuelven(syllabus, glosario, slots):
    for texto in _cadenas(syllabus):
        resaltador = generador.Resaltador(list(glosario["terminos"].keys()))
        armado = generador._fmt(texto, slots, resaltador)
        assert "{" not in armado and "}" not in armado
    malo = copy.deepcopy(syllabus["lecciones"][0])
    malo["que_es"] = "Esto usa {slot_que_no_existe}"
    with pytest.raises(RuntimeError, match="slot desconocido"):
        generador._fmt(malo["que_es"], slots, generador.Resaltador([]))


def test_resaltador_primera_aparicion():
    r = generador.Resaltador(["Liquidez neta", "Liquidez", "TGA"])
    assert r.aplicar("La liquidez neta y la liquidez; la TGA y la TGA") == (
        "La **liquidez neta** y la **liquidez**; la **TGA** y la TGA"
    )


def test_informe_ocho_secciones_en_orden_y_determinista(informe_resultado, glosario, cobertura):
    md = informe_resultado["markdown"]
    html = informe_resultado["html"]
    titulos = [
        "1. Resumen en 60 segundos",
        "2. Repaso relámpago",
        "3. Concepto nuevo de la semana",
        "4. Foto del sistema",
        "5. Diagnóstico del día",
        "6. Historia, no bola de cristal",
        "7. Para tu decisión (sin consejos)",
        "8. Mini-ejercicio y cierre",
    ]
    posiciones_md = [md.index(f"## {t}") for t in titulos]
    assert posiciones_md == sorted(posiciones_md)
    posiciones_html = [html.index(t) for t in titulos]
    assert posiciones_html == sorted(posiciones_html)
    assert informe_resultado["semana"] == 11
    assert "2026-12-18 16:30 ET" in md
    assert "sin marca de ejecución" in md
    assert "UTC" not in md and "UTC" not in html
    assert md.count("<details>") == md.count("</details>")
    assert md.count("<details>") >= 8
    for etiqueta in ("details", "section", "table", "summary"):
        assert html.count(f"<{etiqueta}") == html.count(f"</{etiqueta}>"), etiqueta
    assert "<details open" not in html
    assert not re.search(r"\bnan\b", md)
    assert "nan%" not in md and "nan%" not in html

    for termino in glosario["terminos"]:
        assert f"**{termino}**:" in md
    for serie in cobertura["serie"]:
        assert f"| {serie} |" in md


def test_informe_valores_golden_y_foto(informe_resultado):
    md = informe_resultado["markdown"]
    for clave in (
        "Luz **ROJA**",
        "Estado global **ESTRES**",
        "14.8%",
        "Eslabón más débil: **FUENTE**",
        "Llegada a reservas bancarias (FUENTE_transmision)",
        "468 M USD",
        "<0.1%",
        "5,451 M USD",
        "VIENTO_FAVOR",
        "77.2%",
    ):
        assert clave in md, clave
    inicio_foto = md.index("## 4. Foto del sistema")
    fin_foto = md.index("## 5. Diagnóstico del día")
    foto = md[inicio_foto:fin_foto]
    orden = ["FUENTE", "FONDEO", "CONDUCTOS", "BANCOS", "MERCADOS", "CHINA"]
    posiciones = [foto.index(f"### {e} ·") for e in orden]
    assert posiciones == sorted(posiciones)
    for eslabon in orden:
        assert f"Detalle técnico de {eslabon}" in foto
    assert foto.count("| Indicador | Valor | Conocido | Percentil de salud | Estado | Qué mide |") == 6
    for metrica in registro.METRICAS:
        assert metrica.nombre in foto


def test_informe_diagnostico_vulnerabilidad_historia_decision(informe_resultado, syllabus):
    md = informe_resultado["markdown"]
    assert "### Vulnerabilidad (aparte del estado, sin puntaje único)" in md
    assert "Colchón ON RRP agotado (<5%) | sí" in md
    assert "Fed apretando con colchón bajo | sí" in md
    assert "Presión SOFR-IORB (percentil histórico) | 91%" in md
    assert "Para dejar de estar en ROJA" in md
    assert "25.0% (0.25)" in md and "55.0% (0.55)" in md
    assert "## 6. Historia, no bola de cristal" in md
    assert "no es una predicción ni una recomendación" in md
    assert "D-04" in md
    assert "| Todas las épocas | 12 | -48,292 M USD | 67% |" in md
    for epoca in syllabus["historia"]["epocas"]:
        assert f"| {epoca['nombre']} |" in md
    for pregunta in syllabus["decision"]:
        assert pregunta in md
    assert "no recomienda comprar ni vender" in md


def test_informe_ejercicio_respuestas_ocultas_e_html_seguro(informe_resultado):
    md = informe_resultado["markdown"]
    html = informe_resultado["html"]
    assert html.startswith("<!DOCTYPE html>")
    assert 'lang="es"' in html and 'charset="utf-8"' in html
    assert "[nuevo]" in md and "[repaso]" in md
    assert md.count("Respuesta:") == 2
    assert html.count("Respuesta:") == 2
    assert re.search(r"<details><summary>\[nuevo\]", html)
    assert re.search(r"<details><summary>\[repaso\]", html)
    assert html.count("<details") == html.count("</details>")
    assert "MOVE (ICE BofA)" in html and "Haircuts / multiplicador del colateral" in html
    assert "Tabla de cobertura" in html
    assert "&lt;script&gt;" not in md


def test_informe_sin_recomendaciones_ni_lenguaje_de_compra_venta(informe_resultado):
    texto = (informe_resultado["markdown"] + "\n" + informe_resultado["html"]).lower()
    prohibidos = [
        "deberías comprar", "deberías vender", "te recomiendo", "recomiendo comprar",
        "recomiendo vender", "es momento de comprar", "es momento de vender",
        "compra ahora", "vende ahora", "señal de compra", "señal de venta",
        "precio objetivo", "take profit", "stop loss", "apuesta a que",
    ]
    for patron in prohibidos:
        assert patron not in texto, patron
    assert "no recomienda comprar ni vender" in texto


def test_escribir_informe_es_lf_y_atomico(tmp_path, monkeypatch):
    md = tmp_path / "informe.md"
    html = tmp_path / "informe.html"
    monkeypatch.setattr(generador, "OUTPUTS_DIR", tmp_path)
    monkeypatch.setattr(generador, "INFORME_MD", md)
    monkeypatch.setattr(generador, "INFORME_HTML", html)
    generador.escribir_informe({
        "markdown": "linea 1\r\nlinea 2\n",
        "html": "<p>uno</p>\r\n<p>dos</p>\n",
    })
    assert md.read_bytes() == b"linea 1\nlinea 2\n"
    assert html.read_bytes() == b"<p>uno</p>\n<p>dos</p>\n"
    assert not list(tmp_path.glob("*.tmp"))


def test_informe_falla_si_falta_cobertura_o_dato(panel_construido, diag, cobertura, reglas, catalogo, syllabus, glosario):
    sin_series = cobertura[cobertura["serie"] != "SOFR"]
    with pytest.raises(RuntimeError, match="ausente en cobertura"):
        generador.generar_informe(
            panel_construido, diag, sin_series,
            reglas=reglas, catalogo=catalogo, syllabus=syllabus, glosario=glosario,
        )

    panel_malo = panel_construido.copy()
    panel_malo.iloc[-1, panel_malo.columns.get_loc("WALCL")] = float("nan")
    with pytest.raises(RuntimeError, match="panel con datos ausentes"):
        generador.generar_informe(
            panel_malo, diag, cobertura,
            reglas=reglas, catalogo=catalogo, syllabus=syllabus, glosario=glosario,
        )

    diag_vacio = diag.iloc[0:0]
    with pytest.raises(RuntimeError, match="vacio"):
        generador.generar_informe(
            panel_construido, diag_vacio, cobertura,
            reglas=reglas, catalogo=catalogo, syllabus=syllabus, glosario=glosario,
        )
