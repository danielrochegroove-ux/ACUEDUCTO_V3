"""Activador semanal fail-closed de ACUEDUCTO v3.

Orden único: ingesta oficial (FRED vintages, NY Fed SOFR/SRP, CFTC COT) ->
panel semanal PIT -> diagnóstico -> informe-clase -> auditoría reproducible.
Si un paso falla, se detiene y devuelve error: nunca se abre un informe viejo
como si fuera nuevo. La descarga se puede omitir con --sin-descarga para
reconstruir desde los crudos guardados (sin red).

Uso: PYTHONPATH=src python3 -m acueducto_v3.activar [--sin-descarga]
"""
from __future__ import annotations

import sys
from typing import Any

from . import auditoria, diagnostico, panel
from .contracts.catalogo import cargar_catalogo
from .contracts.fuentes import cargar_fuentes
from .ingest import cftc, fred, nyfed
from .report import generador as informe


def _ingestar_fred(catalogo: dict, key: str) -> None:
    for codigo in catalogo["series"]:
        fred.ingestar_serie(codigo, catalogo, key)


def activar(descargar: bool = True) -> dict[str, Any]:
    catalogo = cargar_catalogo()
    fuentes = cargar_fuentes()
    reglas = diagnostico.cargar_reglas()

    if descargar:
        print("[1/7] Descargando FRED (vintages)...")
        key = fred.api_key()
        _ingestar_fred(catalogo, key)
        print("[2/7] Descargando NY Fed (SOFR y SRP)...")
        nyfed.descargar_sofr(fuentes)
        nyfed.descargar_srp(fuentes)
        print("[3/7] Descargando CFTC (COT)...")
        cftc.descargar_cot(fuentes)
    else:
        print("[1-3/7] Descarga omitida: se reconstruye desde los crudos guardados.")

    print("[4/7] Construyendo panel semanal PIT...")
    panel_v3 = panel.construir_panel(catalogo, fuentes)
    panel_path, _ = panel.escribir_panel(panel_v3)
    print(f"  OK PANEL: {len(panel_v3)} viernes, {len(panel_v3.columns)} columnas -> {panel_path}")

    print("[5/7] Calculando diagnostico y vulnerabilidad...")
    diag_v3 = diagnostico.calcular_diagnostico(panel_v3, reglas)
    diag_path = diagnostico.escribir_diagnostico(diag_v3)
    resumen_diag = diagnostico.resumen_ultimo(diag_v3, reglas)
    print(
        f"  OK DIAGNOSTICO: corte {resumen_diag['fecha']} | luz {resumen_diag['luz']} | "
        f"global {resumen_diag['estado_global']} | debil {resumen_diag['eslabon_debil']} -> {diag_path}"
    )

    print("[6/7] Generando informe-clase semanal...")
    versiones = {codigo: fred.cargar_versiones(codigo, catalogo) for codigo in catalogo["series"]}
    cot = cftc.cargar_cot(fuentes)
    sofr_nyfed = nyfed.cargar_sofr(fuentes)
    srp_diario = nyfed.cargar_srp_diario(fuentes)
    cobertura = auditoria.construir_cobertura(
        catalogo, panel_v3, versiones, sofr_nyfed, srp_diario, cot
    )
    resultado_informe = informe.generar_informe(
        panel_v3, diag_v3, cobertura, reglas=reglas, catalogo=catalogo
    )
    md_path, html_path = informe.escribir_informe(resultado_informe)
    print(
        f"  OK INFORME: corte {resultado_informe['fecha_corte']}, semana "
        f"{resultado_informe['semana']} -> {md_path} y {html_path}"
    )

    print("[7/7] Ejecutando auditoria reproducible...")
    resultado_auditoria = auditoria.ejecutar_auditoria(
        panel_v3=panel_v3,
        diag_v3=diag_v3,
        reglas=reglas,
        catalogo=catalogo,
        fuentes=fuentes,
        versiones=versiones,
        comparar_procesados=True,
    )
    auditoria.escribir_salidas(resultado_auditoria)
    fallas = [c for c in resultado_auditoria["checks"] if c["estado"] != "PASS"]
    if fallas or not resultado_auditoria["ok"]:
        detalle = "; ".join(f"{c['control']}: {c['detalle']}" for c in fallas[:3])
        raise RuntimeError(f"Auditoria con fallas: {detalle or 'resultado global no PASS'}")
    n_ok = len(resultado_auditoria["checks"]) - len(fallas)
    print(f"  OK AUDITORIA: {n_ok} controles PASS")

    resumen = resultado_auditoria["resumen"]
    print(
        f"ACTIVACION OK: corte {resumen['fecha']} | luz {resumen['luz']} | "
        f"global {resumen['estado_global']} | debil {resumen['eslabon_debil']}"
    )
    return {
        "panel": panel_v3,
        "diag": diag_v3,
        "informe": resultado_informe,
        "auditoria": resultado_auditoria,
        "resumen": resumen,
    }


def main(argv: list[str] | None = None) -> int:
    argumentos = list(sys.argv[1:] if argv is None else argv)
    desconocidos = [a for a in argumentos if a != "--sin-descarga"]
    if desconocidos:
        print(f"  FALLO ACTIVACION: opcion desconocida: {' '.join(desconocidos)}")
        return 1
    descargar = "--sin-descarga" not in argumentos
    try:
        activar(descargar=descargar)
    except Exception as exc:
        print(f"  FALLO ACTIVACION: {exc}")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
