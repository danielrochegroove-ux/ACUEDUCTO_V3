"""Contrato del catálogo de fuentes no-FRED (NY Fed, CFTC)."""
from __future__ import annotations

import yaml

from ..paths import ROOT

FUENTES_PATH = ROOT / "config" / "fuentes.yml"

CAMPOS_BASE = ("nombre", "proveedor", "url", "frecuencia", "eslabon", "inicio_calibracion")
CAMPOS_POR_FUENTE = {
    "NYFED_SOFR": ("unidades_tasa", "unidades_volumen", "dia_observacion", "lag_dias_habiles", "hora_conocido"),
    "NYFED_SRP": ("unidades", "operation_type_incluido"),
    "CFTC_COT_SP500": ("dia_observacion", "hora_conocido", "mercado", "filtro_mercado", "campos"),
}


def validar_fuentes(fuentes: dict) -> None:
    if not isinstance(fuentes, dict):
        raise RuntimeError("Fuentes: el archivo no es un mapa YAML")
    for clave in ("version", "zona_horaria", "inicio_calibracion", "fuentes"):
        if clave not in fuentes:
            raise RuntimeError(f"Fuentes: falta la clave '{clave}'")
    if fuentes["version"] != 1:
        raise RuntimeError(f"Fuentes: version no soportada: {fuentes['version']}")
    mapa = fuentes.get("fuentes")
    if not isinstance(mapa, dict) or not mapa:
        raise RuntimeError("Fuentes: no hay fuentes declaradas")
    for nombre, cfg in mapa.items():
        if nombre not in CAMPOS_POR_FUENTE:
            raise RuntimeError(f"Fuentes: fuente desconocida: {nombre}")
        if not isinstance(cfg, dict):
            raise RuntimeError(f"Fuentes: {nombre} no es un mapa")
        requeridos = CAMPOS_BASE + CAMPOS_POR_FUENTE[nombre]
        faltan = [campo for campo in requeridos if campo not in cfg]
        if faltan:
            raise RuntimeError(f"Fuentes: {nombre} sin campos: {', '.join(faltan)}")


def cargar_fuentes(path=None) -> dict:
    ruta = path or FUENTES_PATH
    with ruta.open("r", encoding="utf-8") as fh:
        fuentes = yaml.safe_load(fh)
    validar_fuentes(fuentes)
    return fuentes
