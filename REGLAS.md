# Reglas y supuestos de ACUEDUCTO v3 — clasificación y falsabilidad

Fecha: 2026-12-22
**Estado: reglas congeladas al 2026-12-22 tras revisión del asesor; cambios futuros requieren nueva versión y justificación.**
Objetivo: que ninguna regla quede como caja negra. Cada una se clasifica en:

- **Identidad / hecho:** definición contable o dato oficial verificable.
- **Hipótesis de trabajo:** lectura razonada, no dogma; puede fallar en episodios.
- **Convención:** número o regla elegida por transparencia; tiene alternativa y
  se prueba en sensibilidad.

Los resultados numéricos de sensibilidad se generan con
`PYTHONPATH=src python3 -m acueducto_v3.sensibilidad` y quedan en
`outputs/sensibilidad.md` / `outputs/sensibilidad.csv` (regenerables; no se edita a mano).

## 1. Identidades y hechos verificados

| Regla | Tipo | Justificación | Cómo se falsaría / control |
|---|---|---|---|
| Liquidez neta = WALCL − RRP − TGA | Identidad contable / definición | Son pasivos de la Fed; la definición operativa del sistema. | Test de fórmula en panel (valores dorados 4-dic y 18-dic). |
| Base única de FUENTE: mismo miércoles del H.4.1 | Hecho del dato / control | `WALCL` es nivel del miércoles; `WRESBAL`/`WTREGEN` eran promedios semanales y `RRPONTSYD` es diaria. Mezclarlos invertía signos. Se usan `WALCL`, `WDTGAL`, `WRBWFRBL` y el `RRPONTSYD` del mismo miércoles. | Test `test_panel_fuente_misma_fecha_base` y test fail-closed si los componentes H.4.1 no comparten fecha; feriado de miércoles admite solo el día anterior. |
| TGA arriba drena reservas o RRP; WALCL lo compensa | Identidad institucional | Mecánica del balance de la Fed; puede haber otros movimientos que amortigüen. | Revisar episodios de drenaje; se usa como condición de vulnerabilidad, no como causal exacta. |
| IORB es piso; ON RRP colchón; SRP/SRF ventanilla | Hecho institucional | Documentación de la Fed / NY Fed. | Contraste con las tasas y montos oficiales (SOFR/EFFR/IORB/SRP). |
| Point-in-time: fecha y hora de conocimiento + vintage | Hecho del dato / control | Un dato no existe antes de publicarse; FRED puede revisar historia. | Canario de futuro, vintages TOTLL/NFCI/China, valores dorados. |
| Unidades normalizadas por versión (FRED) | Hecho del dato / control | `TRESEGCNM052N` pasó de USD a millones en 2024-10-14; `WRESBAL`/`WTREGEN` (legacy, promedios semanales) cambiaron en 2025-11-13 y se reemplazaron por `WRBWFRBL`/`WDTGAL` (nivel del miércoles, en millones). | Test de normalización sin tocar el crudo y crudos legacy conservados. |
| Calendarios y lags (COT: martes→viernes 15:30 ET; desde 2026-12-14 lunes→miércoles y miércoles→viernes 15:30 ET; H.4.1 jueves; H.8 viernes; NFCI miércoles; SOFR/EFFR siguiente día hábil; SLOOS fecha real de publicación 14:00 ET) | Hecho verificado | Rutina oficial de publicación y primera aparición en vintages; `realtime_start` de FRED manda cuando publica tarde. | Tests con hora exacta antes/después de publicación, ambas publicaciones COT y SLOOS 2026-11-02 14:00 ET. |
| Los cambios a 4 semanas se miden por fechas (panel semanal) | Hecho del dato / control | El crudo COT puede tener dos publicaciones por semana; el panel tiene una fila por viernes y `diff(4)` son 4 viernes (28 días). | Test `test_panel_cot_cambio_4_semanas_por_fechas` y `test_panel_calendario_anclado_al_cot`. |

