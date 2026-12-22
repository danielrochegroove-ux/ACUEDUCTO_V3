# Análisis de la deriva de la razón de transmisión

Fecha: 2026-12-22
Estado: **análisis reproducible; no cambia producción**.
Comando: `PYTHONPATH=src python3 -m acueducto_v3.analisis_transmision`

## Pregunta

¿El nivel bajo de `Transmision = RESERVAS / Liquidez_neta` puede ser un artefacto de
deriva secular (efectivo en circulación creciente) más que escasez de reservas?

## Método

- Serie alternativa: `Transmision_activos = RESERVAS / Activos_bancos`.
  `RESERVAS` = WRBWFRBL (H.4.1, nivel del miércoles); `Activos_bancos` = TLAACBW027SBOG
  (H.8, activos totales de bancos comerciales, millones de USD).
- La columna del panel ya viene alineada al mismo miércoles: se toma la fecha del H.8
  conocida al corte y la reserva del H.4.1 de esa misma fecha, con vintages y `known_at`.
- Salud = percentil expandente de la razón, mínimo 78 semanas (igual que `Transmision`).
- La serie H.8 está en catálogo/panel/cobertura como contexto/análisis; no puntúa.

## Resultados al último corte

- Corte: 2026-12-18
- Razón actual (reservas / liquidez neta): 0.502; salud 0.6%.
- Razón alternativa (reservas / activos bancos): 0.115; salud 5.5%.
- Correlación descriptiva entre ambas razones (histórico común, n=310): 0.919. No se usa como prueba: dos series con tendencia suelen correlacionar solas y esto no indica causalidad ni validez.
- Tendencia con el tiempo: actual -0.67; alternativa -0.85.
- Rango de la razón actual: 0.501 a 0.607; alternativa: 0.111 a 0.192.
- Salud actual: n=233, mediana 26.9%; salud alternativa: n=233, mediana 12.0%.

## Lectura

La razón alternativa también cae con el tiempo y al último corte queda en un percentil
muy bajo (5.5%, también CRISIS). La correlación alta no se usa como prueba: series con
tendencia correlacionan solas. Por lo tanto, este chequeo **no muestra** que el nivel
bajo de `Transmision` sea solo un artefacto de deriva; tampoco prueba que no lo sea,
porque el período 2021-2026 incluye QT (reservas cayendo respecto de activos) y el
efectivo puede afectar ambas razones.

## Decisión

- **No se cambia la métrica de producción** en este ciclo.
- `TLAACBW027SBOG` y `Transmision_activos` quedan en catálogo/panel/cobertura como
  contexto y para este análisis reproducible.
- Queda en `DEUDA.md` (D-14) revisar en un período más largo y decidir si se
  complementa o reemplaza `Transmision`.
