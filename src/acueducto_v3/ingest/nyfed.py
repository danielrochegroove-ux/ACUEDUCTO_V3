"""Ingesta desde la Reserva Federal de Nueva York: SOFR y SRP/SRF.

- SOFR: tasa overnight garantizada, percentiles y volumen (contexto).
- SRP/SRF: operaciones repo de pie del NY Fed. El endpoint trae tambien las
  operaciones "Reverse Repo" (ON RRP) y el filtro operationType de la URL es un
  no-op silencioso: por eso se filtra en codigo por operationType incluido en el
  catalogo. Puede haber varias operaciones por dia (manana y tarde).

Crudo inmutable con metadata y hash; sin rellenos ni interpolaciones.
"""
from __future__ import annotations

import sys
from typing import Any
from zoneinfo import ZoneInfo

import pandas as pd
import requests

from .. import raw as crudo
from ..contracts.fuentes import cargar_fuentes
from ..tiempo import siguiente_dia_habil, timestamp_conocido

HTTP_TIMEOUT = 90
HTTP_HEADERS = {"User-Agent": "Mozilla/5.0"}
SOFR_CODIGO = "SOFR"
SRP_CODIGO = "SRP"
RAW_SOURCE = "nyfed"


def _zona(fuentes: dict) -> ZoneInfo:
    return ZoneInfo(fuentes["zona_horaria"])


def _hoy_et(fuentes: dict) -> str:
    return str(pd.Timestamp.now(tz=_zona(fuentes)).date())


def _get_json(url: str, params: dict) -> dict:
    respuesta = requests.get(url, params=params, headers=HTTP_HEADERS, timeout=HTTP_TIMEOUT)
    if respuesta.status_code != 200:
        raise RuntimeError(f"NY Fed: HTTP {respuesta.status_code} — {respuesta.text[:200]}")
    payload = respuesta.json()
    if not isinstance(payload, dict):
        raise RuntimeError("NY Fed: respuesta inesperada")
    return payload


def _bad_values(series: pd.Series, numeric: pd.Series) -> bool:
    texto = series.astype(str).str.strip()
    return (series.notna() & ~texto.isin([".", "", "None", "nan"]) & numeric.isna()).any()


def parsear_sofr(payload: dict, cfg: dict, zona: ZoneInfo) -> pd.DataFrame:
    ref = payload.get("refRates") if isinstance(payload, dict) else None
    if not isinstance(ref, list) or not ref:
        raise RuntimeError("NY Fed SOFR: respuesta vacia o invalida")
    raw = pd.DataFrame(ref)
    requeridos = ("effectiveDate", "percentRate", "volumeInBillions")
    faltan = [campo for campo in requeridos if campo not in raw.columns]
    if faltan:
        raise RuntimeError(f"NY Fed SOFR: faltan campos: {', '.join(faltan)}")

    fechas = pd.to_datetime(raw["effectiveDate"], errors="coerce").dt.normalize()
    if fechas.isna().any():
        raise RuntimeError("NY Fed SOFR: fechas invalidas")
    tasa = pd.to_numeric(raw["percentRate"], errors="coerce")
    if _bad_values(raw["percentRate"], tasa) or tasa.isna().any():
        raise RuntimeError("NY Fed SOFR: tasa invalida")
    volumen = pd.to_numeric(raw["volumeInBillions"], errors="coerce")
    if _bad_values(raw["volumeInBillions"], volumen) or volumen.isna().any():
        raise RuntimeError("NY Fed SOFR: volumen invalido")

    frame = pd.DataFrame(
        {
            "effective_date": fechas,
            "rate_pct": tasa.astype(float),
            "volume_billions": volumen.astype(float),
        }
    )
    if "percentPercentile1" in raw.columns:
        frame["percentile_1"] = pd.to_numeric(raw["percentPercentile1"], errors="coerce")
    if "percentPercentile25" in raw.columns:
        frame["percentile_25"] = pd.to_numeric(raw["percentPercentile25"], errors="coerce")
    if "percentPercentile75" in raw.columns:
        frame["percentile_75"] = pd.to_numeric(raw["percentPercentile75"], errors="coerce")
    if "percentPercentile99" in raw.columns:
        frame["percentile_99"] = pd.to_numeric(raw["percentPercentile99"], errors="coerce")
    frame["revision_indicator"] = raw.get("revisionIndicator", "").astype(str) if "revisionIndicator" in raw.columns else ""

    inicio = pd.Timestamp(cfg["inicio_calibracion"])
    frame = frame[frame["effective_date"] >= inicio].copy()
    if frame.empty:
        raise RuntimeError("NY Fed SOFR: sin datos desde el inicio de calibracion")
    if frame["effective_date"].duplicated().any():
        raise RuntimeError("NY Fed SOFR: fechas duplicadas")
    frame = frame.sort_values("effective_date").reset_index(drop=True)
    frame["known_at"] = [
        timestamp_conocido(siguiente_dia_habil(fecha), cfg["hora_conocido"], zona)
        for fecha in frame["effective_date"]
    ]
    return frame