## 2. Hipótesis de trabajo

| Regla | Justificación | Alternativa | Cómo se falsaría |
|---|---|---|---|
| Orden FUENTE → FONDEO → CONDUCTOS → BANCOS → MERCADOS; China satélite | Money view (Mehrling) y episodios (2019, 2020, 2023): la restricción suele nacer arriba. | Otro orden o pesos | Si en episodios históricos los mercados se adelantan o falla el orden, se documenta y se ajusta el mapa. |
| El peor indicador del eslabón manda | Evita pesos inventados y que un caño roto se esconda. | Promedio de los dos peores | Sensibilidad `agregacion_dos_peores`: debil=FONDEO, pct 2.9%, coincide luz histórica 75%; se mantiene por transparencia. |
| Estado del eslabón = salud directa del peor indicador (base) | Coherente con “el peor manda”: cada eslabón muestra su pieza rota. | Doble capa histórica: percentil propio → percentil histórico móvil del eslabón (260/130) | Sensibilidad `doble_capa`: cambia los estados de FONDEO, CONDUCTOS, BANCOS y MERCADOS, pero ya no cambia el global/luz (el global es un índice calibrado aparte). |
| Estado global = índice calibrado separado del peor indicador (base desde 2026-12-22) | El mínimo de 19 indicadores saturaba la alarma (92% CRISIS en 2025-26). El índice global mide cuántos eslabones están mal a la vez; el peor indicador se sigue mostrando como “pieza rota”. | Mediana de eslabones; mínimo de eslabones; doble capa; ventanas de calibración 78/104 | Sensibilidad `global_indice_mediana`: al 18-dic da VERDE/SANO (59.4%) y coincide luz histórica 65%; `global_min_78/104` mantienen ROJA/CRISIS; la base (media de eslabones) da CRISIS 6.5%. Se mantiene la media por cobertura de eslabones; revisable. |
| Vulnerabilidad separada del estado | “Cuánto colchón queda” y “cuánto agua hay” son cosas distintas. | Score único | Se falsaría si la separación no aporta; se mantiene y se muestra aparte sin número único. |
| El percentil alto de presión/SRP creciente son vulnerabilidad | La plomería fina se tensa antes de verse en el tanque. | Usar solo estado | Se contrasta en episodios (nov-dic 2026) y en corrida paralela. |

## 3. Convenciones numéricas y su sensibilidad

