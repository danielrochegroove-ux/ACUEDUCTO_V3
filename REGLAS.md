# Reglas y supuestos de ACUEDUCTO v3 — clasificación y falsabilidad

Fecha: 2026-12-21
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
| TGA arriba drena reservas o RRP; WALCL lo compensa | Identidad institucional | Mecánica del balance de la Fed; puede haber otros movimientos que amortigüen. | Revisar episodios de drenaje; se usa como condición de vulnerabilidad, no como causal exacta. |
| IORB es piso; ON RRP colchón; SRP/SRF ventanilla | Hecho institucional | Documentación de la Fed / NY Fed. | Contraste con las tasas y montos oficiales (SOFR/EFFR/IORB/SRP). |
| Point-in-time: fecha y hora de conocimiento + vintage | Hecho del dato / control | Un dato no existe antes de publicarse; FRED puede revisar historia. | Canario de futuro, vintages TOTLL/NFCI/China, valores dorados. |
| Unidades normalizadas por versión (FRED) | Hecho del dato / control | FRED cambió unidades de WRESBAL/WTREGEN y reservas de China. | Test de normalización sin tocar el crudo. |
| Calendarios y lags (COT viernes 15:30 ET; H.4.1 jueves; H.8 viernes; NFCI miércoles; SOFR/EFFR siguiente día hábil) | Hecho verificado | Rutina oficial de publicación y primera aparición en vintages. | Tests con hora exacta antes/después de publicación y excepciones de feriado del COT. |

## 2. Hipótesis de trabajo

| Regla | Justificación | Alternativa | Cómo se falsaría |
|---|---|---|---|
| Orden FUENTE → FONDEO → CONDUCTOS → BANCOS → MERCADOS; China satélite | Money view (Mehrling) y episodios (2019, 2020, 2023): la restricción suele nacer arriba. | Otro orden o pesos | Si en episodios históricos los mercados se adelantan o falla el orden, se documenta y se ajusta el mapa. |
| El peor indicador del eslabón manda | Evita pesos inventados y que un caño roto se esconda. | Promedio de los dos peores | Sensibilidad `agregacion_dos_peores`: cambia eslabón débil (FUENTE ↔ CONDUCTOS) y baja coincidencia de luz histórica al 78%; se mantiene por transparencia. |
| Doble capa: percentil propio → percentil histórico del eslabón | Suaviza la lectura y da contexto histórico; heredado de v2. | Salud directa sin segunda capa | Sensibilidad `salud_directa`: el 18-dic pasa a CRISIS y FONDEO pasa de SANO a CRISIS; es una fragilidad conocida (ver paradoja FONDEO). Se mantiene como convención declarada; T-08 resuelto (2026-12-21): se conserva la regla v3 tras la corrida paralela con v2. |
| El estado global es el peor eslabón (sin promedio ponderado) | Regla anti-escondite. | Promedio ponderado | Se falsaría si un eslabón sano oculta alerta de otro; está prohibido por diseño y testeado. |
| Vulnerabilidad separada del estado | “Cuánto colchón queda” y “cuánto agua hay” son cosas distintas. | Score único | Se falsaría si la separación no aporta; se mantiene y se muestra aparte sin número único. |
| El percentil alto de presión/SRP creciente son vulnerabilidad | La plomería fina se tensa antes de verse en el tanque. | Usar solo estado | Se contrasta en episodios (nov-dic 2026) y en corrida paralela. |

## 3. Convenciones numéricas y su sensibilidad

