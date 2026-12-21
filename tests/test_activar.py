from pathlib import Path

import pandas as pd
import pytest

from acueducto_v3 import activar


class FallaSimulada(RuntimeError):
    pass


def _preparar(monkeypatch, fallo_en=None):
    llamadas = []

    def paso(nombre, valor=None):
        def _f(*args, **kwargs):
            llamadas.append(nombre)
            if fallo_en == nombre:
                raise FallaSimulada(f"fallo simulado en {nombre}")
            return valor
        return _f

    monkeypatch.setattr(activar, "cargar_catalogo", lambda: {"series": {"SOFR": {}, "WALCL": {}}, "inicio_calibracion": "2021-01-01"})
    monkeypatch.setattr(activar, "cargar_fuentes", lambda: {"fuentes": {}})
    monkeypatch.setattr(activar.diagnostico, "cargar_reglas", lambda: {"version": 1})
    monkeypatch.setattr(activar.fred, "api_key", lambda: "clave-prueba")
    monkeypatch.setattr(activar.fred, "ingestar_serie", paso("ingesta_fred"))
    monkeypatch.setattr(activar.nyfed, "descargar_sofr", paso("ingesta_sofr"))
    monkeypatch.setattr(activar.nyfed, "descargar_srp", paso("ingesta_srp"))
    monkeypatch.setattr(activar.cftc, "descargar_cot", paso("ingesta_cot"))

    panel_falso = pd.DataFrame({"WALCL": [1.0]}, index=pd.to_datetime(["2026-12-18"]))
    diag_falso = pd.DataFrame({"luz": ["ROJA"]}, index=pd.to_datetime(["2026-12-18"]))
    monkeypatch.setattr(activar.panel, "construir_panel", paso("panel_construir", panel_falso))
    monkeypatch.setattr(activar.panel, "escribir_panel", paso("panel_escribir", (Path("weekly_panel.parquet"), Path("weekly_panel.csv"))))
    monkeypatch.setattr(activar.diagnostico, "calcular_diagnostico", paso("diag_calcular", diag_falso))
    monkeypatch.setattr(activar.diagnostico, "escribir_diagnostico", paso("diag_escribir", Path("diagnostico.parquet")))
    monkeypatch.setattr(
        activar.diagnostico, "resumen_ultimo",
        paso("diag_resumen", {"fecha": "2026-12-18", "luz": "ROJA", "estado_global": "ESTRES", "eslabon_debil": "FUENTE"}),
    )
    monkeypatch.setattr(activar.fred, "cargar_versiones", lambda codigo, catalogo: pd.DataFrame())
    monkeypatch.setattr(activar.cftc, "cargar_cot", lambda fuentes: object())
    monkeypatch.setattr(activar.nyfed, "cargar_sofr", lambda fuentes: object())
    monkeypatch.setattr(activar.nyfed, "cargar_srp_diario", lambda fuentes: object())
    monkeypatch.setattr(activar.auditoria, "construir_cobertura", paso("cobertura", pd.DataFrame()))
    monkeypatch.setattr(
        activar.informe, "generar_informe",
        paso("informe_generar", {"fecha_corte": "2026-12-18", "semana": 11, "markdown": "md", "html": "html"}),
    )
    monkeypatch.setattr(activar.informe, "escribir_informe", paso("informe_escribir", (Path("informe.md"), Path("informe.html"))))
    resultado_auditoria = {
        "ok": fallo_en != "auditoria",
        "checks": [
            {"control": "x", "estado": "PASS" if fallo_en != "auditoria" else "FALLA", "detalle": "detalle"}
        ],
        "resumen": {"fecha": "2026-12-18", "luz": "ROJA", "estado_global": "ESTRES", "eslabon_debil": "FUENTE"},
    }
    monkeypatch.setattr(activar.auditoria, "ejecutar_auditoria", paso("auditoria_ejecutar", resultado_auditoria))
    monkeypatch.setattr(activar.auditoria, "escribir_salidas", paso("auditoria_escribir", (Path("a.md"), Path("c.csv"))))
    return llamadas


def test_activar_orden_completo(monkeypatch, capsys):
    llamadas = _preparar(monkeypatch)
    resultado = activar.activar(descargar=True)
    assert resultado["resumen"]["luz"] == "ROJA"
    assert resultado["informe"]["semana"] == 11
    assert llamadas == [
        "ingesta_fred", "ingesta_fred",
        "ingesta_sofr", "ingesta_srp", "ingesta_cot",
        "panel_construir", "panel_escribir",
        "diag_calcular", "diag_escribir", "diag_resumen",
        "cobertura", "informe_generar", "informe_escribir",
        "auditoria_ejecutar", "auditoria_escribir",
    ]
    salida = capsys.readouterr().out
    assert "ACTIVACION OK" in salida
    assert "1 controles PASS" in salida


def test_activar_falla_en_ingesta_no_sigue(monkeypatch):
    llamadas = _preparar(monkeypatch, fallo_en="ingesta_fred")
    with pytest.raises(FallaSimulada):
        activar.activar(descargar=True)
    assert "panel_construir" not in llamadas
    assert "informe_escribir" not in llamadas
    assert "auditoria_ejecutar" not in llamadas


def test_activar_sin_descarga_omite_ingesta(monkeypatch):
    llamadas = _preparar(monkeypatch)
    activar.activar(descargar=False)
    assert not any(c.startswith("ingesta_") for c in llamadas)
    assert llamadas[:2] == ["panel_construir", "panel_escribir"]
    assert llamadas[-2:] == ["auditoria_ejecutar", "auditoria_escribir"]


def test_activar_falla_si_auditoria_no_pasa(monkeypatch):
    llamadas = _preparar(monkeypatch, fallo_en="auditoria")
    with pytest.raises(RuntimeError, match="Auditoria con fallas"):
        activar.activar(descargar=False)
    assert "informe_escribir" in llamadas
    assert "auditoria_escribir" in llamadas


def test_main_exito_error_y_opcion_desconocida(monkeypatch, capsys):
    _preparar(monkeypatch)
    assert activar.main(["--sin-descarga"]) == 0
    assert "ACTIVACION OK" in capsys.readouterr().out
    assert activar.main(["--raro"]) == 1
    assert "opcion desconocida" in capsys.readouterr().out

    _preparar(monkeypatch, fallo_en="ingesta_cot")
    assert activar.main([]) == 1
    assert "FALLO ACTIVACION" in capsys.readouterr().out


def test_bat_de_activacion_es_windows_y_fail_closed():
    ruta = Path(__file__).resolve().parents[1] / "scripts" / "ACTIVAR_ACUEDUCTO_V3.bat"
    crudo = ruta.read_bytes()
    assert b"\r\n" in crudo and b"\n" not in crudo.replace(b"\r\n", b"")
    texto = crudo.decode("utf-8")
    for clave in (
        'set "ROOT=D:\\ACUEDUCTO_V3"',
        "python -m acueducto_v3.activar",
        "outputs\\informe.html",
        "No se abre ningun informe viejo",
        "if not \"%S%\"==\"0\"",
    ):
        assert clave in texto, clave