| Convención | Valor base | Alternativa probada | Cómo se falsaría | Resultado 18-dic-2026 (resumen) |
|---|---|---|---|---|
| Inicio de calibración | 2021-01-01 | Historia previa (v2 ~2010) | Corrida paralela y episodios | Explicado en `DIFERENCIAS_V2_V3.md`: v3 lee más duro que v2; los percentiles de eslabón son sistemáticamente más bajos. |
| Corte semanal | Viernes 16:30 ET | Otro día/hora | Cambio de corte y comparación | Fijado por cadencia oficial (COT 15:30, H.8 16:15, cierres). |
| Mínimo del percentil propio | 78 semanas (1.5 años) | 104 y 130 semanas | Sensibilidad | Con 104/130 la lectura al 18-dic no cambia (ROJA/CRISIS, débil FUENTE); el primer global se corre a 2025-03-14 / 2025-09-12 (93/67 semanas). |
| Ventana del eslabón | 260 semanas, mínimo 130 (solo aplica a la variante `doble_capa`) | mínimo 104; ventana 156 | Sensibilidad | Con doble capa cambian 4 eslabones, pero el global/luz no cambia (índice aparte). |
| Cortes de estado del eslabón | SANO ≥0.40; ATENCIÓN ≥0.25; ESTRÉS ≥0.10 | permisivos 0.35/0.22/0.08; exigentes 0.45/0.28/0.12 | Sensibilidad | Permisivos: igual. Exigentes: cambian CONDUCTOS y BANCOS; global/luz igual. |
| Índice global | Media simple de la salud de los 5 eslabones; percentil PIT expandente, mínimo 52 semanas | mediana de eslabones (`global_indice_mediana`); mínimo 78 / 104 | Sensibilidad | Media: CRISIS 6.5% (ROJA). Mediana: SANO 59.4% (VERDE); mínimos 78/104: CRISIS 6.5%. La media se elige por cubrir el deterioro de más de un eslabón. |
| Frecuencias objetivo global | Definidas antes de probar: CRISIS 10%, ESTRES 15%, ATENCION 25%, SANO 50% | cortes globales fijos 0.10/0.25/0.50 | Sensibilidad / validación | Realizadas en histórico PIT (119 semanas): CRISIS 18%, ESTRES 14%, ATENCION 15%, SANO 52%. El exceso de CRISIS refleja el deterioro del índice en la muestra; no se re-calibró después. |
| Semáforo y tope | ROJA = estado global ESTRES/CRISIS; AMARILLA = ATENCION o global SANO con algún eslabón en CRISIS; VERDE = SANO sin eslabón en CRISIS | antes: override por cualquier eslabón en alerta (saturaba); tope literal CRISIS+ESTRES deja 0 VERDE | Sensibilidad / histórico | En 119 semanas PIT: ROJA 39, AMARILLA 70, VERDE 10. El tope solo para CRISIS conserva alguna semana VERDE y evita esconder una pieza rota. |
| Global anterior (mínimo de eslabones) | Reemplazado por índice calibrado (2026-12-22) | v2: ranking móvil extra (260/130) | Corrida paralela/contrafactual en `DIFERENCIAS_V2_V3.md` | El mínimo directo daba 157/170 semanas CRISIS y 100% ROJA; el índice calibrado da 22/119 CRISIS y 39/119 ROJA. |
| Agregación del eslabón | peor | dos peores (promedio) | Sensibilidad | 18-dic: débil FONDEO, pct 2.9%, cambian FUENTE y MERCADOS; luz sigue ROJA. |
| Modo de estado del eslabón | salud directa (base) | doble capa histórica (`doble_capa`) | Sensibilidad | Base: FONDEO CRISIS 3.9%; doble capa: FONDEO SANO 44.9% y otros 3 eslabones cambian; global/luz no cambian (6.5%, ROJA). |
| Tendencia | 12 semanas, ±0.10 | otros valores | Prueba de sensibilidad | Convención heredada; no altera estado actual. |
| China satélite | CONTRA <0.25; NEUTRO <0.50 | otros cortes | Sensibilidad | 18-dic: NEUTRO 36.1% (deteriorando); reservas con dato atrasado (2026-06-01). |
| Vulnerabilidad RRP | agotado <5% del máximo histórico; bajo <20% | otros porcentajes | Revisión de episodios | 18-dic: 0.4% del máximo → agotado. |
| Vulnerabilidad presión | percentil alto ≥0.80 (mín. 52 semanas) | otro percentil | Revisión de episodios | 18-dic: percentil 91% → activa. |
| Ventana SRP | promedio 4 semanas (28 días) | otra ventana | Sensibilidad / episodios | 18-dic: 5,451 M USD vs 9.2 M hace 4s → creciente; último día 1,002 M USD; pico diario en las últimas 4 semanas 41,668 M USD el 2026-11-30 (fin de mes). |
| Historia retrospectiva | semanas con el mismo estado global y 4 semanas posteriores; episodios = rachas consecutivas; ventanas 4s = bloques sin solape | “sin diagnóstico” si la época no tiene diagnóstico válido | Conteo de rachas y ventanas no solapadas | 18-dic (estado CRISIS): 18 semanas con resultado posterior, 5 episodios (rachas), 6 ventanas 4s sin solape; mediana -4,666 M USD, 50% negativos; 2023-2024 sin casos. |