| Convención | Valor base | Alternativa probada | Cómo se falsaría | Resultado 18-dic-2026 (resumen) |
|---|---|---|---|---|
| Inicio de calibración | 2021-01-01 | Historia previa (v2 ~2010) | Corrida paralela y episodios | Explicado en `DIFERENCIAS_V2_V3.md`: v3 lee más duro que v2; los percentiles de eslabón son sistemáticamente más bajos. |
| Corte semanal | Viernes 16:30 ET | Otro día/hora | Cambio de corte y comparación | Fijado por cadencia oficial (COT 15:30, H.8 16:15, cierres). |
| Mínimo del percentil propio | 78 semanas (1.5 años) | 104 y 130 semanas | Sensibilidad | Con 104 cambia a CRISIS y débil CONDUCTOS; con 130 no hay lectura global al 18-dic (ventana insuficiente). |
| Ventana del eslabón | 260 semanas, mínimo 130 | mínimo 104; ventana 156 | Sensibilidad | Mínimo 104: igual. Ventana 156: CRISIS y débil CONDUCTOS. |
| Cortes de estado | SANO ≥0.40; ATENCIÓN ≥0.25; ESTRÉS ≥0.10 | permisivos 0.35/0.22/0.08; exigentes 0.45/0.28/0.12 | Sensibilidad | Permisivos: igual. Exigentes: FONDEO pasa de SANO a ATENCIÓN. |
| Semáforo | ROJA <0.20 o estrés/crisis; AMARILLA <0.55 o atención/alerta | 0.15/0.45 y 0.25/0.65 | Sensibilidad | La luz ROJA se mantiene en las dos. |
| Global y mínimo calibrado | v3: mínimo directo de percentiles de eslabón | v2: ranking móvil extra (260/130) sobre el mínimo | Corrida paralela/contrafactual en `DIFERENCIAS_V2_V3.md` | La regla v3 sobre datos v2 daría AMARILLA (no VERDE); la regla v2 sobre datos v3 no tendría lectura al 18-dic. **Decidido 2026-12-21: se mantiene v3** (mínimo directo; T-08 resuelto). |
| Agregación del eslabón | peor | dos peores (promedio) | Sensibilidad | Cambia eslabón débil a CONDUCTOS; luz sigue ROJA. |
| Modo de estado del eslabón | percentil histórico | salud directa | Sensibilidad | CRISIS 3.9%; FONDEO CRISIS; luz sigue ROJA. |
| Tendencia | 12 semanas, ±0.10 | otros valores | Prueba de sensibilidad | Convención heredada; no altera estado actual. |
| China satélite | CONTRA <0.25; NEUTRO <0.50 | otros cortes | Sensibilidad | 18-dic: VIENTO_FÁVOR 77% (deteriorando). |
| Vulnerabilidad RRP | agotado <5% del máximo histórico; bajo <20% | otros porcentajes | Revisión de episodios | 18-dic: 0.0% del máximo → agotado. |
| Vulnerabilidad presión | percentil alto ≥0.80 (mín. 52 semanas) | otro percentil | Revisión de episodios | 18-dic: percentil 91% → activa. |
| Ventana SRP | promedio 4 semanas (28 días) | otra ventana | Sensibilidad / episodios | 18-dic: 5,451 M USD vs 9.2 M hace 4s → creciente. |

## 4. Lectura de la sensibilidad (18-dic-2026)

- **Robusto:** la luz **ROJA** se mantiene en todas las variantes que producen
  lectura; el sistema no se vuelve verde cambiando umbrales, ventanas,
  agregación ni el modo de estado.
- **No robusto:** la severidad exacta y el eslabón más débil sí cambian:
  ESTRÉS ↔ CRISIS y FUENTE ↔ CONDUCTOS según ventana/agregación/doble capa.
- **Ventana mínima:** con mínimo del indicador en 130 semanas no hay diagnóstico
  global al 18-dic-2026 (faltaría esperar más); la convención base de 78 semanas
  existe para que quepan dos capas dentro de los 5 años de calibración.
- **Paradoja FONDEO:** los cinco indicadores tienen salud propia baja (peor:
  SRP 3.9%), pero el percentil histórico del eslabón da SANO 44.9% porque en la
  ventana móvil hubo peores saludes (mediana 4.2%, percentil 10 0.3%). No se
  esconde: `salud_directa` muestra que sin la segunda capa FONDEO sería CRISIS.

## 5. Corrida paralela y pendientes de rigor

- Corrida paralela v2 vs v3 hecha (311 semanas comunes, 2021-01-08 a 2026-12-18):
  ver `DIFERENCIAS_V2_V3.md` y `outputs/diferencias_v2_v3_*.csv`. Todas las
  diferencias quedaron atribuidas a corte/lag, vintage/revisión, calibración
  2021, FONDEO nuevo o regla global/semáforo.
- Decidido (2026-12-21): se mantiene la regla global/semáforo de v3 (mínimo directo
  de percentiles de eslabón), sin el ranking móvil extra de v2 (T-08 resuelto).
- Auditoría reproducible y tabla de cobertura implementadas (2026-12-21):
  `python -m acueducto_v3.auditoria` -> 30 controles PASS; salidas en
  `outputs/auditoria.md` y `outputs/cobertura.csv`.
- Validación de la regla de vulnerabilidad en episodios históricos (2019, 2020,
  2023, nov-dic 2026).
- Prueba de sensibilidad formal en cada cambio de convención futura.
