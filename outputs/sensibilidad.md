# Sensibilidad del diagnóstico — ACUEDUCTO v3

Generado: datos al corte 2026-12-18 (sin marca de ejecución)
Comando reproducible: `PYTHONPATH=src python3 -m acueducto_v3.sensibilidad`

Prueba de robustez de las convenciones (umbrales, ventanas, agregación, índice global y doble capa).
No modifica el diagnóstico de producción; solo mide si la lectura cambia fácil.

## Lectura base al último corte

- Fecha de corte: 2026-12-18
- Luz: **ROJA** | Estado global: **CRISIS** (6.5%) | Eslabón más débil: **FUENTE**
- Primer viernes con diagnóstico global válido: 2024-09-13 (119 semanas válidas)
- Frecuencias objetivo global (definidas antes de probar): CRISIS 10%, ESTRES 15%, ATENCION 25%, SANO 50%. Realizadas en el histórico PIT: CRISIS 18%, ESTRES 14%, ATENCION 15%, SANO 52%.

## Frecuencias globales por época (control de calibración)

| epoca | n_semanas | CRISIS | ESTRES | ATENCION | SANO |
|---|---|---|---|---|---|
| 2021-2022 | 0 | sin diagnostico | sin diagnostico | sin diagnostico | sin diagnostico |
| 2023-2024 | 16 | 0.0% | 6.2% | 0.0% | 93.8% |
| 2025-2026 | 103 | 21.4% | 15.5% | 17.5% | 45.6% |
| Total | 119 | 18.5% | 14.3% | 15.1% | 52.1% |
| Objetivo (pre-fijado) | - | 10.0% | 15.0% | 25.0% | 50.0% |

Las frecuencias objetivo se fijaron antes de probar (CRISIS 10%, ESTRES 15%, ATENCION 25%, SANO 50%);
las realizadas son el resultado PIT efectivo y no se re-calibraron después.

## Tabla de variantes

| variante | descripcion | indicador_min | estado_min | estado_ventana | agregacion | modo_estado | indice_global | min_global | primer_global | n_global | luz_ultimo | estado_ultimo | pct_global_ultimo | debil_ultimo | sin_lectura_ultimo | cambia_lectura_ultimo | links_cambiados_ultimo | coincide_luz_pct | coincide_estado_pct | cambios_luz_ultimas13 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| base | Convenciones oficiales actuales | 78 | 130 | 260 | peor | salud_directa | media_eslabones | 52 | 2024-09-13 | 119 | ROJA | CRISIS | 6.5% | FUENTE | no | no |  | 100% | 100% | 0 |
| indicador_104 | Percentil propio del indicador con mínimo 2 años (104 semanas) | 104 | 130 | 260 | peor | salud_directa | media_eslabones | 52 | 2025-03-14 | 93 | ROJA | CRISIS | 6.9% | FUENTE | no | no |  | 98% | 92% | 0 |
| indicador_130 | Percentil propio del indicador con mínimo 2.5 años (130 semanas) | 130 | 130 | 260 | peor | salud_directa | media_eslabones | 52 | 2025-09-12 | 67 | ROJA | CRISIS | 8.5% | FUENTE | no | no |  | 100% | 93% | 0 |
| doble_capa_min_104 | Doble capa histórica con mínimo 2 años (104 semanas válidas) en el eslabón | 78 | 104 | 260 | peor | percentil_historico | media_eslabones | 52 | 2024-09-13 | 119 | ROJA | CRISIS | 6.5% | FUENTE | no | sí | FONDEO, CONDUCTOS, BANCOS, MERCADOS | 64% | 100% | 0 |
| doble_capa_ventana_156 | Doble capa histórica sobre ventana móvil de 3 años (156 semanas) | 78 | 130 | 156 | peor | percentil_historico | media_eslabones | 52 | 2024-09-13 | 119 | ROJA | CRISIS | 6.5% | CONDUCTOS | no | sí | FONDEO, CONDUCTOS, BANCOS, MERCADOS | 63% | 100% | 0 |
| cortes_permisivos | Cortes de estado más laxos: SANO>=0.35, ATENCION>=0.22, ESTRES>=0.08 | 78 | 130 | 260 | peor | salud_directa | media_eslabones | 52 | 2024-09-13 | 119 | ROJA | CRISIS | 6.5% | FUENTE | no | no |  | 94% | 100% | 0 |
| cortes_exigentes | Cortes de estado más estrictos: SANO>=0.45, ATENCION>=0.28, ESTRES>=0.12 | 78 | 130 | 260 | peor | salud_directa | media_eslabones | 52 | 2024-09-13 | 119 | ROJA | CRISIS | 6.5% | FUENTE | no | sí | CONDUCTOS, BANCOS | 95% | 100% | 0 |
| global_indice_mediana | Índice global = mediana de salud de los 5 eslabones (base: media) | 78 | 130 | 260 | peor | salud_directa | mediana_eslabones | 52 | 2024-09-13 | 119 | AMARILLA | SANO | 59.4% | FUENTE | no | sí |  | 76% | 53% | 5 |
| global_min_78 | Percentil calibrado del índice global con mínimo 78 semanas (base: 52) | 78 | 130 | 260 | peor | salud_directa | media_eslabones | 78 | 2025-03-14 | 93 | ROJA | CRISIS | 6.5% | FUENTE | no | no |  | 100% | 100% | 0 |
| global_min_104 | Percentil calibrado del índice global con mínimo 104 semanas (base: 52) | 78 | 130 | 260 | peor | salud_directa | media_eslabones | 104 | 2025-09-12 | 67 | ROJA | CRISIS | 6.5% | FUENTE | no | no |  | 100% | 100% | 0 |
| agregacion_dos_peores | El eslabón usa el promedio de sus dos peores indicadores (en vez del peor) | 78 | 130 | 260 | dos_peores | salud_directa | media_eslabones | 52 | 2024-09-13 | 119 | ROJA | CRISIS | 2.9% | FONDEO | no | sí | FUENTE, MERCADOS | 80% | 71% | 0 |
| doble_capa | Doble capa histórica (convención anterior): salud del peor indicador + percentil histórico móvil del eslabón | 78 | 130 | 260 | peor | percentil_historico | media_eslabones | 52 | 2024-09-13 | 119 | ROJA | CRISIS | 6.5% | FUENTE | no | sí | FONDEO, CONDUCTOS, BANCOS, MERCADOS | 62% | 100% | 0 |