## 4. Lectura de la sensibilidad (18-dic-2026)

- **Base:** luz **ROJA**, estado global **CRISIS 6.5%** (percentil calibrado del
  índice de media de eslabones), eslabón débil FUENTE. En 119 semanas PIT:
  SANO 62, ATENCION 18, ESTRES 17, CRISIS 22. Luz con tope (no VERDE si algún eslabón
  en CRISIS): ROJA 39 / AMARILLA 70 / VERDE 10. El problema de saturación (92% CRISIS /
  100% ROJA) quedó resuelto; el tope literal CRISIS+ESTRES daría 0 VERDE, por eso se usa CRISIS.
- **Robusto entre variantes de eslabones:** cambiar cortes de eslabón, doble
  capa o ventanas no cambia el global/luz. **No es robusto a la definición del
  índice global:** con la mediana de eslabones (`global_indice_mediana`) el
  18-dic da estado SANO y luz AMARILLA por el tope (59.4%) y la luz histórica coincide ~66%; con la media (base) da ROJA/CRISIS 6.5%. Se eligió media por cubrir el deterioro simultáneo
  de varios eslabones; queda declarado como decisión sensible y revisable.
- **Ventanas de calibración:** mínimo 52, 78 o 104 semanas dan el mismo corte
  actual (ROJA/CRISIS 6.5%); cambian el inicio del histórico (119/93/67 semanas).
- **Frecuencias objetivo:** definidas antes de probar 10/15/25/50; realizadas PIT
  18/14/15/52. El exceso de CRISIS refleja el deterioro del índice en la muestra;
  no se re-calibró después de verlo.
- **Contraste FONDEO (doble capa):** la base da FONDEO CRISIS 3.9%; la doble capa
  habría dado SANO 44.9% (en la ventana móvil hubo peores saludes: mediana 4.2%,
  percentil 10 0.3%). Queda documentado en `doble_capa` y en
  `outputs/sensibilidad.md`.

## 5. Corrida paralela y pendientes de rigor

- Corrida paralela v2 vs v3 hecha (311 semanas comunes, 2021-01-08 a 2026-12-18):
  ver `DIFERENCIAS_V2_V3.md` y `outputs/diferencias_v2_v3_*.csv`. Documento
  histórico: la regla global/semáforo de v3 cambió el 2026-12-22 por el índice
  calibrado; T-08 queda superado por esta decisión de diseño.
- Auditoría reproducible y tabla de cobertura implementadas (2026-12-21;
  actualizadas 2026-12-22): `python -m acueducto_v3.auditoria` -> **32 controles
  PASS**; cobertura de **25 filas** (incluye TLAACBW027SBOG H.8 como contexto; panel 41 columnas);
  salidas en `outputs/auditoria.md` y `outputs/cobertura.csv`.
- Feedback del asesor (2026-12-22, tres rondas): primera ronda (FUENTE base
  miércoles, salud directa, COT, SLOOS, historia, semáforo, SRP, China, voseo);
  segunda ronda (calibración del índice/luz global, tabla histórica con episodios
  y ventanas, texto condicional, pico diario SRP, glosario NEUTRO, análisis
  formal de transmisión). Ver `DEUDA.md` T-13 y `ANALISIS_TRANSMISION.md`.
- Transmisión: la correlación entre la razón actual y la alternativa (activos bancarios)
  no se usa como prueba (series con tendencia correlacionan solas); ambas dan percentil
  bajo (0.6% y 5.5%), así que no se confirma artefacto de deriva; ver `ANALISIS_TRANSMISION.md`.
- **Congelamiento 2026-12-22:** las convenciones quedan fijas; las lecturas semana a semana
  se guardan sin modificar y servirán de prueba hacia adelante.
- Validación de la regla de vulnerabilidad en episodios históricos (2019, 2020,
  2023, nov-dic 2026).
- Prueba de sensibilidad formal en cada cambio de convención futura.
