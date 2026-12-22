# ACUEDUCTO v3 — contexto de sesión

Fecha: 2026-12-22 (martes)
Estado: base PIT, panel semanal, diagnóstico, sensibilidad, corrida paralela v2 vs v3,
informe-clase semanal, auditoría reproducible/cobertura, activador fail-closed, web privada
y .bat de Windows listos y probados. **114 tests passed, 5 skipped** y **32 controles PASS** (cobertura 25 filas). Reglas congeladas al **2026-12-22** tras revisión del asesor.
**Correcciones por feedback del asesor aplicadas el 2026-12-22 (tres rondas)** (cambios
sin commitear al cierre de esta sesión): FUENTE con base miércoles consistente; salud
directa del peor indicador por eslabón; **índice y luz global calibrados aparte**
(media de salud de los 5 eslabones, percentil PIT mínimo 52 semanas, frecuencias
objetivo 10/15/25/50; realizadas 18/14/15/52) para corregir la saturación (92% CRISIS,
100% ROJA); COT con dos publicaciones semanales; SLOOS con fecha real; historia con
resultados, episodios (rachas) y ventanas 4s sin solape; SRP con pico diario; glosario
(doble capa como variante, NEUTRO/CONTRA/VIENTO_FAVOR); sin voseo; análisis formal de
transmisión con H.8 (`TLAACBW027SBOG` como contexto, vintages). v2 (`D:\ACUEDUCTO`) quedó **archivado en GitHub**
(solo lectura) y su carpeta local se eliminó; backup completo en
`D:\ACUEDUCTO_V2_BACKUP_2026-12-21.zip`. v3 está subido a GitHub (privado luego público):
`https://github.com/danielrochegroove-ux/ACUEDUCTO_V3`. Web v3 desplegada en Render (el servicio viejo v2 se eliminó):
https://acueducto-v3.onrender.com. Todo cambio en el repo requiere **Manual Deploy** en Render
(se abre con `/?token=...`; el token no se guarda en archivos versionados; el acceso directo
del Escritorio `ACUEDUCTO V3 - Web.url` lo lleva embebido).

## Rutas

- v3 (aquí se trabaja): `/mnt/d/ACUEDUCTO_V3` = `D:\ACUEDUCTO_V3`
- v2 (línea base, NO tocar): `/mnt/d/ACUEDUCTO` = `D:\ACUEDUCTO` (tiene `data/raw` modificado sin commit; no se tocó)
- Contexto de esta sesión: `D:\Desktop\ACUEDUCTO_contexto_2026-12-21.txt` (histórico)
- Documento de diseño: `DISEÑO_V3.md`; investigación Howell: `INVESTIGACION_HOWELL.md`
- Reglas clasificadas: `REGLAS.md`; deuda visible: `DEUDA.md`; diferencias con v2: `DIFERENCIAS_V2_V3.md`
- Análisis de deriva de transmisión: `ANALISIS_TRANSMISION.md`

## Qué hay hecho

- **Datos PIT:** 19 series FRED con todas sus versiones (vintages) + NY Fed SOFR/SRP + CFTC COT.
  Crudos inmutables con metadata y hash SHA-256 en `data/raw/` (versionados en git).
  `.env` con `FRED_API_KEY` está gitignored; el crudo no contiene la llave.
  Series nuevas de FUENTE: `WRBWFRBL` (reservas, nivel del miércoles) y `WDTGAL` (TGA,
  nivel del miércoles); los crudos legacy de `WRESBAL`/`WTREGEN` (promedio semanal) se conservan.
- **Panel semanal:** `src/acueducto_v3/panel.py`; 311 viernes (2021-01-08 a 2026-12-18),
  41 columnas, anclado a viernes, corte viernes 16:30 ET, sin rellenos; incluye `Activos_bancos` y `Transmision_activos` H.8 alineados por fecha como contexto/análisis.
  FUENTE usa base miércoles consistente (`WALCL`, `WDTGAL`, `WRBWFRBL`, `RRPONTSYD` del
  mismo miércoles) y falla si los componentes H.4.1 no comparten fecha/base.
  Incluye FONDEO: SOFR/EFFR/IORB, spreads SOFR-IORB/EFFR-IORB/SOFR-EFFR (nivel y semanal PIT),
  SRP diario/promedio 4s/máximo/fecha de pico y volumen SOFR de contexto.
