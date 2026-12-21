"""Contrato mínimo del catálogo único de series."""
from __future__ import annotations

import pandas as pd
import yaml

from ..paths import ROOT

CATALOG_PATH = ROOT / "config" / "series.yml"

CAMPOS_SERIE = (
    "nombre",
    "fuente",
    "frecuencia",
    "unidades",
    "eslabon",
    "dia_observacion",
    "hora_conocido",
    "vintages",
)

FRECUENCIAS = {"diaria", "semanal", "mensual", "trimestral"}
DIAS_OBSERVACION = {
    "dia_habil",
    "diario",
    "miercoles",
    "martes",
    "viernes",
    "inicio_trimestre",
    "primer_dia_mes",
}
ESLABONES = {"FUENTE", "FONDEO", "CONDUCTOS", "BANCOS", "MERCADOS", "SATELITE"}


def validar_catalogo(catalogo: dict) -> None:
    if not isinstance(catalogo, dict):
        raise RuntimeError("Catalogo: el archivo no es un mapa YAML")
    for clave in ("version", "zona_horaria", "inicio_calibracion", "base_api", "series"):
        if clave not in catalogo:
            raise RuntimeError(f"Catalogo: falta la clave '{clave}'")
    if catalogo["version"] != 1:
        raise RuntimeError(f"Catalogo: version no soportada: {catalogo['version']}")
    series = catalogo.get("series")
    if not isinstance(series, dict) or not series:
        raise RuntimeError("Catalogo: no hay series declaradas")
    for codigo, cfg in series.items():
        if not isinstance(cfg, dict):
            raise RuntimeError(f"Catalogo: la serie {codigo} no es un mapa")
        faltan = [c for c in CAMPOS_SERIE if c not in cfg]
        if faltan:
            raise RuntimeError(f"Catalogo: {codigo} sin campos: {', '.join(faltan)}")
        if cfg["frecuencia"] not in FRECUENCIAS:
            raise RuntimeError(f"Catalogo: {codigo} frecuencia invalida: {cfg['frecuencia']}")
        if cfg["dia_observacion"] not in DIAS_OBSERVACION:
            raise RuntimeError(f"Catalogo: {codigo} dia_observacion invalido: {cfg['dia_observacion']}")
        if cfg["eslabon"] not in ESLABONES:
            raise RuntimeError(f"Catalogo: {codigo} eslabon invalido: {cfg['eslabon']}")
        tiene_habiles = "lag_dias_habiles" in cfg and cfg["lag_dias_habiles"] is not None
        tiene_calendario = "lag_dias_calendario" in cfg and cfg["lag_dias_calendario"] is not None
        if tiene_habiles == tiene_calendario:
            raise RuntimeError(
                f"Catalogo: {codigo} debe declarar exactamente uno de lag_dias_habiles o lag_dias_calendario"
            )
        lag = cfg["lag_dias_habiles"] if tiene_habiles else cfg["lag_dias_calendario"]
        if not isinstance(lag, int) or lag < 0:
            raise RuntimeError(f"Catalogo: {codigo} lag invalido")
        if not isinstance(cfg["vintages"], bool):
            raise RuntimeError(f"Catalogo: {codigo} vintages debe ser booleano")
        try:
            hh, mm = str(cfg["hora_conocido"]).split(":")
            if not (0 <= int(hh) <= 23 and 0 <= int(mm) <= 59):
                raise ValueError
        except ValueError as exc:
            raise RuntimeError(f"Catalogo: {codigo} hora_conocido invalida") from exc
        for regla in cfg.get("normalizacion_unidades", []):
            if not isinstance(regla, dict) or "realtime_start_antes_de" not in regla or "factor" not in regla:
                raise RuntimeError(f"Catalogo: {codigo} normalizacion_unidades invalida")
            try:
                fecha_limite = pd.Timestamp(regla["realtime_start_antes_de"])
            except ValueError as exc:
                raise RuntimeError(f"Catalogo: {codigo} fecha de normalizacion invalida") from exc
            if pd.isna(fecha_limite) or float(regla["factor"]) <= 0:
                raise RuntimeError(f"Catalogo: {codigo} normalizacion_unidades invalida")


def cargar_catalogo(path=None) -> dict:
    ruta = path or CATALOG_PATH
    with ruta.open("r", encoding="utf-8") as fh:
        catalogo = yaml.safe_load(fh)
    validar_catalogo(catalogo)
    return catalogo
