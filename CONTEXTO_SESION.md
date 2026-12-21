# ACUEDUCTO v3 — contexto de sesión

Fecha: 2026-12-21 (lunes)
Estado: base PIT, panel semanal, diagnóstico, sensibilidad, corrida paralela v2 vs v3,
informe-clase semanal, auditoría reproducible/cobertura, activador fail-closed, web privada
y .bat de Windows listos y probados. **104 tests passed, 5 skipped** y **31 controles PASS**. Commits:
`48d1e45` base + tag `v3-base-2026-12-21`, `9fb203d` decisión T-08, `0a69273` auditoría,
`ba77de2` correcciones de revisión, `684a56e` informe-clase + auditoría, `e299ffc` contexto,
`dd2e093` activador + web + .bat, `7ab1838` contexto, `b0f3469` crudos/dorados nuevos y
salidas LF, `be5d0de` RRP `<0.1%`, `bc7f18d` contexto. v2 (`D:\ACUEDUCTO`) quedó **archivado en GitHub**
(solo lectura) y su carpeta local se eliminó; backup completo en
`D:\ACUEDUCTO_V2_BACKUP_2026-12-21.zip`. v3 está subido a GitHub (privado luego público):
`https://github.com/danielrochegroove-ux/ACUEDUCTO_V3`. Web v3 desplegada en Render (el servicio viejo v2 se eliminó):
https://acueducto-v3.onrender.com. Cambio reciente en `webapp.py` (2026-12-21): toda
apertura de `/`, `/informe` o `/actualizar` regenera; requiere **Manual Deploy** en Render
(se abre con `/?token=...`; el token no se guarda en archivos versionados; el acceso directo
del Escritorio `ACUEDUCTO V3 - Web.url` lo lleva embebido).

## Rutas

- v3 (aquí se trabaja): `/mnt/d/ACUEDUCTO_V3` = `D:\ACUEDUCTO_V3`
- v2 (línea base, NO tocar): `/mnt/d/ACUEDUCTO` = `D:\ACUEDUCTO` (tiene `data/raw` modificado sin commit; no se tocó)
- Contexto de esta sesión: `D:\Desktop\ACUEDUCTO_contexto_2026-12-21.txt`
- Contexto anterior (se conserva): `D:\Desktop\ACUEDUCTO_contexto_2026-12-20.txt`
- Documento de diseño: `DISEÑO_V3.md`; investigación Howell: `INVESTIGACION_HOWELL.md`
- Reglas clasificadas: `REGLAS.md`; deuda visible: `DEUDA.md`; diferencias con v2: `DIFERENCIAS_V2_V3.md`

## Qué hay hecho

- **Datos PIT:** 19 series FRED con todas sus versiones (vintages) + NY Fed SOFR/SRP + CFTC COT.
  Crudos inmutables con metadata y hash SHA-256 en `data/raw/` (versionados en git).
  `.env` con `FRED_API_KEY` está gitignored; el crudo no contiene la llave.
- **Panel semanal:** `src/acueducto_v3/panel.py`; 311 viernes (2021-01-08 a 2026-12-18),
  38 columnas, anclado al COT, corte viernes 16:30 ET, sin rellenos.
  Incluye FONDEO: SOFR/EFFR/IORB, spreads SOFR-IORB/EFFR-IORB/SOFR-EFFR (nivel y semanal PIT),
  SRP diario/promedio 4s/máximo y volumen SOFR de contexto.
- **Diagnóstico:** `src/acueducto_v3/metrics/registro.py` (registro único de fórmulas,
  polaridad y si puntúa/contexto) + `src/acueducto_v3/diagnostico.py` + `config/diagnostico.yml`.
  Percentiles propios, peor indicador manda, percentil histórico del eslabón, global = peor eslabón,
  semáforo anti-escondite, China satélite y bloque de vulnerabilidad separado.
- **Sensibilidad:** `src/acueducto_v3/sensibilidad.py`; 11 variantes; salidas en
  `outputs/sensibilidad.md` y `.csv` (versionadas). Resumen: luz ROJA robusta; severidad y
  eslabón débil sensibles a ventana/agregación; paradoja FONDEO documentada; mínimo indicador 130
  no da lectura al 18-dic (base usa 78).
- **Corrida paralela v2 vs v3:** `src/acueducto_v3/comparar_v2.py`; lee v2 en solo lectura;
  genera `DIFERENCIAS_V2_V3.md` y CSV en `outputs/` (versionados).
- **Auditoría reproducible y cobertura:** `src/acueducto_v3/auditoria.py`;
  `python -m acueducto_v3.auditoria` (sin red, fail-closed) da **31 controles PASS**, reconstruye
  panel, diagnóstico e informe, verifica hashes/contratos/doble SOFR/canario, compara exacto
  contra `data/processed` (si existe) y contra `outputs/informe.md/.html`, y genera
  `outputs/auditoria.md` + `outputs/cobertura.csv` (24 filas de cobertura).