- **Diagnóstico:** `src/acueducto_v3/metrics/registro.py` (registro único de fórmulas,
  polaridad y si puntúa/contexto) + `src/acueducto_v3/diagnostico.py` + `config/diagnostico.yml`.
  Percentiles propios, peor indicador manda en cada eslabón (salud directa, pieza rota),
  índice global calibrado (media de los 5 eslabones, percentil PIT mínimo 52, frecuencias
  objetivo 10/15/25/50) que define estado global y luz (ROJA=ESTRES/CRISIS, AMARILLA=ATENCION,
  VERDE=SANO), China satélite y bloque de vulnerabilidad separado. Primer global válido:
  2024-09-13 (119 semanas PIT).
- **Sensibilidad:** `src/acueducto_v3/sensibilidad.py`; 12 variantes (incluye `doble_capa`,
  `global_indice_mediana`, `global_min_78/104`); salidas en `outputs/sensibilidad.md` y `.csv`.
- **Corrida paralela v2 vs v3:** `src/acueducto_v3/comparar_v2.py`; lee v2 en solo lectura;
  documento histórico `DIFERENCIAS_V2_V3.md` y CSV en `outputs/` (v2 archivado; sus 5 tests
  se saltan si no hay v2 local).
- **Auditoría reproducible y cobertura:** `src/acueducto_v3/auditoria.py`;
  `python -m acueducto_v3.auditoria` (sin red, fail-closed) da **32 controles PASS**, reconstruye
  panel, diagnóstico e informe, verifica hashes/contratos/doble SOFR/canario, compara exacto
  contra `data/processed` (si existe) y contra `outputs/informe.md/.html`, y genera
  `outputs/auditoria.md` + `outputs/cobertura.csv` (25 filas de cobertura).
- **Informe-clase semanal:** `src/acueducto_v3/report/generador.py` + `src/acueducto_v3/informe.py`;
  textos curados en `config/syllabus.yml` (12 lecciones, repaso espaciado, ejercicios) y
  `config/glosario.yml` (48 términos). Salidas `outputs/informe.md` y `.html` (8 secciones,
  resumen 60s, clase desplegable, foto por eslabón con valor/conocido/percentil/estado,
  vulnerabilidad aparte, historia retrospectiva con “sin diagnóstico”/episodios independientes
  sin precios de destinos por D-04, decisión personal, respuestas ocultas, glosario y cobertura).
  Determinista por corte (sin hora de ejecución).
- **Activador, web y .bat:** `src/acueducto_v3/activar.py` corre la cadena completa
  fail-closed (ingesta -> panel -> diagnóstico -> informe -> auditoría; `--sin-descarga`
  reconstruye sin red). `webapp.py` (solo biblioteca estándar) es la web privada por token
  (`ACUEDUCTO_TOKEN`): `/`, `/informe` y `/actualizar` regeneran en cada apertura, `/ver`
  sirve el HTML sin disparar actualización, `/estado` da JSON; si falla no muestra el
  informe viejo. `render.yaml` deja lista la configuración de Render. El .bat está en
  `scripts\ACTIVAR_ACUEDUCTO_V3.bat` y copiado en
  `D:\Desktop\Accesos ACUEDUCTO V3\ACTIVAR_ACUEDUCTO_V3.bat`.
- **Tests:** `tests/`; comando `python3 -m pytest tests/ -q` desde la raíz (conftest agrega `src`).
  Última corrida: **114 passed, 5 skipped**; las 5 saltadas son la comparación histórica v2 vs v3 (v2 ya no está local).
- **Salidas:** se escriben siempre con LF (`.gitattributes` + escritores), para que Windows y
  WSL produzcan los mismos archivos.

## Comandos habituales (WSL)

