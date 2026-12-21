# Diferencias v2 vs v3 — ACUEDUCTO

Generado: datos al corte 2026-12-18 (sin marca de ejecución)
Comando reproducible: `PYTHONPATH=src python3 -m acueducto_v3.comparar_v2`

Documento de corrida paralela. Lee v2 en **solo lectura** desde
`/mnt/d/ACUEDUCTO/data/processed/`; no modifica v2. v3 se construye desde sus crudos.

## 1. Resumen ejecutivo

- v2: 862 semanas (2010-06-18 a 2026-12-18); v3: 311 semanas (2021-01-08 a 2026-12-18).
- Semanas comunes: **311** (desde 2021-01-08); índices idénticos desde 2021: **True**.
- Al 2026-12-18: v2 da luz **VERDE** / global **SANO** (78.1%); v3 da luz **ROJA** / global **ESTRES** (14.8%).
- No hay contradicciones de datos: las diferencias de panel se explican por corte/lag y vintages (revisiones); las unidades normalizadas no agregan divergencia. Las de diagnóstico, por calibración desde 2021, correcciones de datos, FONDEO nuevo y una diferencia de regla global/semáforo (detallada abajo).

## 2. Comparación del panel (semanas comunes)

| columna_v2 | columna_v3 | semanas_comunes | comparables | con_diferencia | max_dif_abs | solo_uno_NaN | causa |
|---|---|---|---|---|---|---|---|
| WALCL | WALCL | 311 | 311 | 0 | 0 | 0 | Igual: misma observación H.4.1; ambos eligen el mismo miércoles. |
| WRESBAL | WRESBAL | 311 | 311 | 1 | 7.159e+04 | 0 | Diferencia de 1 semana (2025-04-04) por vintage: v3 usa la primera versión conocida; v2 usa la serie actual revisada. |
| TGA | TGA | 311 | 311 | 1 | 4.685e+04 | 0 | Diferencia de 1 semana (2025-04-04) por vintage: v3 usa la primera versión conocida; v2 usa la serie actual revisada. |
| RRP | RRP | 311 | 300 | 288 | 2.454e+05 | 11 | Corte distinto: v2 usa lag de 1 día (jueves); v3 usa el resultado del mismo día a las 16:30 ET (ON RRP se conoce 13:15 ET). |
| DFF | DFF | 311 | 311 | 15 | 0.25 | 0 | v2 con lag 0 incluye el dato del viernes que FRED publica el día hábil siguiente; v3 exige 1 día hábil 16:30 ET y usa el jueves. |
| DGS10 | DGS10 | 311 | 303 | 284 | 0.23 | 8 | v2 con lag 0 usa el cierre del viernes antes de que FRED lo publique (H.15, día hábil siguiente); v3 usa el jueves y evita lookahead. |
| DGS2 | DGS2 | 311 | 303 | 272 | 0.33 | 8 | v2 con lag 0 usa el cierre del viernes antes de publicarse; v3 exige 1 día hábil 16:30 ET y usa el jueves. |
| TOTLL | TOTLL | 311 | 310 | 309 | 1.024e+05 | 1 | v2 con lag 2 días usaba el miércoles del mismo corte del viernes, pero FRED publica H.8 el viernes siguiente (9 días): lookahead de 1 semana; además v2 usa la serie actual y v3 el vintage. |
| DRTSCILM | SLOOS | 311 | 305 | 0 | 0 | 6 | Igual donde ambos tienen dato (305 semanas); el resto es inicio de ventana/trimestral (v3 arranca en 2021). |
| NFCI | NFCI | 311 | 311 | 310 | 0.223 | 0 | v2 con lag 0 usa el dato del viernes que se publica el miércoles siguiente y la serie actual muy revisada; v3 exige 3 días hábiles 08:30 y vintage, así que usa el viernes anterior. |
| VIX | VIX | 311 | 304 | 10 | 2.99 | 7 | Casi igual; diferencias puntuales por realtime/vintage de FRED (v3 exige que el cierre esté conocido a las 16:30 ET) y huecos de feriado. |
| BAA10Y | BAA10Y | 311 | 299 | 248 | 0.27 | 12 | v2 con lag 0 usa el cierre del viernes antes de publicarse; v3 exige 1 día hábil 16:30 ET y usa el jueves. |
| CN_Reservas | CN_Reservas | 311 | 302 | 281 | 1.55e+05 | 9 | v2 con lag fijo de 15 días; v3 usa la fecha realtime del FMI y vintage (publicación real posterior y revisiones). |
| CN_Yuan | CN_Yuan | 311 | 299 | 296 | 0.1233 | 12 | v2 con lag fijo de 1 día; v3 exige 1 día hábil 16:30 ET y la fecha realtime de H.10 (publicación semanal por lotes). |
| CN_CreditoPIB | CN_CreditoPIB | 311 | 274 | 272 | 32.5 | 37 | v2 con lag fijo de 25 días; el BIS publica mucho después (p. ej. dato de abr-2026 conocido 2026-12-07) y revisa; v3 usa realtime y vintage. |
| CN_Inmob | CN_Inmob | 311 | 278 | 270 | 5.131 | 33 | v2 con lag fijo de 25 días; v3 usa la fecha realtime del BIS y vintage (evita lookahead y toma la versión conocida). |
| Curve_10Y2Y | Curva_10Y2Y | 311 | 303 | 265 | 0.17 | 8 | Derivada de DGS10-DGS2: hereda las mismas diferencias de lag/cierre (v2 viernes; v3 jueves). |
| CO_OpenInterest | CO_OpenInterest | 311 | 311 | 0 | 0 | 0 | Igual: misma fuente CFTC, mismo calendario COT. |
| CO_AssetMgr_Net | CO_AssetMgr_Net | 311 | 311 | 0 | 0 | 0 | Igual: misma fuente CFTC, mismo calendario COT. |
| CO_LevFunds_Net | CO_LevFunds_Net | 311 | 311 | 0 | 0 | 0 | Igual: misma fuente CFTC, mismo calendario COT. |