## Conclusiones de robustez

Variantes que **cambian** la lectura al 2026-12-18 (luz, estado global, eslabón débil o algún eslabón): `doble_capa_min_104`, `doble_capa_ventana_156`, `cortes_exigentes`, `global_indice_mediana`, `agregacion_dos_peores`, `doble_capa`.
- `doble_capa_min_104`: luz ROJA / global CRISIS (6.5%) / débil FUENTE [cambia: FONDEO, CONDUCTOS, BANCOS, MERCADOS; coincide luz histórica 64%].
- `doble_capa_ventana_156`: luz ROJA / global CRISIS (6.5%) / débil CONDUCTOS [cambia: FONDEO, CONDUCTOS, BANCOS, MERCADOS; coincide luz histórica 63%].
- `cortes_exigentes`: luz ROJA / global CRISIS (6.5%) / débil FUENTE [cambia: CONDUCTOS, BANCOS; coincide luz histórica 95%].
- `global_indice_mediana`: luz AMARILLA / global SANO (59.4%) / débil FUENTE [cambia: cambia luz/global/debil; coincide luz histórica 76%].
- `agregacion_dos_peores`: luz ROJA / global CRISIS (2.9%) / débil FONDEO [cambia: FUENTE, MERCADOS; coincide luz histórica 80%].
- `doble_capa`: luz ROJA / global CRISIS (6.5%) / débil FUENTE [cambia: FONDEO, CONDUCTOS, BANCOS, MERCADOS; coincide luz histórica 62%].

## Paradoja FONDEO (doble capa de percentiles, variante histórica)

Al 2026-12-18, la salud propia de los indicadores de FONDEO es baja (el peor es `FONDEO_srp_prom_4s` con salud 3.9%). Con la regla base (salud directa) el eslabón queda en 3.9% (CRISIS); con la doble capa histórica habría quedado en 44.9% (SANO). Motivo: en la ventana móvil hubo peores saludes (mediana histórica del peor: 4.2%; percentil 10: 0.3%).

| codigo | nombre | valor | salud_propia |
|---|---|---|---|
| FONDEO_sofr_iorb_prom | Presión SOFR-IORB (promedio semanal) | 1.40 | 0.09 |
| FONDEO_sofr_iorb_max | Presión SOFR-IORB (máximo semanal) | 5.00 | 0.09 |
| FONDEO_effr_iorb_prom | Presión EFFR-IORB (promedio semanal) | -1.00 | 0.08 |
| FONDEO_effr_iorb_max | Presión EFFR-IORB (máximo semanal) | -1.00 | 0.09 |
| FONDEO_srp_prom_4s | Uso del SRP/SRF (promedio 4 semanas) | 5451.47 | 0.04 |

La variante `doble_capa` mantiene la convención anterior documentada para comparar; la base usa la salud directa del peor indicador (coherente con “el peor manda”).