def parsear_srp(payload: dict, cfg: dict, zona: ZoneInfo) -> pd.DataFrame:
    repo = payload.get("repo") if isinstance(payload, dict) else None
    ops = repo.get("operations") if isinstance(repo, dict) else None
    if not isinstance(ops, list) or not ops:
        raise RuntimeError("NY Fed SRP: respuesta vacia o invalida")
    raw = pd.DataFrame(ops)
    requeridos = ("operationId", "operationDate", "operationType", "operationMethod", "totalAmtAccepted", "totalAmtSubmitted")
    faltan = [campo for campo in requeridos if campo not in raw.columns]
    if faltan:
        raise RuntimeError(f"NY Fed SRP: faltan campos: {', '.join(faltan)}")

    tipo = cfg["operation_type_incluido"]
    filtrado = raw[raw["operationType"] == tipo].copy()
    if filtrado.empty:
        raise RuntimeError(f"NY Fed SRP: no hay operaciones de tipo {tipo}")
    if filtrado["operationId"].duplicated().any():
        raise RuntimeError("NY Fed SRP: operationId duplicado")

    fechas = pd.to_datetime(filtrado["operationDate"], errors="coerce").dt.normalize()
    if fechas.isna().any():
        raise RuntimeError("NY Fed SRP: fechas invalidas")
    aceptado = pd.to_numeric(filtrado["totalAmtAccepted"], errors="coerce")
    propuesto = pd.to_numeric(filtrado["totalAmtSubmitted"], errors="coerce")
    if _bad_values(filtrado["totalAmtAccepted"], aceptado) or aceptado.isna().any():
        raise RuntimeError("NY Fed SRP: monto aceptado invalido")
    if _bad_values(filtrado["totalAmtSubmitted"], propuesto) or propuesto.isna().any():
        raise RuntimeError("NY Fed SRP: monto propuesto invalido")

    frame = pd.DataFrame(
        {
            "operation_id": filtrado["operationId"].astype(str),
            "operation_date": fechas,
            "operation_type": filtrado["operationType"].astype(str),
            "operation_method": filtrado["operationMethod"].astype(str),
            "term": filtrado.get("term", "").astype(str) if "term" in filtrado.columns else "",
            "total_accepted_usd": aceptado.astype(float),
            "total_submitted_usd": propuesto.astype(float),
        }
    )
    inicio = pd.Timestamp(cfg["inicio_calibracion"])
    frame = frame[frame["operation_date"] >= inicio].copy()
    if frame.empty:
        raise RuntimeError("NY Fed SRP: sin operaciones desde el inicio de calibracion")
    frame = frame.sort_values(["operation_date", "operation_id"]).reset_index(drop=True)

    conocidos = []
    for fila in filtrado.set_index("operationId").loc[frame["operation_id"]].itertuples():
        fecha = pd.Timestamp(fila.operationDate).normalize()
        conocido = None
        actualizado = getattr(fila, "lastUpdated", None)
        if actualizado:
            try:
                candidato = pd.Timestamp(actualizado)
                if pd.notna(candidato):
                    conocido = candidato.tz_localize(zona)
            except (ValueError, TypeError):
                conocido = None
        if conocido is None:
            cierre = getattr(fila, "closeTime", None)
            hora = str(cierre) if cierre else "17:00"
            conocido = timestamp_conocido(fecha, hora, zona)
        if conocido.date() < fecha.date():
            conocido = timestamp_conocido(fecha, "17:00", zona)
        conocidos.append(conocido)
    frame["known_at"] = conocidos
    return frame


