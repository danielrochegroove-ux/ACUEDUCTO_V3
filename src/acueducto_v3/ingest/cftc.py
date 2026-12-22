"""Ingesta del COT de la CFTC: Traders in Financial Futures (solo futuros),
contrato S&P 500 Consolidated.

Calendario de conocimiento (hora de Nueva York):
- Histórico: observado martes, publicado viernes 15:30 ET.
- Desde 2026-12-14 la CFTC publica dos veces por semana: datos observados el
  lunes se conocen el miércoles 15:30 ET; datos observados el miércoles se
  conocen el viernes 15:30 ET. Fechas atípicas permitidas solo en días hábiles.
Nunca se usa un dato antes de su hora. Crudo inmutable con metadata y hash.
Sin rellenos de semanas.
"""
from __future__ import annotations

from typing import Any
from zoneinfo import ZoneInfo

import pandas as pd
import requests

from .. import raw as crudo
from ..contracts.fuentes import cargar_fuentes
from ..tiempo import siguiente_viernes, timestamp_conocido

HTTP_TIMEOUT = 90
HTTP_HEADERS = {"User-Agent": "Mozilla/5.0"}
RAW_SOURCE = "cftc"
COT_CODIGO = "COT_SP500"

CAMPOS_REQUERIDOS = (
    "report_date_as_yyyy_mm_dd",
    "open_interest_all",
    "asset_mgr_positions_long",
    "asset_mgr_positions_short",
    "lev_money_positions_long",
    "lev_money_positions_short",
)


def _zona(fuentes: dict) -> ZoneInfo:
    return ZoneInfo(fuentes["zona_horaria"])


def parsear_cot(payload: Any, cfg: dict, fuentes: dict) -> pd.DataFrame:
    if not isinstance(payload, list) or not payload:
        raise RuntimeError("COT: respuesta vacia o invalida de la CFTC")
    raw = pd.DataFrame(payload)
    faltan = [campo for campo in CAMPOS_REQUERIDOS if campo not in raw.columns]
    if faltan:
        raise RuntimeError(f"COT: faltan campos en la respuesta: {', '.join(faltan)}")

    fechas = pd.to_datetime(raw["report_date_as_yyyy_mm_dd"], errors="coerce").dt.normalize()
    if fechas.isna().any():
        raise RuntimeError("COT: fechas invalidas")

    numericos = {}
    for campo in CAMPOS_REQUERIDOS[1:]:
        serie = pd.to_numeric(raw[campo], errors="coerce")
        texto = raw[campo].astype(str).str.strip()
        malos = raw[campo].notna() & ~texto.isin([".", "", "None", "nan"]) & serie.isna()
        if malos.any() or serie.isna().any():
            raise RuntimeError(f"COT: valores no numericos en {campo}")
        numericos[campo] = serie.astype(float)

    frame = pd.DataFrame(
        {
            "observation_date": fechas,
            "open_interest": numericos["open_interest_all"],
            "asset_mgr_long": numericos["asset_mgr_positions_long"],
            "asset_mgr_short": numericos["asset_mgr_positions_short"],
            "lev_funds_long": numericos["lev_money_positions_long"],
            "lev_funds_short": numericos["lev_money_positions_short"],
        }
    )
    frame["asset_mgr_net"] = frame["asset_mgr_long"] - frame["asset_mgr_short"]
    frame["lev_funds_net"] = frame["lev_funds_long"] - frame["lev_funds_short"]

    inicio = pd.Timestamp(cfg["inicio_calibracion"])
    frame = frame[frame["observation_date"] >= inicio].copy()
    if frame.empty:
        raise RuntimeError("COT: sin datos desde el inicio de calibracion")
    if frame["observation_date"].duplicated().any():
        raise RuntimeError("COT: fechas de observacion duplicadas")

    # Solo días hábiles. Desde publicacion_doble_desde, un dato observado el
    # lunes se conoce el miércoles siguiente (+2 días) a la hora_de_conocido;
    # el resto (martes histórico, miércoles nuevo, fechas atípicas de feriado)
    # se conoce el viernes siguiente a las 15:30 ET.
    if (frame["observation_date"].dt.dayofweek >= 5).any():
        raise RuntimeError("COT: hay observaciones en fin de semana")

    frame = frame.sort_values("observation_date").reset_index(drop=True)
    zona = _zona(fuentes)
    inicio_doble = pd.Timestamp(cfg.get("publicacion_doble_desde", "2100-01-01"))

    def _fecha_conocido(fecha: pd.Timestamp) -> pd.Timestamp:
        if fecha >= inicio_doble and fecha.dayofweek == 0:
            return fecha + pd.Timedelta(days=2)  # lunes -> miércoles
        return siguiente_viernes(fecha)

    frame["known_at"] = [
        timestamp_conocido(_fecha_conocido(fecha), cfg["hora_conocido"], zona)
        for fecha in frame["observation_date"]
    ]
    return frame