### Ejemplos de la mayor diferencia por columna

| columna | fecha | v2 | v3 | dif_abs |
|---|---|---|---|---|
| WRESBAL | 2025-04-04 | 3.379e+06 | 3.451e+06 | 7.159e+04 |
| TGA | 2025-04-04 | 3.133e+05 | 3.602e+05 | 4.685e+04 |
| RRP | 2022-12-30 | 2.308e+06 | 2.554e+06 | 2.454e+05 |
| DFF | 2024-11-08 | 4.58 | 4.83 | 0.25 |
| DGS10 | 2023-03-10 | 3.7 | 3.93 | 0.23 |
| DGS2 | 2023-03-17 | 3.81 | 4.14 | 0.33 |
| TOTLL | 2025-02-28 | 1.269e+07 | 1.279e+07 | 1.024e+05 |
| NFCI | 2024-08-02 | -0.36 | -0.583 | 0.223 |
| VIX | 2025-11-21 | 23.43 | 26.42 | 2.99 |
| BAA10Y | 2022-12-02 | 2.03 | 2.3 | 0.27 |
| CN_Reservas | 2023-04-21 | 3.268e+06 | 3.113e+06 | 1.55e+05 |
| CN_Yuan | 2022-04-29 | 6.624 | 6.501 | 0.1233 |
| CN_CreditoPIB | 2021-10-29 | 254.6 | 287.1 | 32.5 |
| CN_Inmob | 2024-09-27 | 93.82 | 98.95 | 5.131 |
| Curve_10Y2Y | 2021-06-18 | 1.19 | 1.36 | 0.17 |

Columnas nuevas de v3 sin equivalente en v2 (FONDEO y derivados): Liquidez_neta, Transmision, SOFR, EFFR, IORB, SOFR_IORB_bp, EFFR_IORB_bp, SOFR_EFFR_bp, SOFR_IORB_bp_sem_prom, SOFR_IORB_bp_sem_max, EFFR_IORB_bp_sem_prom, EFFR_IORB_bp_sem_max, SOFR_EFFR_bp_sem_prom, SOFR_EFFR_bp_sem_max, SRP_uso_dia_millones, SRP_prom_4s_millones, SRP_max_4s_millones, SOFR_volumen_billones_usd.

## 3. Correcciones de datos en v3 (por qué cambia el panel)

- **Vintages PIT:** v2 usa la serie actual (revisada); v3 usa la versión vigente a la fecha de conocimiento.
  Ejemplos: `NFCI` 2024-07-26 pasó de -0.58 (primera versión) a -0.36 (revisión posterior);
  `TOTLL` 2026-11-25 pasó de 14,289.0001 a 14,304.9903; `WRESBAL`/`TGA` 2025-04-04 tienen revisión posterior.