```bash
cd /mnt/d/ACUEDUCTO_V3
PYTHONPATH=src python3 -m acueducto_v3.ingest.fred      # descarga vintages FRED
PYTHONPATH=src python3 -m acueducto_v3.ingest.nyfed     # SOFR y SRP (NY Fed)
PYTHONPATH=src python3 -m acueducto_v3.ingest.cftc      # COT CFTC
PYTHONPATH=src python3 -m acueducto_v3.panel            # panel -> data/processed (ignorado)
PYTHONPATH=src python3 -m acueducto_v3.diagnostico      # diagnostico -> data/processed
PYTHONPATH=src python3 -m acueducto_v3.sensibilidad     # outputs/sensibilidad.*
PYTHONPATH=src python3 -m acueducto_v3.comparar_v2      # DIFERENCIAS_V2_V3.md (requiere v2 local)
PYTHONPATH=src python3 -m acueducto_v3.informe          # outputs/informe.md y .html
PYTHONPATH=src python3 -m acueducto_v3.auditoria        # 32 controles + cobertura + informe
PYTHONPATH=src python3 -m acueducto_v3.activar          # cadena completa con descarga
PYTHONPATH=src python3 -m acueducto_v3.activar --sin-descarga  # reconstruye desde crudos
ACUEDUCTO_TOKEN=mi_clave python3 webapp.py             # web privada local (puerto 8000/PORT)
python3 -m pytest tests/ -q
```

## Convenciones y decisiones clave (ver `config/diagnostico.yml` y `REGLAS.md`)

- Calibración desde 2021-01-01; corte semanal viernes 16:30 ET; panel anclado a viernes.
- Percentil propio del indicador: expandente, mínimo 78 semanas.
- Estado del eslabón = **salud directa del peor indicador** (base). Doble capa histórica
  (percentil móvil 260/130) queda como variante de sensibilidad `doble_capa`; contraste FONDEO:
  base CRISIS 3.9% vs doble capa SANO 44.9%.
- Cortes del eslabón: SANO >=0.40; ATENCION >=0.25; ESTRES >=0.10; CRISIS <0.10.
- **Estado/luz global 2026-12-22:** índice = media de salud de los 5 eslabones; percentil PIT
  expandente mínimo 52 semanas; frecuencias objetivo CRISIS 10% / ESTRES 15% / ATENCION 25% /
  SANO 50% (realizadas PIT: 18/14/15/52). Luz: ROJA=ESTRES/CRISIS, AMARILLA=ATENCION, VERDE=SANO.
  El peor indicador se sigue mostrando como pieza rota; sin override por una sola pieza.
  (La regla anterior de mínimo de eslabones quedó reemplazada; T-08 superado.) Tope de luz: no puede haber VERDE si algún eslabón está en CRISIS (config `tope_luz.no_verde_si_eslabon_estado: CRISIS`).
- Tendencia: 12 semanas, ±0.10. China: CONTRA <0.25, NEUTRO <0.50.
- Vulnerabilidad: RRP agotado <5% de su máximo histórico y bajo <20%; presión SOFR-IORB
  percentil >=0.80 (mínimo 52 semanas); TGA sube 4s + reservas bajan 4s; DFF +26s con colchón bajo;
  SRP promedio 4s creciente (se muestra último día y pico diario en las últimas 4 semanas).
- PIT: `known_at` fecha+hora ET, usando `realtime_start` de FRED y regla conservadora; vintages
  para revisiones. NFCI lag 3 días hábiles 08:30; H.4.1 nivel miércoles conocido jueves 16:30;
  H.8 lag 2 días 16:15 + realtime; tasas diarias lag 1 día 16:30; VIX/RRP mismo día 16:30;
  SOFR/EFFR/IORB siguiente día hábil 08:00; SLOOS fecha real de publicación (`realtime_start`)
  14:00 ET; COT: martes→viernes 15:30 (histórico) y desde 2026-12-14 lunes→miércoles y
  miércoles→viernes 15:30; China según catálogo + realtime real (reservas atrasadas: dato de
  junio 2026 conocido 27-jul-2026).
- Trampas tratadas: base temporal única de FUENTE (miércoles); FRED cambió unidades de
  TRESEGCNM052N (2024-10-14) y de WRESBAL/WTREGEN (legacy, 2025-11-13) -> normalización por
  versión sin tocar crudo; COT con dos publicaciones semanales; SRP: filtro `operationType`
  de la URL es no-op, se filtra en código, varias operaciones por día; DTS diario sin vintages
  históricos -> fuera del MVP (D-03).

