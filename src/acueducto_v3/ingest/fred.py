"""Ingesta FRED con vintages (ALFRED) — point-in-time estricto.

Que hace:
- Descarga, para cada serie, TODAS las versiones publicadas desde el inicio de
  calibracion (una consulta paginada por serie).
- Guarda un crudo inmutable por corrida, con metadata (fuente, URL, parametros,
  hora de descarga, unidades, frecuencia y hash SHA-256 de las observaciones).
- Parsea a una tabla de versiones (observation_date, realtime_start,
  realtime_end, value) y calcula la fecha+hora en que cada version se conoce
  (zona America/New_York), usando la regla conservadora del catalogo.
- Selecciona el valor point-in-time a un corte dado. Nunca usa una observacion
  que no se conocia a esa fecha y hora; tampoco rellena huecos.

Lo que NO hace: interpolar, promediar hacia adelante, editar el crudo a mano.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd
import requests

from .. import raw as crudo
from ..contracts.catalogo import cargar_catalogo
from ..paths import ROOT
from ..tiempo import a_nanos

RAW_DIR = ROOT / "data" / "raw" / "fred"
ENV_PATH = ROOT / ".env"
HTTP_TIMEOUT = 90
PAGE_LIMIT = 10000
HTTP_HEADERS = {"User-Agent": "Mozilla/5.0"}
CAMPOS_FRED = ("date", "realtime_start", "realtime_end", "value")


def _leer_env() -> dict[str, str]:
    if not ENV_PATH.exists():
        return {}
    valores: dict[str, str] = {}
    for linea in ENV_PATH.read_text(encoding="utf-8").splitlines():
        linea = linea.strip()
        if not linea or linea.startswith("#") or "=" not in linea:
            continue
        clave, _, valor = linea.partition("=")
        valores[clave.strip()] = valor.strip().strip('"').strip("'")
    return valores


def api_key() -> str:
    clave = os.environ.get("FRED_API_KEY", "").strip() or _leer_env().get("FRED_API_KEY", "").strip()
    if not clave:
        raise RuntimeError(
            "Falta FRED_API_KEY. Ponla en ACUEDUCTO_V3/.env como FRED_API_KEY=tu_llave "
            "(o en la variable de entorno)."
        )
    return clave


def _zona(catalogo: dict) -> ZoneInfo:
    return ZoneInfo(catalogo["zona_horaria"])


def parsear_observaciones(rows: list[dict[str, Any]]) -> pd.DataFrame:
    if not isinstance(rows, list) or not rows:
        raise RuntimeError("FRED: respuesta vacia, no se guarda nada")
    raw = pd.DataFrame(rows)
    faltan = [campo for campo in CAMPOS_FRED if campo not in raw.columns]
    if faltan:
        raise RuntimeError(f"FRED: faltan campos en la respuesta: {', '.join(faltan)}")

    obs = pd.to_datetime(raw["date"], errors="coerce").dt.normalize()
    inicio = pd.to_datetime(raw["realtime_start"], errors="coerce").dt.normalize()
    fin = pd.to_datetime(raw["realtime_end"], errors="coerce").dt.normalize()
    if obs.isna().any() or inicio.isna().any() or fin.isna().any():
        raise RuntimeError("FRED: respuesta con fechas invalidas")

    texto = raw["value"].astype(str).str.strip()
    valores = pd.to_numeric(texto.replace({".": None, "": None}), errors="coerce")
    malos = texto.notna() & ~texto.isin([".", "", "None", "nan"]) & valores.isna()
    if malos.any():
        raise RuntimeError("FRED: respuesta con valores no numericos")

    frame = pd.DataFrame(
        {
            "observation_date": obs,
            "realtime_start": inicio,
            "realtime_end": fin,
            "value": valores,
        }
    ).dropna(subset=["value"])
    if frame.empty:
        raise RuntimeError("FRED: serie sin observaciones numericas")
    if (frame["realtime_start"] > frame["realtime_end"]).any():
        raise RuntimeError("FRED: version con realtime_start > realtime_end")
    if (frame["observation_date"] > frame["realtime_end"]).any():
        raise RuntimeError("FRED: observacion conocida antes de existir")

    duplicados = frame.duplicated(subset=["observation_date", "realtime_start"], keep=False)
    if duplicados.any():
        raise RuntimeError("FRED: versiones duplicadas para la misma observacion")
    frame = frame.sort_values(["observation_date", "realtime_start"]).reset_index(drop=True)
    return frame


def agregar_known_at(versiones: pd.DataFrame, cfg: dict, zona: ZoneInfo) -> pd.DataFrame:
    out = versiones.copy()
    obs = out["observation_date"].dt.normalize()
    if cfg.get("lag_dias_habiles") is not None:
        regla = obs.copy()
        for _ in range(int(cfg["lag_dias_habiles"])):
            regla = regla + pd.Timedelta(days=1)
            dias = pd.Series(0, index=regla.index)
            dias = dias.mask(regla.dt.dayofweek == 5, 2)
            dias = dias.mask(regla.dt.dayofweek == 6, 1)
            regla = regla + pd.to_timedelta(dias, unit="D")
    elif cfg.get("lag_dias_calendario") is not None:
        regla = obs + pd.Timedelta(days=int(cfg["lag_dias_calendario"]))
    else:
        raise RuntimeError("Catalogo: serie sin regla de lag")
    realtime = out["realtime_start"].dt.normalize()
    efectiva = regla.where(regla >= realtime, realtime)
    hh, mm = (int(parte) for parte in str(cfg["hora_conocido"]).split(":"))
    out["known_at"] = efectiva.dt.tz_localize(zona) + pd.Timedelta(hours=hh, minutes=mm)
    return out


def as_of(versiones: pd.DataFrame, cutoff, zona: ZoneInfo) -> dict[str, Any]:
    """Ultimo valor conocido en el corte (fecha+hora; si no trae zona, es ET)."""
    corte = pd.Timestamp(cutoff)
    corte = corte.tz_localize(zona) if corte.tzinfo is None else corte.tz_convert(zona)
    elegibles = versiones[versiones["known_at"] <= corte]
    if elegibles.empty:
        return {"observation_date": pd.NaT, "known_at": pd.NaT, "value": float("nan")}
    fecha_max = elegibles["observation_date"].max()
    candidatas = elegibles[elegibles["observation_date"] == fecha_max]
    fila = candidatas.loc[candidatas["realtime_start"].idxmax()]
    return {
        "observation_date": fila["observation_date"],
        "known_at": fila["known_at"],
        "value": float(fila["value"]),
    }


def value_as_of(versiones: pd.DataFrame, cutoff, zona: ZoneInfo) -> float:
    return as_of(versiones, cutoff, zona)["value"]


def valores_as_of(versiones: pd.DataFrame, cortes, zona: ZoneInfo) -> list[float]:
    """Version vectorizada de value_as_of para muchos cortes ordenados.

    Misma regla: para cada corte, ultima fecha de observacion conocida y, para
    esa fecha, la version con realtime_start mas reciente conocida al corte.
    """
    cortes_ts = []
    for corte in cortes:
        ts = pd.Timestamp(corte)
        ts = ts.tz_localize(zona) if ts.tzinfo is None else ts.tz_convert(zona)
        cortes_ts.append(ts)
    if versiones.empty:
        return [float("nan")] * len(cortes_ts)
    df = versiones.sort_values(
        ["known_at", "observation_date", "realtime_start"], kind="mergesort"
    ).reset_index(drop=True)
    known_filas = a_nanos(df["known_at"])
    obs_filas = df["observation_date"].to_numpy()
    rs_filas = df["realtime_start"].to_numpy()
    valores_filas = df["value"].to_numpy(dtype=float)

    mejor_obs = None
    mejor_rs = None
    mejor_valor = float("nan")
    obs_prefijo = [None] * len(df)
    valor_prefijo = [float("nan")] * len(df)
    for i in range(len(df)):
        obs = obs_filas[i]
        rs = rs_filas[i]
        if mejor_obs is None or obs > mejor_obs or (obs == mejor_obs and rs >= mejor_rs):
            mejor_obs = obs
            mejor_rs = rs
            mejor_valor = float(valores_filas[i])
        obs_prefijo[i] = mejor_obs
        valor_prefijo[i] = mejor_valor

    corte_ns = [ts.value for ts in cortes_ts]
    indices = np.searchsorted(known_filas, corte_ns, side="right") - 1
    return [
        float("nan") if idx < 0 else float(valor_prefijo[idx])
        for idx in indices
    ]


def hash_observaciones(rows: list[dict[str, Any]]) -> str:
    return crudo.hash_payload(rows)


def descargar_vintages(codigo: str, cfg: dict, catalogo: dict, key: str) -> tuple[list[dict], dict]:
    inicio = str(catalogo["inicio_calibracion"])
    params = {
        "series_id": codigo,
        "api_key": key,
        "file_type": "json",
        "realtime_start": inicio,
        "realtime_end": "9999-12-31",
        "observation_start": inicio,
        "sort_order": "asc",
        "limit": str(PAGE_LIMIT),
    }
    filas: list[dict] = []
    offset = 0
    while True:
        respuesta = requests.get(
            catalogo["base_api"],
            params={**params, "offset": str(offset)},
            headers=HTTP_HEADERS,
            timeout=HTTP_TIMEOUT,
        )
        if respuesta.status_code != 200:
            raise RuntimeError(
                f"FRED {codigo}: HTTP {respuesta.status_code} — {respuesta.text[:200]}"
            )
        payload = respuesta.json()
        if "observations" not in payload:
            raise RuntimeError(f"FRED {codigo}: respuesta inesperada: {str(payload)[:200]}")
        lote = payload["observations"]
        filas.extend(lote)
        total = int(payload.get("count", len(filas)))
        if not lote or len(filas) >= total:
            break
        offset += len(lote)
    params_publicos = {k: v for k, v in params.items() if k != "api_key"}
    return filas, params_publicos


def guardar_snapshot(codigo: str, rows: list[dict], metadata: dict) -> Path:
    return crudo.guardar_snapshot("fred", codigo, rows, metadata, clave_datos="observations")


def ruta_ultimo_snapshot(codigo: str) -> Path:
    return crudo.ruta_ultimo_snapshot("fred", codigo)


def cargar_snapshot(codigo: str) -> dict:
    return crudo.cargar_snapshot("fred", codigo, clave_datos="observations")


def normalizar_unidades(versiones: pd.DataFrame, cfg: dict) -> pd.DataFrame:
    """Lleva las versiones viejas a las unidades actuales del catalogo.

    El crudo no se toca; se normaliza la version segun su realtime_start, para
    que un mismo dato en unidades viejas y nuevas sea comparable sin cambiar
    el valor economico. Regla declarada en config/series.yml.
    """
    out = versiones.copy()
    for regla in cfg.get("normalizacion_unidades", []):
        limite = pd.Timestamp(regla["realtime_start_antes_de"])
        mascara = out["realtime_start"] < limite
        out.loc[mascara, "value"] = out.loc[mascara, "value"] * float(regla["factor"])
    return out


def cargar_versiones(codigo: str, catalogo: dict | None = None) -> pd.DataFrame:
    catalogo = catalogo or cargar_catalogo()
    cfg = catalogo["series"][codigo]
    documento = cargar_snapshot(codigo)
    frame = parsear_observaciones(documento["observations"])
    frame = normalizar_unidades(frame, cfg)
    return agregar_known_at(frame, cfg, _zona(catalogo))


def ingestar_serie(codigo: str, catalogo: dict, key: str) -> Path:
    cfg = catalogo["series"][codigo]
    filas, params = descargar_vintages(codigo, cfg, catalogo, key)
    parsear_observaciones(filas)  # valida antes de guardar
    metadata = {
        "source": cfg["fuente"],
        "series_id": codigo,
        "url": catalogo["base_api"],
        "parametros": params,
        "unidades": cfg["unidades"],
        "frecuencia": cfg["frecuencia"],
        "eslabon": cfg["eslabon"],
        "inicio_calibracion": str(catalogo["inicio_calibracion"]),
    }
    ruta = guardar_snapshot(codigo, filas, metadata)
    print(f"  OK FRED {codigo}: {len(filas)} versiones -> {ruta}")
    return ruta


def main(argv: list[str] | None = None) -> int:
    catalogo = cargar_catalogo()
    key = api_key()
    codigos = argv or list(catalogo["series"].keys())
    for codigo in codigos:
        if codigo not in catalogo["series"]:
            print(f"  FALLO FRED: {codigo} no esta en el catalogo")
            return 1
        try:
            ingestar_serie(codigo, catalogo, key)
        except Exception as exc:
            print(f"  FALLO FRED {codigo}: {exc}")
            return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