- **Lags y horas reales:** v2 usaba lag_dias simple; v3 usa `known_at` con hora ET + `realtime_start` de ALFRED.
  Casos: `TOTLL` (H.8) v2 usaba el miércoles en el corte del viernes, pero FRED lo publica el viernes siguiente
  (lookahead de 1 semana); `NFCI` v2 lag 0 (dato del viernes se publica miércoles siguiente);
  `DFF/DGS10/DGS2/BAA10Y` v2 lag 0 (viernes no publicado hasta el día hábil siguiente);
  `RRPONTSYD` v2 lag 1 día (jueves) vs v3 mismo día 16:30 ET.
- **China/BIS:** v2 usaba lag fijo (15/25 días); v3 usa la fecha realtime real (BIS publica con meses de retraso
  y revisa). Ejemplo `CN_CreditoPIB`: al 2026-12-04 v2 ya mostraba 303.8 (dato de abr-2026 que FRED recién
  conoce el 2026-12-07), v3 muestra 305.2 (último conocido).
- **Unidades:** FRED cambió unidades de `WRESBAL`, `WTREGEN` y `TRESEGCNM052N`; v3 normaliza por versión
  sin tocar el crudo (v2 ya trabajaba con la serie actual en unidades nuevas; no genera divergencia adicional).
- **Sin diferencia:** `WALCL` y los tres campos COT son idénticos 311/311; `DRTSCILM/SLOOS` coincide donde ambos tienen dato.
- **Huecos/feriados:** diferencias NaN puntuales se deben a que v3 descarta observaciones faltantes (`'.'`) y usa
  la última conocida, mientras v2 podía devolver NaN en días feriados o ventanas iniciales (v3 calibra desde 2021).

## 4. Diferencia de reglas de diagnóstico (v2 vs v3)

| Regla | v2 | v3 |
|---|---|---|
| Percentil propio del indicador | expandente, mínimo 156 semanas (3 años) | expandente, mínimo 78 semanas (1.5 años; convención declarada) |
| Percentil del eslabón | peor indicador; rango móvil 260 semanas, mínimo 130 | igual (peor; 260/130) |
| Eslabones del global | FUENTE, CONDUCTOS, BANCOS, MERCADOS | + **FONDEO** (5 eslabones; global exige los 5 válidos) |
| Percentil global | rango móvil (260/130) del mínimo de percentiles de eslabón | mínimo directo de percentiles de eslabón |
| Semáforo | rango móvil (260/130) del mínimo de global+eslabones; misma regla anti-escondite | mínimo directo de percentiles de eslabón; misma regla anti-escondite |
| China | satélite (4 indicadores) | satélite (mismos 4) |
| Vulnerabilidad | no separada | bloque separado (sin puntaje) |

Consecuencia de calendario: v2 tiene diagnóstico global desde 2018-05-18; v3 desde 2026-03-13 (41 semanas), porque exige las ventanas
mínimas de todos los eslabones (incluido FONDEO) desde 2021 y no rellena faltantes.

## 5. Comparación del diagnóstico

### Último corte lado a lado

| aspecto | v2 | v3 |
|---|---|---|
| Luz | VERDE | ROJA |
| Estado global | SANO | ESTRES |
| Percentil global | 78.1% | 14.8% |
| Eslabón más débil | FUENTE | FUENTE |
| FUENTE (pct / estado / peor) | 44.2% / SANO / Llegada a reservas bancarias | 14.8% / ESTRES / FUENTE_transmision |
| FONDEO (pct / estado / peor) | no existía / no existía / no existía | 44.9% / SANO / FONDEO_srp_prom_4s |
| CONDUCTOS (pct / estado / peor) | 45.0% / SANO / Dirección de la Fed (26 semanas) | 19.7% / ESTRES / CONDUCTOS_fed_26s |
| BANCOS (pct / estado / peor) | 89.6% / SANO / Desincronización reservas-préstamos (8 semanas) | 63.5% / SANO / BANCOS_dessincronia_8s |
| MERCADOS (pct / estado / peor) | 82.3% / SANO / Volatilidad (VIX) | 51.8% / SANO / MERCADOS_nfci_vel_8s |
| CHINA (pct / estado / peor) | 94.6% / VIENTO_FAVOR / Crédito chino (cambio anual) | 77.2% / VIENTO_FAVOR / CHINA_inmob_52s |

Luces en semanas comunes: v2 (AMARILLA: 197, VERDE: 80, ROJA: 34) vs v3 (sin lectura: 270, ROJA: 30, AMARILLA: 9, VERDE: 2). Donde ambos tienen luz (41 semanas), coinciden en 4 (10%).

### Últimas 13 semanas comunes