## Última lectura (18-dic-2026, tres rondas de correcciones 2026-12-22)

- Luz **ROJA**; global **CRISIS 6.5%** (percentil calibrado del índice de media de eslabones);
  eslabón débil **FUENTE** (pieza `FUENTE_transmision`, salud 0.6%).
- Eslabones (salud directa del peor indicador): FUENTE CRISIS 0.6%; FONDEO CRISIS 3.9% (peor
  SRP); CONDUCTOS ATENCION 25.6%; BANCOS ATENCION 27.1%; MERCADOS ESTRES 21.5%; CHINA NEUTRO
  36.1% (deteriorando).
- Datos FUENTE: WALCL 6,749,679; reservas 2,919,473; TGA 924,399; ON RRP 9,871 (mismo miércoles
  2026-12-16); liquidez neta 5,815,409; cambio 4s -33,402; TGA 4s +32,089; reservas 4s -82,317;
  transmisión 0.502.
- Vulnerabilidad: RRP 0.4% del máximo (agotado), TGA subiendo con reservas cayendo, Fed apretando
  (DFF +0.51 pp 26s) con colchón bajo, SRP promedio 4s 5,451.5 M USD vs 9.2 M hace 4s (último día
  1,002 M USD; pico diario en 4s 41,668 M USD el 2026-11-30), presión SOFR-IORB percentil 91%.
- Estado global calibrado: 119 semanas PIT desde 2024-09-13: SANO 62, ATENCION 18, ESTRES 17,
  CRISIS 22. Luz con tope anti-escondite: ROJA 39 / AMARILLA 70 / VERDE 10. Frecuencias objetivo
  10/15/25/50 vs realizadas 18/14/15/52 (tabla por época en outputs/sensibilidad.md).
- Informe: incluye párrafo de prueba de transmisión (razón actual 0.502/salud 0.6% vs activos
  bancarios 0.115/salud 5.5%; correlación 0.919) y frase de resultados históricos (18 semanas,
  mediana -4,666 M USD, 50% negativos); base de todas las diagnosticadas: 115 semanas,
  mediana +7,526 M USD, 47% negativos; racha actual aporta 9/18; frecuencias realizadas
  18.5/14.3/15.1/52.1% vs objetivo 10/15/25/50 en el informe y por época en sensibilidad;
  tope solo CRISIS documentado como deliberado; correlación de transmisión no se usa como prueba).
- Historia (estado CRISIS): 18 semanas con resultado posterior, 5 episodios (rachas), 6 ventanas
  4s sin solape; mediana -4,666 M USD, 50% negativos; 2023-2024: 0 semanas.

## Pendientes (visible en `DEUDA.md`)

- **Feedback del asesor (T-13, 2026-12-22):** aplicado y con tests. Cambios sin commitear;
  falta commit/push y Manual Deploy en Render si se quiere publicar.
- **D-14 (deriva de transmisión):** análisis formal PIT en `ANALISIS_TRANSMISION.md`
  (`src/acueducto_v3/analisis_transmision.py`): actual 0.502/salud 0.6%; alternativa con
  `TLAACBW027SBOG` (H.8, vintages) 0.115/salud 5.5%; correlación 0.919; ambas caen; no se
  cambia producción. La serie H.8 quedó en catálogo/panel/cobertura como contexto.
- **D-04:** precios de cierre para destinos (SPY, QQQ, SMH, BTC, GLD) sigue pendiente de validar fuente.
- **Backlog:** volatilidad realizada DGS10/DGS2, DTWEXBGS, HY OAS (índice ICE en FRED),
  refinanciamiento Tesoro, TGA diario DTS (sin PIT histórico).
- No se tocó `AGENTS.md` global ni el repo v2; el backup v2 se conserva.

## Próximo paso recomendado

1. Revisar y, si se aprueba, commitear/pushear los cambios y hacer Manual Deploy en Render.
2. Usar la web v3 los viernes: `https://acueducto-v3.onrender.com/?token=...` (acceso directo
   en `D:\Desktop\Accesos ACUEDUCTO V3`) o el .bat de escritorio.
3. Validar fuente de cierre para destinos (D-04) o evaluar candidatos del backlog.
