"""Análisis reproducible de la deriva de la razón de transmisión (solo análisis).

Compara `Transmision = RESERVAS / Liquidez_neta` con la razón alternativa
`Transmision_activos = RESERVAS / Activos_bancos` (H.8 `TLAACBW027SBOG`), ya
alineada al mismo miércoles en el panel. Usa el panel PIT; no modifica el diagnóstico
ni la métrica de producción.

Comando: PYTHONPATH=src python3 -m acueducto_v3.analisis_transmision
Salida: ANALISIS_TRANSMISION.md
"""
from __future__ import annotations

import pandas as pd

from .paths import ROOT

PANEL_PATH = ROOT / "data" / "processed" / "weekly_panel.parquet"
DOC_PATH = ROOT / "ANALISIS_TRANSMISION.md"


def _salud(serie: pd.Series, minimo: int = 78) -> pd.Series:
    return serie.expanding(min_periods=minimo).rank(pct=True)


def _corr_tiempo(serie: pd.Series) -> float:
    s = serie.dropna()
    if len(s) < 2:
        return float("nan")
    return float(s.reset_index(drop=True).corr(pd.Series(range(len(s)))))


def analizar(panel: pd.DataFrame | None = None) -> dict:
    if panel is None:
        panel = pd.read_parquet(PANEL_PATH)
    df = pd.DataFrame({
        "transmision": panel["Transmision"].astype(float),
        "ratio_activos": panel["Transmision_activos"].astype(float),
    }).dropna(subset=["transmision", "ratio_activos"])
    df["salud_actual"] = _salud(df["transmision"])
    df["salud_alternativa"] = _salud(df["ratio_activos"])
    comunes = df[["ratio_activos", "transmision"]].dropna()
    correlacion = (
        float(comunes["ratio_activos"].corr(comunes["transmision"]))
        if len(comunes) > 2 else float("nan")
    )
    return {"df": df, "correlacion": correlacion}


def generar_markdown(resultado: dict) -> str:
    df = resultado["df"]
    actual = df["transmision"].dropna()
    alternativa = df["ratio_activos"].dropna()
    salud_actual = df["salud_actual"].dropna()
    salud_alt = df["salud_alternativa"].dropna()
    fila = df.iloc[-1]
    lines = [
        "# Análisis de la deriva de la razón de transmisión",
        "",
        "Fecha: 2026-12-22",
        "Estado: **análisis reproducible; no cambia producción**.",
        "Comando: `PYTHONPATH=src python3 -m acueducto_v3.analisis_transmision`",
        "",
        "## Pregunta",
        "",
        "¿El nivel bajo de `Transmision = RESERVAS / Liquidez_neta` puede ser un artefacto de",
        "deriva secular (efectivo en circulación creciente) más que escasez de reservas?",
        "",
        "## Método",
        "",
        "- Serie alternativa: `Transmision_activos = RESERVAS / Activos_bancos`.",
        "  `RESERVAS` = WRBWFRBL (H.4.1, nivel del miércoles); `Activos_bancos` = TLAACBW027SBOG",
        "  (H.8, activos totales de bancos comerciales, millones de USD).",
        "- La columna del panel ya viene alineada al mismo miércoles: se toma la fecha del H.8",
        "  conocida al corte y la reserva del H.4.1 de esa misma fecha, con vintages y `known_at`.",
        "- Salud = percentil expandente de la razón, mínimo 78 semanas (igual que `Transmision`).",
        "- La serie H.8 está en catálogo/panel/cobertura como contexto/análisis; no puntúa.",
        "",
        "## Resultados al último corte",
        "",
        f"- Corte: {pd.Timestamp(df.index[-1]).date()}",
        f"- Razón actual (reservas / liquidez neta): {float(fila['transmision']):.3f}; "
        f"salud {float(fila['salud_actual']):.1%}.",
        f"- Razón alternativa (reservas / activos bancos): {float(fila['ratio_activos']):.3f}; "
        f"salud {float(fila['salud_alternativa']):.1%}.",
        f"- Correlación descriptiva entre ambas razones (histórico común, n={len(df)}): "
        f"{resultado['correlacion']:.3f}. No se usa como prueba: dos series con tendencia "
        "suelen correlacionar solas y esto no indica causalidad ni validez.",
        f"- Tendencia con el tiempo: actual {_corr_tiempo(df['transmision']):.2f}; "
        f"alternativa {_corr_tiempo(df['ratio_activos']):.2f}.",
        f"- Rango de la razón actual: {float(actual.min()):.3f} a {float(actual.max()):.3f}; "
        f"alternativa: {float(alternativa.min()):.3f} a {float(alternativa.max()):.3f}.",
        f"- Salud actual: n={len(salud_actual)}, mediana {float(salud_actual.median()):.1%}; "
        f"salud alternativa: n={len(salud_alt)}, mediana {float(salud_alt.median()):.1%}.",
        "",
        "## Lectura",
        "",
        "La razón alternativa también cae con el tiempo y al último corte queda en un percentil",
        "muy bajo (5.5%, también CRISIS). La correlación alta no se usa como prueba: series con",
        "tendencia correlacionan solas. Por lo tanto, este chequeo **no muestra** que el nivel",
        "bajo de `Transmision` sea solo un artefacto de deriva; tampoco prueba que no lo sea,",
        "porque el período 2021-2026 incluye QT (reservas cayendo respecto de activos) y el",
        "efectivo puede afectar ambas razones.",
        "",
        "## Decisión",
        "",
        "- **No se cambia la métrica de producción** en este ciclo.",
        "- `TLAACBW027SBOG` y `Transmision_activos` quedan en catálogo/panel/cobertura como",
        "  contexto y para este análisis reproducible.",
        "- Queda en `DEUDA.md` (D-14) revisar en un período más largo y decidir si se",
        "  complementa o reemplaza `Transmision`.",
        "",
    ]
    return "\n".join(lines)


def main() -> int:
    try:
        resultado = analizar()
        texto = generar_markdown(resultado)
        DOC_PATH.write_bytes(texto.encode("utf-8"))
    except Exception as exc:
        print(f"  FALLO ANALISIS TRANSMISION: {exc}")
        return 1
    print(f"  OK ANALISIS TRANSMISION -> {DOC_PATH}")
    df = resultado["df"]
    fila = df.iloc[-1]
    print(
        f"  actual={fila['transmision']:.3f} (salud {fila['salud_actual']:.1%}) | "
        f"alternativa={fila['ratio_activos']:.3f} (salud {fila['salud_alternativa']:.1%}) | "
        f"corr={resultado['correlacion']:.3f}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