| fecha | v2_luz | v3_luz | v2_global | v3_global | v2_debil | v3_debil |
|---|---|---|---|---|---|---|
| 2026-09-25 | AMARILLA | ROJA | SANO | CRISIS | BANCOS | FUENTE |
| 2026-10-02 | AMARILLA | ROJA | SANO | ESTRES | BANCOS | BANCOS |
| 2026-10-09 | AMARILLA | ROJA | SANO | ESTRES | BANCOS | BANCOS |
| 2026-10-16 | AMARILLA | ROJA | ATENCION | ESTRES | MERCADOS | MERCADOS |
| 2026-10-23 | VERDE | ROJA | SANO | ESTRES | FUENTE | FUENTE |
| 2026-10-30 | AMARILLA | ROJA | SANO | CRISIS | FUENTE | FUENTE |
| 2026-11-06 | AMARILLA | ROJA | SANO | CRISIS | FUENTE | FUENTE |
| 2026-11-13 | AMARILLA | ROJA | SANO | CRISIS | FUENTE | FUENTE |
| 2026-11-20 | AMARILLA | ROJA | ATENCION | CRISIS | MERCADOS | MERCADOS |
| 2026-11-27 | VERDE | ROJA | SANO | ESTRES | CONDUCTOS | FUENTE |
| 2026-12-04 | AMARILLA | ROJA | SANO | CRISIS | FUENTE | FUENTE |
| 2026-12-11 | VERDE | ROJA | SANO | ESTRES | CONDUCTOS | CONDUCTOS |
| 2026-12-18 | VERDE | ROJA | SANO | ESTRES | FUENTE | FUENTE |

### Acuerdo por eslabón en semanas comunes

| eslabon | semanas_estado_comparables | estado_igual_pct | pct_correlacion | ultimo_pct_v2 | ultimo_pct_v3 | ultimo_estado_v2 | ultimo_estado_v3 |
|---|---|---|---|---|---|---|---|
| FUENTE | 101 | 43.6% | 0.678 | 0.442 | 0.148 | SANO | ESTRES |
| CONDUCTOS | 79 | 82.3% | 0.728 | 0.450 | 0.197 | SANO | ESTRES |
| BANCOS | 41 | 75.6% | 0.881 | 0.896 | 0.635 | SANO | SANO |
| MERCADOS | 97 | 69.1% | 0.867 | 0.823 | 0.518 | SANO | SANO |

### Indicadores equivalentes: correlación de percentiles

| indicador_v2 | indicador_v3 | semanas_comunes | correlacion_pct | ultimo_pct_v2 | ultimo_pct_v3 | causa |
|---|---|---|---|---|---|---|
| FUENTE_liquidez_pct | FUENTE_liquidez_4s_pct | 214 | 0.938 | 0.672 | 0.694 | Liquidez neta 4s; misma fórmula, panel distinto por RRP/vintage. |
| FUENTE_transmision_pct | FUENTE_transmision_pct | 225 | 0.942 | 0.181 | 0.039 | Transmisión reservas/liquidez; misma fórmula, panel distinto por RRP/vintage. |
| FUENTE_tga_pct | FUENTE_tga_4s_pct | 230 | 0.954 | 0.805 | 0.645 | TGA 4s; misma fórmula, panel distinto por vintage. |
| CONDUCTOS_dff_pct | CONDUCTOS_fed_26s_pct | 208 | 0.884 | 0.110 | 0.256 | DFF 26s; v2 viernes vs v3 jueves + calibración. |
| CONDUCTOS_curva_pct | CONDUCTOS_curva_10y2y_pct | 228 | 0.925 | 0.209 | 0.428 | Curva 10y-2y; v2 viernes vs v3 jueves + calibración. |
| CONDUCTOS_spread_pct | CONDUCTOS_baa10y_pct | 226 | 0.970 | 0.916 | 0.780 | BAA10Y; v2 viernes vs v3 jueves + calibración. |
| BANCOS_corr_pct | BANCOS_corr_52s_pct | 178 | 0.595 | 0.468 | 0.302 | Sincronía 52s; afectada por TOTLL (lookahead/revisión) y calibración. |
| BANCOS_dessincronia_pct | BANCOS_dessincronia_8s_pct | 170 | 0.630 | 0.312 | 0.215 | Desincronización 8s; afectada por TOTLL y calibración. |
| BANCOS_prestamos_pct | BANCOS_prestamos_4s_pct | 229 | 0.695 | 0.818 | 0.739 | Préstamos 4s; TOTLL v2 con lookahead+revisión vs v3 vintage. |
| BANCOS_sloos_pct | BANCOS_sloos_pct | 228 | 0.942 | 0.396 | 0.689 | SLOOS; fuente y lag equivalentes; alta coincidencia. |
| MERCADOS_nfci_pct | MERCADOS_nfci_pct | 234 | 0.672 | 0.353 | 0.291 | NFCI; v2 usa dato no publicado aun y serie actual muy revisada; v3 vintage y lag correcto. |
| MERCADOS_nfci_vel_pct | MERCADOS_nfci_vel_8s_pct | 226 | 0.692 | 0.282 | 0.215 | Velocidad NFCI 8s; hereda diferencias de NFCI. |
| MERCADOS_vix_pct | MERCADOS_vix_pct | 230 | 0.953 | 0.274 | 0.333 | VIX; casi igual; diferencias por realtime/vintage puntual. |
| MERCADOS_cot_pct | MERCADOS_cot_4s_pct | 230 | 0.993 | 0.957 | 0.889 | COT fondos apalancados 4s; misma fuente; alta coincidencia. |
| CHINA_credito_pct | CHINA_credito_52s_pct | 145 | -0.437 | 0.286 | 0.529 | Crédito China 52s; v2 lag fijo 25d vs v3 realtime BIS + vintage; baja coincidencia. |
| CHINA_reservas_pct | CHINA_reservas_52s_pct | 173 | 0.265 | 0.538 | 0.692 | Reservas China 52s; v2 lag fijo 15d vs v3 realtime FMI + vintage. |
| CHINA_yuan_pct | CHINA_yuan_26s_pct | 191 | 0.962 | 0.589 | 0.585 | Yuan 26s; v2 lag fijo 1d vs v3 realtime H.10 + calibración. |
| CHINA_inmob_pct | CHINA_inmob_52s_pct | 149 | 0.100 | 0.409 | 0.361 | Inmobiliario China 52s; v2 lag fijo 25d vs v3 realtime BIS + vintage. |

