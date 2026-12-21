# DEUDA.md — registro visible de límites, parches y pendientes (ACUEDUCTO v3)

Fecha de apertura: 2026-12-21
Regla: la deuda se anota aquí el mismo día en que se acepta. Revisión semanal.
Si la deuda crece dos semanas seguidas, se frena el desarrollo y se limpia.

## Límites declarados (lo que v3 no mide o no reconstruye)

| # | Tema | Límite / decisión | Fuente del límite | Estado |
|---|---|---|---|---|
| D-01 | MOVE (ICE BofA) | Excluido: índice propietario, no está en FRED. No se usa Yahoo ^MOVE. Proxy candidato: volatilidad realizada con DGS10/DGS2. | Criterio fijo 2026-12-20 | Declarado en cobertura |
| D-02 | Haircuts / multiplicador del colateral EE.UU. | No hay serie pública gratuita completa; no se mide directo. Se usan proxies oficiales (SOFR−IORB, SRP, ON RRP). | Investigación Howell / BIS | Declarado en cobertura |
| D-03 | TGA diario (DTS del Tesoro) | Fuera del MVP: la API Fiscal Data no conserva vintages históricos verificables point-in-time. Se usa WTREGEN semanal con vintages. | Verificado 2026-12-21 | Backlog |
| D-04 | Precios de cierre para destinos (SPY, QQQ, SMH, BTC, GLD) | Fuera del MVP: Yahoo no es fuente oficial ni PIT verificable (puede dar intradía). Se validará fuente de cierre antes de usar. | D-X / contexto | Pendiente |
| D-05 | Historia de calibración | MVP calibra desde 2021-01-01 (~5 años). No cubre 2019/2020 en percentiles; quedan como casos de estudio. | Decisión 2026-12-21 | Declarado en cobertura |
| D-06 | Candidatos gratuitos | SOFR−EFFR y volumen SOFR ya están implementados como contexto (no puntúan). Pendientes de evaluación con regla de admisión: volatilidad realizada (DGS10/DGS2), DTWEXBGS, HY OAS (índice ICE en FRED), refinanciamiento Tesoro. | Sección 7 del diseño | Backlog (2 ya como contexto) |
| D-07 | SRP/SRF | El filtro `operationType` del endpoint de NY Fed es no-op; se filtra en código. Varias operaciones por día (mañana/tarde); el método cambió con el tiempo. Se agregan las operaciones "Repo". | Verificado 2026-12-21 | Implementado en ingesta + tests (2026-12-21) |
| D-08 | Informe-clase y web | Diagnóstico, sensibilidad, corrida paralela y auditoría ya implementados (2026-12-21); faltan informe-clase y web/.bat de activación. | Plan de etapas | Pendiente informe/web |
| D-09 | Fechas atípicas del COT (CFTC) | La CFTC suele observar los martes, pero en semanas de feriado/retraso publica fechas lunes o miércoles (p. ej. 2026-12-14 y 2026-12-16 comparten publicación del viernes 2026-12-18 a las 15:30 ET). Contrato: solo días hábiles, únicas y crecientes; `known_at` = viernes siguiente 15:30 ET; si dos observaciones comparten `known_at`, se usa la de fecha de observación más reciente. | Verificado 2026-12-21 | Aceptado y documentado en tests |
| D-10 | Cambios de unidades en FRED | `WRESBAL` y `WTREGEN` estaban en miles de millones y FRED las pasó a millones el 2025-11-13; `TRESEGCNM052N` estaba en USD y pasó a millones el 2024-10-14. El crudo se conserva tal cual; al construir versiones se normaliza a las unidades actuales del catálogo según `realtime_start` (`normalizacion_unidades`). | Verificado con vintages 2026-12-21 | Implementado + tests de contrato |
| D-11 | Diferencia de lectura con v2 por calibración desde 2021 | v3 calibra toda la historia desde 2021-01-01; v2 tenía historia desde ~2010. Los percentiles de eslabones con memoria más larga pueden leer distinto (índice 18-dic-2026: v3 ROJA/ESTRES vs v2 VERDE/SANO). No es error: es la convención de calibración declarada y quedó explicada en `DIFERENCIAS_V2_V3.md`. | Decisión 2026-12-21 | Documentado en `DIFERENCIAS_V2_V3.md` (2026-12-21) |
| D-12 | Secreto local `.env` | `FRED_API_KEY` vive en `.env` (gitignored). El montaje DrvFS de Windows no permite restringir permisos (`chmod 600` no persiste: sigue 777). Los crudos, CSV y git no contienen la llave (verificado por auditoría/tests). | Mantener `.env` fuera de git; no copiar la llave a crudos/scripts; rotar la llave si se comparte el equipo. | Aceptado (2026-12-21) |

## Deuda técnica abierta

