import pandas as pd
import pytest

from acueducto_v3 import auditoria


@pytest.fixture(scope="session")
def auditoria_resultado(panel_construido, diag, reglas, versiones, catalogo, fuentes):
    return auditoria.ejecutar_auditoria(
        panel_v3=panel_construido,
        diag_v3=diag,
        reglas=reglas,
        catalogo=catalogo,
        fuentes=fuentes,
        versiones=versiones,
    )


def test_auditoria_todos_los_controles_pasan(auditoria_resultado):
    checks = auditoria_resultado["checks"]
    fallas = [c for c in checks if c["estado"] != "PASS"]
    assert fallas == []
    assert auditoria_resultado["ok"] is True
    assert len(checks) >= 25
    nombres = " | ".join(c["control"] for c in checks)
    for clave in (
        "Crudo FRED SOFR",
        "Crudo NY Fed SOFR",
        "Crudo NY Fed SRP",
        "Crudo CFTC COT",
        "Contrato de vintages FRED",
        "Doble verificación SOFR",
        "Canario de futuro",
        "Contrato de panel semanal",
        "Contrato de diagnostico",
        "Cobertura completa",
        "Informe-clase reconstruido",
    ):
        assert clave in nombres, clave


def test_cobertura_completa_y_dorados(auditoria_resultado):
    cobertura = auditoria_resultado["cobertura"]
    assert len(cobertura) == 25
    assert not cobertura["serie"].duplicated().any()
    for columna in (
        "grupo", "serie", "nombre", "fuente", "eslabon", "frecuencia", "unidades_panel",
        "columna_panel", "ultima_observacion", "conocido_en", "antiguedad_dias_observacion",
        "antiguedad_dias_conocido", "ultimo_valor_panel", "hash_crudo", "retrieved_at", "notas",
    ):
        assert columna in cobertura.columns
    assert set(cobertura["grupo"]) == {"FRED", "NYFED", "CFTC"}
    assert cobertura["hash_crudo"].str.len().eq(64).all()
    assert cobertura["retrieved_at"].notna().all()
    assert (pd.to_numeric(cobertura["antiguedad_dias_observacion"]) >= 0).all()

    filas = cobertura.set_index("serie")
    assert filas.loc["WALCL", "ultima_observacion"] == "2026-12-16"
    assert filas.loc["WALCL", "conocido_en"] == "2026-12-17 16:30:00-05:00"
    assert filas.loc["WALCL", "ultimo_valor_panel"] == pytest.approx(6_749_679.0)
    for codigo, valor in (("WRBWFRBL", 2_919_473.0), ("WDTGAL", 924_399.0)):
        assert filas.loc[codigo, "ultima_observacion"] == "2026-12-16"
        assert filas.loc[codigo, "conocido_en"] == "2026-12-17 16:30:00-05:00"
        assert filas.loc[codigo, "ultimo_valor_panel"] == pytest.approx(valor)
        assert "nivel del miércoles" in filas.loc[codigo, "notas"]
    assert filas.loc["RRPONTSYD", "ultima_observacion"] == "2026-12-16"
    assert filas.loc["RRPONTSYD", "conocido_en"] == "2026-12-16 16:30:00-05:00"
    assert filas.loc["RRPONTSYD", "ultimo_valor_panel"] == pytest.approx(9_871.0)
    assert filas.loc["TOTLL", "ultima_observacion"] == "2026-12-09"
    assert filas.loc["TOTLL", "conocido_en"] == "2026-12-18 16:15:00-05:00"
    assert "millones de USD" in filas.loc["TOTLL", "unidades_panel"]
    assert filas.loc["TLAACBW027SBOG", "ultima_observacion"] == "2026-12-09"
    assert filas.loc["TLAACBW027SBOG", "conocido_en"] == "2026-12-18 16:15:00-05:00"
    assert filas.loc["TLAACBW027SBOG", "ultimo_valor_panel"] == pytest.approx(26_406_208.8)
    assert filas.loc["SOFR", "ultima_observacion"] == "2026-12-17"
    assert filas.loc["SOFR", "conocido_en"] == "2026-12-18 08:00:00-05:00"
    assert filas.loc["RRPONTSYD", "unidades_panel"].startswith("millones de USD (crudo")
    assert "mismo miércoles" in filas.loc["RRPONTSYD", "notas"]
    assert filas.loc["VIXCLS", "ultima_observacion"] == "2026-12-18"
    assert filas.loc["VIXCLS", "conocido_en"] == "2026-12-18 16:30:00-05:00"
    assert filas.loc["VIXCLS", "ultimo_valor_panel"] == pytest.approx(17.39)
    assert filas.loc["SOFR_NYFED", "ultimo_valor_panel"] == pytest.approx(3257.0)
    assert filas.loc["SRP_SRF", "ultima_observacion"] == "2026-12-18"
    assert filas.loc["SRP_SRF", "ultimo_valor_panel"] == pytest.approx(1002.0)
    for columna in ("CO_OpenInterest", "CO_AssetMgr_Net", "CO_LevFunds_Net"):
        assert filas.loc[columna, "ultima_observacion"] == "2026-12-16"
        assert filas.loc[columna, "conocido_en"] == "2026-12-18 15:30:00-05:00"
    assert filas.loc["QCNCAM770A", "conocido_en"] == "2026-12-07 16:30:00-05:00"
    assert filas.loc["DRTSCILM", "ultima_observacion"] == "2026-10-01"
    assert filas.loc["DRTSCILM", "conocido_en"] == "2026-11-02 14:00:00-05:00"
    assert filas.loc["DRTSCILM", "ultimo_valor_panel"] == pytest.approx(1.7)