def as_of_cot(frame: pd.DataFrame, cutoff, zona: ZoneInfo) -> dict[str, Any]:
    corte = pd.Timestamp(cutoff)
    corte = corte.tz_localize(zona) if corte.tzinfo is None else corte.tz_convert(zona)
    elegibles = frame[frame["known_at"] <= corte]
    if elegibles.empty:
        return {"observation_date": pd.NaT, "known_at": pd.NaT}
    fila = elegibles.sort_values("observation_date").iloc[-1]
    return {
        "observation_date": fila["observation_date"],
        "known_at": fila["known_at"],
        "open_interest": float(fila["open_interest"]),
        "asset_mgr_net": float(fila["asset_mgr_net"]),
        "lev_funds_net": float(fila["lev_funds_net"]),
    }


def descargar_cot(fuentes: dict | None = None):
    fuentes = fuentes or cargar_fuentes()
    cfg = fuentes["fuentes"]["CFTC_COT_SP500"]
    parametros = {
        "$select": ",".join(cfg["campos"]),
        "$where": cfg["filtro_mercado"],
        "$order": "report_date_as_yyyy_mm_dd ASC",
        "$limit": "10000",
    }
    respuesta = requests.get(cfg["url"], params=parametros, headers=HTTP_HEADERS, timeout=HTTP_TIMEOUT)
    if respuesta.status_code != 200:
        raise RuntimeError(f"COT: HTTP {respuesta.status_code} — {respuesta.text[:200]}")
    payload = respuesta.json()
    if not isinstance(payload, list):
        raise RuntimeError("COT: respuesta inesperada de la CFTC")
    parsear_cot(payload, cfg, fuentes)
    metadata = {
        "source": cfg["proveedor"],
        "fuente_id": "CFTC_COT_SP500",
        "url": cfg["url"],
        "parametros": parametros,
        "unidades": cfg["unidades"],
        "frecuencia": cfg["frecuencia"],
        "eslabon": cfg["eslabon"],
        "mercado": cfg["mercado"],
        "inicio_calibracion": cfg["inicio_calibracion"],
    }
    ruta = crudo.guardar_snapshot(RAW_SOURCE, COT_CODIGO, payload, metadata, clave_datos="payload")
    print(f"  OK CFTC COT: {len(payload)} filas -> {ruta}")
    return ruta


def cargar_snapshot_cot() -> dict:
    return crudo.cargar_snapshot(RAW_SOURCE, COT_CODIGO, clave_datos="payload")


def cargar_cot(fuentes: dict | None = None) -> pd.DataFrame:
    fuentes = fuentes or cargar_fuentes()
    cfg = fuentes["fuentes"]["CFTC_COT_SP500"]
    documento = cargar_snapshot_cot()
    return parsear_cot(documento["payload"], cfg, fuentes)


def main() -> int:
    try:
        descargar_cot()
    except Exception as exc:
        print(f"  FALLO CFTC COT: {exc}")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