def srp_diario(operaciones: pd.DataFrame) -> pd.DataFrame:
    diario = (
        operaciones.groupby("operation_date", as_index=False)
        .agg(
            total_accepted_usd=("total_accepted_usd", "sum"),
            total_submitted_usd=("total_submitted_usd", "sum"),
            n_operaciones=("operation_id", "count"),
            known_at=("known_at", "max"),
        )
        .sort_values("operation_date")
        .reset_index(drop=True)
    )
    diario["total_accepted_millones_usd"] = diario["total_accepted_usd"] / 1_000_000.0
    return diario


def descargar_sofr(fuentes: dict, hasta: str | None = None):
    cfg = fuentes["fuentes"]["NYFED_SOFR"]
    zona = _zona(fuentes)
    hasta = hasta or _hoy_et(fuentes)
    parametros = {"startDate": cfg["inicio_calibracion"], "endDate": hasta}
    payload = _get_json(cfg["url"], parametros)
    parsear_sofr(payload, cfg, zona)
    metadata = {
        "source": cfg["proveedor"],
        "fuente_id": "NYFED_SOFR",
        "url": cfg["url"],
        "parametros": parametros,
        "unidades_tasa": cfg["unidades_tasa"],
        "unidades_volumen": cfg["unidades_volumen"],
        "frecuencia": cfg["frecuencia"],
        "eslabon": cfg["eslabon"],
        "inicio_calibracion": cfg["inicio_calibracion"],
    }
    ruta = crudo.guardar_snapshot(RAW_SOURCE, SOFR_CODIGO, payload, metadata, clave_datos="payload")
    print(f"  OK NY Fed SOFR: {len(payload.get('refRates', []))} tasas -> {ruta}")
    return ruta


def descargar_srp(fuentes: dict, hasta: str | None = None):
    cfg = fuentes["fuentes"]["NYFED_SRP"]
    zona = _zona(fuentes)
    hasta = hasta or _hoy_et(fuentes)
    parametros = {"startDate": cfg["inicio_calibracion"], "endDate": hasta}
    payload = _get_json(cfg["url"], parametros)
    parsear_srp(payload, cfg, zona)
    metadata = {
        "source": cfg["proveedor"],
        "fuente_id": "NYFED_SRP",
        "url": cfg["url"],
        "parametros": parametros,
        "unidades": cfg["unidades"],
        "frecuencia": cfg["frecuencia"],
        "eslabon": cfg["eslabon"],
        "inicio_calibracion": cfg["inicio_calibracion"],
        "operation_type_incluido": cfg["operation_type_incluido"],
    }
    ruta = crudo.guardar_snapshot(RAW_SOURCE, SRP_CODIGO, payload, metadata, clave_datos="payload")
    print(f"  OK NY Fed SRP: {len(payload.get('repo', {}).get('operations', []))} operaciones -> {ruta}")
    return ruta


def cargar_snapshot_sofr() -> dict:
    return crudo.cargar_snapshot(RAW_SOURCE, SOFR_CODIGO, clave_datos="payload")


def cargar_snapshot_srp() -> dict:
    return crudo.cargar_snapshot(RAW_SOURCE, SRP_CODIGO, clave_datos="payload")


def cargar_sofr(fuentes: dict | None = None) -> pd.DataFrame:
    fuentes = fuentes or cargar_fuentes()
    cfg = fuentes["fuentes"]["NYFED_SOFR"]
    documento = cargar_snapshot_sofr()
    return parsear_sofr(documento["payload"], cfg, _zona(fuentes))


def cargar_operaciones_srp(fuentes: dict | None = None) -> pd.DataFrame:
    fuentes = fuentes or cargar_fuentes()
    cfg = fuentes["fuentes"]["NYFED_SRP"]
    documento = cargar_snapshot_srp()
    return parsear_srp(documento["payload"], cfg, _zona(fuentes))


def cargar_srp_diario(fuentes: dict | None = None) -> pd.DataFrame:
    return srp_diario(cargar_operaciones_srp(fuentes))


def main(argv: list[str] | None = None) -> int:
    fuentes = cargar_fuentes()
    objetivo = [a.upper() for a in (argv or ["SOFR", "SRP"])]
    try:
        if "SOFR" in objetivo:
            descargar_sofr(fuentes)
        if "SRP" in objetivo:
            descargar_srp(fuentes)
    except Exception as exc:
        print(f"  FALLO NY Fed: {exc}")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