Las correlaciones más bajas se concentran donde v2 tenía lookahead/revisión (TOTLL, NFCI, China/BIS) 
o donde la ventana de calibración cambia el denominador del percentil (2021+ vs 2010+).

## 6. Separación de causas (contrafactuales)

- **Regla v3 aplicada a los percentiles de eslabón de v2** (mismos datos v2, sin FONDEO): al 2026-12-18 daría estado global **SANO** (44.2%) y luz **AMARILLA** (v2 real: SANO 78.1% / VERDE). Conteos desde 2021: ROJA: 173, AMARILLA: 101, VERDE: 37. Es decir, solo cambiar la regla de global/semáforo ya lleva de VERDE (SANO) a AMARILLA (SANO), sin pasar por ROJA.
- **Regla v2 (ranking extra del global y del mínimo del semáforo) aplicada a los datos de v3**: con los 5 eslabones deja 0 semanas con lectura al 2026-12-18 (la ventana mínima de 130 no se completa con los datos desde 2021); con los 4 eslabones clásicos, 0 semanas. Por eso v3 usa el mínimo directo: permite leer con 41 semanas válidas y es más transparente; T-08 resuelto (2026-12-21): se mantiene la regla v3.
- **Calibración desde 2021 vs 2010:** los percentiles de eslabón de v3 son sistemáticamente más bajos (FUENTE 14.8% vs 44.2%; CONDUCTOS 19.7% vs 45.0%; BANCOS 63.5% vs 89.6%; MERCADOS 51.8% vs 82.3%) porque el denominador histórico de v3 es 2021-2026. La sensibilidad muestra que ventana/agregación mueven severidad y eslabón débil, pero la luz ROJA se mantiene.
- **Datos corregidos:** TOTLL/NFCI/China/rates/RRP cambian los valores de entrada de v2 vs v3; las correlaciones de indicadores (sección 5) miden cuánto pesa esa corrección.

## 7. Conclusión y pendientes

- Todas las diferencias observadas tienen causa identificada: corte/lag, vintage/revisión, calibración 2021, FONDEO nuevo o regla global/semáforo.
- v2 queda como línea base y no se toca. No se reemplaza hasta que el usuario acepte estas diferencias.
- Decidido (2026-12-21, T-08 resuelto): se mantiene la simplificación de v3 del global/semáforo (mínimo directo de percentiles de eslabón) frente al ranking extra de v2; está cuantificada en los contrafactuales.
- Próximo paso: informe-clase; auditoría, cobertura, `DEUDA.md` y `REGLAS.md` actualizados.