| # | Tema | Descripción | Mitigación | Estado |
|---|---|---|---|---|
| T-01 | Refresco de crudos | Cómo se agregan snapshots nuevos sin modificar los anteriores. | Implementado en `raw.guardar_snapshot`: snapshot con marca UTC y hash; si el contenido es idéntico al último se reutiliza y si cambia se crea uno nuevo; nunca se edita un crudo. Sin poda de snapshots viejos. | Implementado (2026-12-21) |
| T-02 | Calendario de feriados | Regla de días hábiles simple (fines de semana); los feriados se apoyan en la fecha realtime de FRED (se toma la más conservadora). | Doble verificación con valores dorados y casos de feriado. | Aceptado por ahora |
| T-03 | Vintages FRED | Se descargan todas las versiones (una consulta por serie) y se elige por conocido (fecha+hora). Verificar en tests que no hay fuga. | Canario de futuro + valores dorados + normalización de unidades. | Resuelto para todas las series FRED (2026-12-21) |
| T-04 | Panel semanal PIT | Construido el panel piloto: 311 viernes (2021-01-08 a 2026-12-18), 38 columnas, anclado al COT, as-of joins con vintages, derivados de FONDEO (spreads y SRP). | Tests de calendario, golden, canario y coincidencia con as-of. | Implementado (MVP datos, 2026-12-21) |
| T-05 | Diagnóstico y vulnerabilidad | Registro único de métricas, percentiles propios, peor indicador manda, estado global = peor eslabón, semáforo anti-escondite y bloque de vulnerabilidad separado. Convenciones en `config/diagnostico.yml` (indicador mínimo 78 semanas; eslabón 130 de 260; cortes 0.40/0.25/0.10). | Tests de coherencia, dorado 18-dic-2026, canario de futuro y vulnerabilidad sintética/real. | Implementado (2026-12-21; 84 tests verdes) |
| T-06 | Sensibilidad del diagnóstico | 11 variantes de umbrales, ventanas, agregación y modo de estado (incluida `salud_directa`); resultados en `outputs/sensibilidad.md/.csv`; reglas clasificadas con alternativa y falsación en `REGLAS.md`. | Script reproducible `python -m acueducto_v3.sensibilidad` + tests golden. | Implementado (2026-12-21). Hallazgo: luz ROJA robusta; severidad (ESTRÉS↔CRISIS) y eslabón débil (FUENTE↔CONDUCTOS) sensibles a ventana/agregación; paradoja FONDEO documentada |
| T-07 | Corrida paralela v2 vs v3 | Comparadas 311 semanas comunes (2021-01-08 a 2026-12-18) contra v2 en solo lectura. Diferencias de panel explicadas (TOTLL/NFCI/rates/RRP con lookahead o vintage en v2, China/BIS con lag fijo, unidades normalizadas) y de diagnóstico (calibración 2021, FONDEO, regla global/semáforo). | `DIFERENCIAS_V2_V3.md`, CSV en `outputs/`, tests `test_comparar_v2.py`, réplica exacta de luz v2. | Implementado (2026-12-21); v2 no se toca |
| T-08 | Confirmar regla global/semáforo v3 | v3 usa mínimo directo de percentiles de eslabón; v2 aplicaba un ranking móvil extra (260/130). El contrafactual muestra que la regla v3 sobre datos v2 daría AMARILLA (no VERDE) y que la regla v2 sobre datos v3 no tendría lectura al 18-dic (0 semanas válidas). | Decisión del usuario (confía en el criterio): **se mantiene la regla v3** (mínimo directo, más transparente y cauto), sin ranking móvil extra; documentado en `DIFERENCIAS_V2_V3.md` sección 6 y `REGLAS.md`. | Resuelto (2026-12-21) |
| T-10 | Actualización semanal y valores dorados | Tests y documentos generados fijan el corte 2026-12-18 (fechas/valores dorados). Al refrescar datos hay que regenerar y actualizar los golden; los documentos generados no llevan hora de ejecución (deterministas por corte). | Procedimiento: ingesta (fred/nyfed/cftc) -> panel -> diagnostico -> sensibilidad -> comparar_v2 -> auditoria -> pytest; actualizar fechas/valores dorados (buscar `2026-12-18`/`2026-12-04` en tests) manteniendo los valores históricos como referencia. | Documentado (2026-12-21) |
| T-09 | Auditoría reproducible y cobertura | 30 controles PASS: crudos+hash sin api_key, contrato de vintages, doble verificación SOFR (1487 fechas, 0 diferencia), canario de futuro, contratos de panel/diagnóstico, comparación exacta contra `data/processed` y cobertura de 24 filas. Salidas en `outputs/auditoria.md` y `outputs/cobertura.csv`; comando `python -m acueducto_v3.auditoria` (sin red, fail-closed). | Tests `test_auditoria.py` (incluye detección de procesado distinto con comparación exacta). | Implementado (2026-12-21; 84 tests verdes) |

## Cómo se actualiza

- Cada límite, parche o pendiente nuevo se agrega con fecha y motivo.
- Cuando un pendiente se resuelve, se marca resuelto con fecha y evidencia (test o
  ruta del crudo), sin borrar la historia.
