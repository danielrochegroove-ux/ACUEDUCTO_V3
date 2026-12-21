# Sensibilidad del diagnóstico — ACUEDUCTO v3

Generado: datos al corte 2026-12-18 (sin marca de ejecución)
Comando reproducible: `PYTHONPATH=src python3 -m acueducto_v3.sensibilidad`

Prueba de robustez de las convenciones (umbrales, ventanas, agregación y doble capa).
No modifica el diagnóstico de producción; solo mide si la lectura cambia fácil.

## Lectura base al último corte

- Fecha de corte: 2026-12-18
- Luz: **ROJA** | Estado global: **ESTRES** (14.8%) | Eslabón más débil: **FUENTE**
- Primer viernes con diagnóstico global válido: 2026-03-13 (41 semanas válidas)

## Tabla de variantes

| variante | descripcion | indicador_min | estado_min | estado_ventana | agregacion | modo_estado | primer_global | n_global | luz_ultimo | estado_ultimo | pct_global_ultimo | debil_ultimo | sin_lectura_ultimo | cambia_lectura_ultimo | links_cambiados_ultimo | coincide_luz_pct | coincide_estado_pct | cambios_luz_ultimas13 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| base | Convenciones oficiales actuales | 78 | 130 | 260 | peor | percentil_historico | 2026-03-13 | 41 | ROJA | ESTRES | 14.8% | FUENTE | no | no |  | 100% | 100% | 0 |
| indicador_104 | Percentil propio del indicador con mínimo 2 años (104 semanas) | 104 | 130 | 260 | peor | percentil_historico | 2026-09-11 | 15 | ROJA | CRISIS | 8.2% | CONDUCTOS | no | sí | CONDUCTOS | 93% | 73% | 0 |
| indicador_130 | Percentil propio del indicador con mínimo 2.5 años (130 semanas) | 130 | 130 | 260 | peor | percentil_historico | - | 0 | - | - | - | - | sí | no | CONDUCTOS, BANCOS | - | - | 0 |
| estado_min_104 | Percentil del eslabón con mínimo 2 años (104 semanas válidas) | 78 | 104 | 260 | peor | percentil_historico | 2025-09-12 | 67 | ROJA | ESTRES | 14.8% | FUENTE | no | no |  | 100% | 100% | 0 |
| ventana_estado_156 | Percentil del eslabón sobre ventana móvil de 3 años (156 semanas) | 78 | 130 | 156 | peor | percentil_historico | 2026-03-13 | 41 | ROJA | CRISIS | 1.3% | CONDUCTOS | no | sí | CONDUCTOS | 93% | 73% | 0 |
| cortes_permisivos | Cortes de estado más laxos: SANO>=0.35, ATENCION>=0.22, ESTRES>=0.08 | 78 | 130 | 260 | peor | percentil_historico | 2026-03-13 | 41 | ROJA | ESTRES | 14.8% | FUENTE | no | no |  | 93% | 83% | 1 |
| cortes_exigentes | Cortes de estado más estrictos: SANO>=0.45, ATENCION>=0.28, ESTRES>=0.12 | 78 | 130 | 260 | peor | percentil_historico | 2026-03-13 | 41 | ROJA | ESTRES | 14.8% | FUENTE | no | sí | FONDEO | 93% | 88% | 0 |
| semaforo_permisivo | Semáforo más permisivo: roja si mínimo <0.15; amarilla si <0.45 | 78 | 130 | 260 | peor | percentil_historico | 2026-03-13 | 41 | ROJA | ESTRES | 14.8% | FUENTE | no | no |  | 95% | 100% | 0 |
| semaforo_exigente | Semáforo más estricto: roja si mínimo <0.25; amarilla si <0.65 | 78 | 130 | 260 | peor | percentil_historico | 2026-03-13 | 41 | ROJA | ESTRES | 14.8% | FUENTE | no | no |  | 98% | 100% | 0 |
| agregacion_dos_peores | El eslabón usa el promedio de sus dos peores indicadores (en vez del peor) | 78 | 130 | 260 | dos_peores | percentil_historico | 2026-03-13 | 41 | ROJA | ESTRES | 18.3% | CONDUCTOS | no | sí | FUENTE, MERCADOS | 78% | 41% | 0 |
| salud_directa | Sin segunda capa: el estado del eslabón usa directo la salud del peor indicador | 78 | 130 | 260 | peor | salud_directa | 2023-09-22 | 170 | ROJA | CRISIS | 3.9% | FUENTE | no | sí | FUENTE, FONDEO, CONDUCTOS, BANCOS, MERCADOS | 73% | 37% | 0 |

## Conclusiones de robustez

Variantes que **cambian** la lectura al 2026-12-18 (luz, estado global, eslabón débil o algún eslabón): `indicador_104`, `ventana_estado_156`, `cortes_exigentes`, `agregacion_dos_peores`, `salud_directa`.
Variantes **sin lectura** al 2026-12-18 por ventana insuficiente: `indicador_130`.
- `indicador_104`: luz ROJA / global CRISIS (8.2%) / débil CONDUCTOS [cambia: CONDUCTOS; coincide luz histórica 93%].
- `ventana_estado_156`: luz ROJA / global CRISIS (1.3%) / débil CONDUCTOS [cambia: CONDUCTOS; coincide luz histórica 93%].
- `cortes_exigentes`: luz ROJA / global ESTRES (14.8%) / débil FUENTE [cambia: FONDEO; coincide luz histórica 93%].
- `agregacion_dos_peores`: luz ROJA / global ESTRES (18.3%) / débil CONDUCTOS [cambia: FUENTE, MERCADOS; coincide luz histórica 78%].
- `salud_directa`: luz ROJA / global CRISIS (3.9%) / débil FUENTE [cambia: FUENTE, FONDEO, CONDUCTOS, BANCOS, MERCADOS; coincide luz histórica 73%].

## Paradoja FONDEO (doble capa de percentiles)

Al 2026-12-18, la salud propia de los indicadores de FONDEO es baja (el peor es `FONDEO_srp_prom_4s` con salud 3.9%), pero el percentil histórico del eslabón es 44.9% (SANO). Motivo: en la ventana móvil hubo peores saludes (mediana histórica del peor: 4.2%; percentil 10: 0.3%).

| codigo | nombre | valor | salud_propia |
|---|---|---|---|
| FONDEO_sofr_iorb_prom | Presión SOFR-IORB (promedio semanal) | 1.40 | 0.09 |
| FONDEO_sofr_iorb_max | Presión SOFR-IORB (máximo semanal) | 5.00 | 0.09 |
| FONDEO_effr_iorb_prom | Presión EFFR-IORB (promedio semanal) | -1.00 | 0.08 |
| FONDEO_effr_iorb_max | Presión EFFR-IORB (máximo semanal) | -1.00 | 0.09 |
| FONDEO_srp_prom_4s | Uso del SRP/SRF (promedio 4 semanas) | 5451.47 | 0.04 |

La variante `salud_directa` muestra qué pasaría si se usara la salud del peor indicador sin la segunda capa. Es una convención distinta, no un error de cálculo.