- **Informe-clase semanal:** `src/acueducto_v3/report/generador.py` + `src/acueducto_v3/informe.py`;
  textos curados en `config/syllabus.yml` (12 lecciones, repaso espaciado, ejercicios) y
  `config/glosario.yml` (44 términos). Salidas `outputs/informe.md` y `.html` (8 secciones,
  resumen 60s, clase desplegable, foto por eslabón con valor/conocido/percentil/estado,
  vulnerabilidad aparte, historia retrospectiva sin precios de destinos por D-04, decisión
  personal, respuestas ocultas, glosario y cobertura). Determinista por corte (sin hora de
  ejecución).
- **Activador, web y .bat:** `src/acueducto_v3/activar.py` corre la cadena completa
  fail-closed (ingesta -> panel -> diagnóstico -> informe -> auditoría; `--sin-descarga`
  reconstruye sin red). `webapp.py` (solo biblioteca estándar) es la web privada por token
  (`ACUEDUCTO_TOKEN`): `/`, `/informe` y `/actualizar` regeneran en cada apertura (el
  acceso directo del celular vuelve a generar cada vez que se toca), `/ver` sirve el HTML
  sin disparar actualización, `/estado` da JSON; al terminar muestra el informe sin
  cambiar la dirección del navegador y si falla no muestra el informe viejo. `render.yaml` deja
  lista la configuración de Render (faltan cuenta/repo para desplegar). El .bat está en
  `scripts\ACTIVAR_ACUEDUCTO_V3.bat` y copiado en
  `D:\Desktop\Accesos ACUEDUCTO V3\ACTIVAR_ACUEDUCTO_V3.bat` (doble clic actualiza y abre).
- **Activación real 2026-12-21 16:11 UTC:** bajó crudos nuevos (EFFR, SOFR, VIXCLS, SOFR/SRP
  NY Fed) sin tocar los viejos; el corte 2026-12-18 ahora usa VIX 17.39 (cierre del 18-dic,
  conocido 16:30 ET) en vez de 20.38. Dorados actualizados; el cobertura RRP se muestra
  como `<0.1%` cuando es positivo y muy bajo. Las salidas se escriben siempre con LF
  (`.gitattributes` + escritores), para que Windows y WSL produzcan los mismos archivos.
- **Tests:** `tests/`; comando `python3 -m pytest tests/ -q` desde la raíz (conftest agrega `src`).
  Última corrida: **104 passed, 5 skipped** (~37 s); las 5 saltadas son la comparación histórica v2 vs v3 (v2 ya no está local).

## Comandos habituales (WSL)

```bash
cd /mnt/d/ACUEDUCTO_V3
PYTHONPATH=src python3 -m acueducto_v3.ingest.fred      # descarga vintages FRED
PYTHONPATH=src python3 -m acueducto_v3.ingest.nyfed     # SOFR y SRP (NY Fed)
PYTHONPATH=src python3 -m acueducto_v3.ingest.cftc      # COT CFTC
PYTHONPATH=src python3 -m acueducto_v3.panel            # panel -> data/processed (ignorado)
PYTHONPATH=src python3 -m acueducto_v3.diagnostico      # diagnostico -> data/processed
PYTHONPATH=src python3 -m acueducto_v3.sensibilidad     # outputs/sensibilidad.*
PYTHONPATH=src python3 -m acueducto_v3.comparar_v2      # DIFERENCIAS_V2_V3.md
PYTHONPATH=src python3 -m acueducto_v3.informe          # outputs/informe.md y .html
PYTHONPATH=src python3 -m acueducto_v3.auditoria        # 31 controles + cobertura + informe
PYTHONPATH=src python3 -m acueducto_v3.activar          # cadena completa con descarga
PYTHONPATH=src python3 -m acueducto_v3.activar --sin-descarga  # reconstruye desde crudos
ACUEDUCTO_TOKEN=mi_clave python3 webapp.py             # web privada local (puerto 8000/PORT)
python3 -m pytest tests/ -q
```

## Convenciones y decisiones clave (ver `config/diagnostico.yml` y `REGLAS.md`)

- Calibración desde 2021-01-01; corte semanal viernes 16:30 ET.
- Percentil propio del indicador: expandente, mínimo 78 semanas (convención para que quepan
  dos capas dentro de 5 años de historia).
- Percentil del eslabón: peor indicador; ventana móvil 260 semanas, mínimo 130 válidas.
- Cortes: SANO >=0.40; ATENCION >=0.25; ESTRES >=0.10; CRISIS <0.10.
- Semáforo anti-escondite: ROJA si mínimo <0.20 o global ESTRES/CRISIS; AMARILLA si mínimo
  <0.55, global ATENCION o algún eslabón en ATENCION o peor; VERDE resto.
- Global v3 = mínimo directo de percentiles de eslabón (sin ranking móvil extra como v2).
  **Decidido 2026-12-21 (T-08 resuelto): se mantiene la regla v3.**
- Tendencia: 12 semanas, ±0.10. China: CONTRA <0.25, NEUTRO <0.50.
- Vulnerabilidad: RRP agotado <5% de su máximo histórico y bajo <20%; presión SOFR-IORB
  percentil >=0.80 (mínimo 52 semanas); TGA sube 4s + reservas bajan 4s; DFF +26s con colchón bajo;
  SRP promedio 4s creciente.
