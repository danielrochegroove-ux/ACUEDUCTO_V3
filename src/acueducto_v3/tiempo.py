"""Utilidades de fecha/hora del sistema (una sola fuente)."""
from __future__ import annotations

from zoneinfo import ZoneInfo

import pandas as pd


def siguiente_dia_habil(fecha) -> pd.Timestamp:
    siguiente = pd.Timestamp(fecha).normalize() + pd.Timedelta(days=1)
    while siguiente.dayofweek >= 5:
        siguiente += pd.Timedelta(days=1)
    return siguiente


def timestamp_conocido(fecha, hora: str, zona: ZoneInfo) -> pd.Timestamp:
    hh, mm = (int(parte) for parte in str(hora).split(":"))
    base = pd.Timestamp(fecha).normalize().tz_localize(zona)
    return base + pd.Timedelta(hours=hh, minutes=mm)


def siguiente_viernes(fecha) -> pd.Timestamp:
    actual = pd.Timestamp(fecha).normalize()
    dias = (4 - actual.dayofweek) % 7
    if dias == 0:
        dias = 7
    return actual + pd.Timedelta(days=dias)


def ahora_en(zona: ZoneInfo) -> pd.Timestamp:
    return pd.Timestamp.now(tz=zona)


def a_nanos(serie: pd.Series) -> "np.ndarray":
    """Convierte una serie datetime (con o sin zona) a enteros nanosegundos UTC."""
    import numpy as np

    serie = pd.Series(serie) if not isinstance(serie, pd.Series) else serie
    return (
        pd.to_datetime(serie, utc=True)
        .astype("datetime64[ns, UTC]")
        .astype("int64")
        .to_numpy()
    )
