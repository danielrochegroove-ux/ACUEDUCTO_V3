"""Crudos inmutables con metadata y hash.

Cada fuente guarda snapshots con marca UTC: data/raw/<fuente>/<codigo>/<marca>.json.
El archivo contiene metadata (fuente, url, parametros, hora de descarga, hash) y
los datos tal como llegaron. Nunca se sobrescribe un snapshot con contenido
distinto: si el contenido es identico al ultimo, se reutiliza; si cambio, se
crea un archivo nuevo.
"""
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .paths import ROOT

RAW_ROOT = ROOT / "data" / "raw"


def hash_payload(payload: Any) -> str:
    crudo = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    return hashlib.sha256(crudo).hexdigest()


def _directorio(fuente: str, codigo: str) -> Path:
    return RAW_ROOT / fuente / codigo


def ruta_ultimo_snapshot(fuente: str, codigo: str) -> Path:
    existentes = sorted(_directorio(fuente, codigo).glob("*.json"))
    if not existentes:
        raise RuntimeError(f"{fuente} {codigo}: no hay crudo descargado")
    return existentes[-1]


def guardar_snapshot(
    fuente: str,
    codigo: str,
    datos: Any,
    metadata: dict,
    clave_datos: str = "payload",
) -> Path:
    directorio = _directorio(fuente, codigo)
    directorio.mkdir(parents=True, exist_ok=True)
    huella = hash_payload(datos)
    existentes = sorted(directorio.glob("*.json"))
    if existentes:
        ultimo = json.loads(existentes[-1].read_text(encoding="utf-8"))
        if ultimo.get("metadata", {}).get("hash") == huella:
            return existentes[-1]

    ahora = datetime.now(timezone.utc)
    marca = ahora.isoformat(timespec="seconds").replace("+00:00", "Z")
    nombre = ahora.strftime("%Y%m%dT%H%M%S%fZ") + ".json"
    destino = directorio / nombre
    documento = {
        "metadata": {
            **metadata,
            "hash_algoritmo": "sha256",
            "hash": huella,
            "retrieved_at": marca,
            "n_datos": len(datos) if hasattr(datos, "__len__") else None,
        },
        clave_datos: datos,
    }
    temporal = destino.with_suffix(".tmp")
    temporal.write_text(
        json.dumps(documento, ensure_ascii=False, separators=(",", ":")),
        encoding="utf-8",
    )
    temporal.replace(destino)
    return destino


def cargar_snapshot(fuente: str, codigo: str, clave_datos: str = "payload") -> dict:
    ruta = ruta_ultimo_snapshot(fuente, codigo)
    documento = json.loads(ruta.read_text(encoding="utf-8"))
    metadata = documento.get("metadata", {})
    if clave_datos not in documento:
        raise RuntimeError(f"{fuente} {codigo}: falta '{clave_datos}' en {ruta}")
    datos = documento[clave_datos]
    if datos is None or (hasattr(datos, "__len__") and len(datos) == 0):
        raise RuntimeError(f"{fuente} {codigo}: crudo vacio en {ruta}")
    if metadata.get("hash") != hash_payload(datos):
        raise RuntimeError(f"{fuente} {codigo}: el crudo no coincide con su hash ({ruta})")
    return documento