def test_procesados_y_hashes(auditoria_resultado):
    procesados = auditoria_resultado["procesados"]
    assert procesados["panel"] in {"coinciden", "sin_salida_previa"}
    assert procesados["diagnostico"] in {"coinciden", "sin_salida_previa"}
    if (auditoria.PROCESSED_DIR / "weekly_panel.parquet").exists():
        assert procesados["panel"] == "coinciden"
    if (auditoria.PROCESSED_DIR / "diagnostico.parquet").exists():
        assert procesados["diagnostico"] == "coinciden"
    assert len(auditoria_resultado["panel_hash"]) == 64
    assert len(auditoria_resultado["diag_hash"]) == 64
    assert auditoria_resultado["resumen"]["fecha"] == "2026-12-18"
    assert auditoria_resultado["resumen"]["luz"] == "ROJA"
    assert auditoria_resultado["resumen"]["estado_global"] == "CRISIS"
    assert auditoria_resultado["resumen"]["eslabon_debil"] == "FUENTE"


def test_documento_auditoria_y_limites(auditoria_resultado):
    texto = auditoria.generar_markdown(auditoria_resultado, generado_en="2026-12-21 00:00 UTC")
    for clave in (
        "# Auditoría reproducible — ACUEDUCTO v3",
        "Comando reproducible",
        "## Resultado global",
        "## Controles",
        "## Cobertura (último corte)",
        "## Límites declarados",
        "MOVE (ICE BofA)",
        "Haircuts / multiplicador del colateral",
        "TGA diario (DTS del Tesoro)",
        "Precios de cierre para destinos",
        "COT CFTC",
        "SRP/SRF NY Fed",
        "luz=ROJA",
        "| WALCL | FUENTE |",
    ):
        assert clave in texto, clave
    assert "nan%" not in texto
    assert "**PASS**" in texto


def test_informe_reconstruido_y_deteccion_de_cambio(tmp_path, monkeypatch, auditoria_resultado, panel_construido, diag, reglas, catalogo):
    estado = auditoria_resultado["informe"]
    assert estado["md"] == "coinciden"
    assert estado["html"] == "coinciden"
    assert len(estado["hash_md"]) == 64

    from acueducto_v3.report import generador as informe

    monkeypatch.setattr(informe, "INFORME_MD", tmp_path / "informe.md")
    monkeypatch.setattr(informe, "INFORME_HTML", tmp_path / "informe.html")
    md_path, html_path = informe.escribir_informe(
        informe.generar_informe(
            panel_construido, diag, auditoria_resultado["cobertura"],
            reglas=reglas, catalogo=catalogo,
        )
    )
    ok = auditoria._comparar_informe(panel_construido, diag, auditoria_resultado["cobertura"], reglas, catalogo)
    assert ok["ok"] is True and ok["md"] == "coinciden" and ok["html"] == "coinciden"
    md_path.write_text(md_path.read_text(encoding="utf-8") + "alterado", encoding="utf-8")
    malo = auditoria._comparar_informe(panel_construido, diag, auditoria_resultado["cobertura"], reglas, catalogo)
    assert malo["ok"] is False and malo["md"] == "difieren" and malo["html"] == "coinciden"


def test_hash_cambia_si_cambia_dato(panel_construido):
    h1 = auditoria.hash_dataframe(panel_construido)
    copia = panel_construido.copy()
    copia.iloc[-1, copia.columns.get_loc("WALCL")] += 1.0
    h2 = auditoria.hash_dataframe(copia)
    assert h1 != h2


def test_procesado_distinto_se_detecta(tmp_path, monkeypatch, panel_construido):
    monkeypatch.setattr(auditoria, "PROCESSED_DIR", tmp_path)
    panel_construido.to_parquet(tmp_path / "weekly_panel.parquet")
    estado, _ = auditoria._comparar_procesado("weekly_panel.parquet", panel_construido)
    assert estado == "coinciden"
    alterado = panel_construido.copy()
    alterado.iloc[-1, alterado.columns.get_loc("WALCL")] += 1.0
    estado2, detalle = auditoria._comparar_procesado("weekly_panel.parquet", alterado)
    assert estado2 == "difieren"
    assert "difiere" in detalle