- PIT: `known_at` fecha+hora ET, usando `realtime_start` de FRED y regla conservadora; vintages
  para revisiones. NFCI lag 3 días hábiles 08:30; H.4.1 lag 1 día 16:30; H.8 lag 2 días 16:15
  + realtime; tasas diarias lag 1 día 16:30; VIX/RRP mismo día 16:30; SOFR/EFFR/IORB siguiente
  día hábil 08:00; SLOOS 45 días; China según catálogo + realtime real.
- Trampas tratadas: FRED cambió unidades de WRESBAL/WTREGEN (2025-11-13) y TRESEGCNM052N
  (2024-10-14) -> normalización por versión sin tocar crudo; COT con fechas lunes/miércoles
  (feriados/retrasos); SRP: filtro `operationType` de la URL es no-op, se filtra en código,
  varias operaciones por día; DTS diario sin vintages históricos -> fuera del MVP (D-03).

## Última lectura (18-dic-2026, base)

- Luz **ROJA**; global **ESTRÉS 15%**; eslabón débil **FUENTE** (ESTRÉS 15%, peor
  `FUENTE_transmision` por al 0.039 de salud propia).
- FUENTE ESTRÉS; FONDEO SANO 45% (deteriorando; peor SRP); CONDUCTOS ESTRÉS 20% (peor
  `CONDUCTOS_fed_26s`); BANCOS SANO 64% (mejorando); MERCADOS SANO 52%; CHINA VIENTO_FÁVOR 77%
  (deteriorando).
- Vulnerabilidad: RRP 0.0% de su máximo (agotado), Fed apretando (+0.51 pp DFF 26s) con colchón
  bajo, SRP promedio 4s 5,451.5 M USD vs 9.2 M hace 4s y presión SOFR-IORB percentil 91%.
- Primer viernes con diagnóstico global válido: 2026-03-13 (41 semanas válidas; fail-closed).
- Diferencia con v2 (18-dic): v2 VERDE/SANO 78.1% vs v3 ROJA/ESTRÉS 14.8%. Explicado en
  `DIFERENCIAS_V2_V3.md`: v2 tenía lookahead en TOTLL/NFCI/tasas/China (revisado), calibra desde
  2010 y usa ranking móvil extra en global/semáforo. `WALCL` y COT idénticos 311/311.

## Pendientes (visible en `DEUDA.md`)

- **T-08 (resuelto 2026-12-21):** se mantiene la regla global/semáforo de v3 (mínimo directo de
  percentiles de eslabón), sin el ranking móvil extra de v2. Contrafactual documentado en
  `DIFERENCIAS_V2_V3.md`: regla v3 sobre datos v2 daría AMARILLA (no VERDE); regla v2 sobre
  datos v3 no tendría lectura al 18-dic.
- **Auditoría reproducible y cobertura:** hecha (2026-12-21): 31 controles PASS (incluye
  reconstrucción y comparación exacta del informe) y cobertura de 24 filas en
  `outputs/auditoria.md` y `outputs/cobertura.csv`.
- **Informe-clase:** hecho (2026-12-21, commit `684a56e`): 8 secciones, resumen 60s, repaso
  espaciado, concepto nuevo 12 semanas, foto por eslabón con valor/conocido/percentil/estado,
  vulnerabilidad aparte, historia retrospectiva con n/mediana/%/épocas (sin precios de destinos
  por D-04), glosario y mini-ejercicio con respuestas ocultas; textos curados (sin IA); tests de
  ausencia de recomendaciones compra/venta y fail-closed.
- **Activador, web y .bat:** hechos (2026-12-21, commit `dd2e093`): cadena fail-closed,
  web privada stdlib con token y .bat de escritorio. Web v3 desplegada en Render y probada
  (generó el informe completo); el servicio v2 ya se eliminó de Render. El repo v3 está en
  GitHub y v2 quedó archivado.
- La sección de historia con precios de destinos sigue pendiente de validar fuente de cierre (D-04).
- Candidatos en backlog: volatilidad realizada DGS10/DGS2, DTWEXBGS, HY OAS (índice ICE en FRED),
  refinanciamiento Tesoro, TGA diario DTS (sin PIT histórico).
- No se tocó `AGENTS.md` global; al retomar se puede invocar:
  “ubícate en `D:\Desktop\ACUEDUCTO_contexto_2026-12-21.txt`”.

## Próximo paso recomendado

Usar la web v3 los viernes: `https://acueducto-v3.onrender.com/?token=...` (acceso directo
en `D:\Desktop\Accesos ACUEDUCTO V3`) o el .bat de escritorio. Después, validar fuente de
cierre para destinos (D-04) o evaluar candidatos del backlog.
El backup v2 (`D:\ACUEDUCTO_V2_BACKUP_2026-12-21.zip`) se puede borrar cuando se confirme
que no hace falta; el repo v2 de GitHub queda archivado como solo lectura.
