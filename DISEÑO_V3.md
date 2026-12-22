# ACUEDUCTO v3 — Documento de diseño

**Fecha:** 2026-12-20 (actualizado 2026-12-22; reglas congeladas al 2026-12-22 tras revisión del asesor)
**Estado:** núcleo implementado (datos PIT, panel, diagnóstico, sensibilidad, corrida paralela, informe-clase, auditoría, web privada y .bat de activación). Correcciones 2026-12-22 (tres rondas): FUENTE base miércoles, salud directa del peor indicador, índice/luz global calibrado aparte (frecuencias objetivo 10/15/25/50), COT con dos publicaciones, SLOOS fecha real, historia con resultados/episodios/ventanas, SRP con pico diario, glosario, sin voseo y análisis formal de transmisión con H.8. Pendiente: validar fuente de cierre para destinos (D-04) y candidatos del backlog.
**Carpeta:** `D:\ACUEDUCTO_V3` (ACUEDUCTO v2 en `D:\ACUEDUCTO` queda intacto como línea base).

---

## 1. Propósito

Dar una **lectura robusta, verificable y pedagógica del estado actual del sistema
financiero**, con foco en la plomería de liquidez (EE.UU. como núcleo, China y el
entorno global como satélites).

Lo que el sistema **sí** hace:
- medir hechos con fuente, fecha de observación y fecha de conocimiento;
- diagnosticar el estado por eslabones y la vulnerabilidad del sistema;
- mostrar la cobertura, los límites y lo que no se sabe;
- dar contexto histórico honesto (sin predicción).

Lo que el sistema **no** hace:
- no recomienda comprar ni vender activos;
- no emite señales de trading;
- no predice movimientos de corto plazo;
- no usa noticias, narrativas, sentimiento ni scores ponderados;
- no rellena datos faltantes ni usa información del futuro.

La decisión de qué hacer con el portafolio es personal y queda fuera del sistema.

---

## 2. Principios de diseño

1. **Un número, una fuente, una fórmula, una fecha.** Todo dato del informe se
   puede rastrear hasta el archivo crudo y la fecha en que el mercado lo conocía.
   Solo fuentes oficiales y gratuitas: nada propietario/de pago; lo no medible
   gratis se declara como límite de cobertura.
2. **Point-in-time estricto.** Cada serie tiene `observation_date`, `release_date`
   y `known_at` (fecha y hora de publicación). Nada se usa antes de conocerse.
3. **Sin rellenos sintéticos.** Prohibido interpolar, promediar hacia adelante
   salvo forward-fill explícito del último dato conocido (que debe quedar marcado),
   o inventar fechas. Si falta un dato: se dice.
4. **Fail-closed.** Si falta un dato crítico, está viejo o no pasa una validación,
   el proceso se detiene y avisa. Nunca sigue con datos viejos como si nada.
5. **Sin número mágico.** Cada indicador se lee por su percentil dentro de su
   propia historia; el peor indicador del eslabón manda. Sin pesos, sin scores
   compuestos, sin umbrales arbitrarios.
6. **Medición, diagnóstico y decisión separados.** El sistema mide y diagnostica;
   no decide por el usuario.
7. **El error no se esconde.** Regla anti-escondite: si un eslabón está en atención
   o peor, la lectura global no puede decir "sano".
8. **Auditable y reproducible.** Un comando reconstruye el resultado desde los
   crudos y demuestra que no hay fuga de datos futuros.

---

## 3. Lecciones de los prototipos anteriores

### 3.1 PHI + Cazador (v1)
Aciertos que se conservan:
- COT como dato real de posicionamiento institucional;
- frecuencia semanal como punto de equilibrio;
- validar con walk-forward, no solapamiento y bootstrap;
- PHI como contexto, nunca como filtro de señales.

Errores que no se repiten:
- score compuesto con pesos (30/25/25/20) y umbrales elegidos a mano;
- `interpolate(method="time")` que filtraba información futura (lookahead);
- fechas de observación mezcladas (COT vs FRED);
- textos que confundían tendencia temporal con composición por capas;
- señales de compra/venta como núcleo del sistema. Cazador queda en archivo.

Referencias de archivo: `D:\ACUEDUCTO\archivo\README_cazador_v2.md`,
`auditoria_phi_cazador_2026-09-04.md`, `RESPUESTA_AUDITORIA.md`,
`CONTRATO_DATOS_CAZADOR_PHI.md`.

### 3.2 ACUEDUCTO (v2)
Aciertos que se conservan:
- panel semanal point-in-time anclado al calendario COT;
- percentiles contra la propia historia y regla del peor indicador;
- eslabones separados y semáforo con regla anti-escondite;
- verificación cruzada y tests automatizados.

Huecos que v3 cubre desde el diseño:
- faltaba la **presión diaria de fondeo** (SOFR−IORB, EFFR−IORB, uso del SRP,
  colchón ON RRP, drenaje diario del TGA);
- faltaba separar explícitamente **estado** (cuánta agua hay) de **vulnerabilidad**
  (cuánto colchón queda y qué tan expuesto está el sistema a un golpe);
- el informe mezclaba en algunos textos el estado con la tendencia.

---

## 4. Arquitectura en tres capas

```
D:\ACUEDUCTO_V3
├── config/          catálogo único de fuentes, unidades, frecuencias, lags
├── data/
│   ├── raw/         crudos inmutables + metadata de descarga (fuente, hora)
│   └── processed/   panel point-in-time y diagnósticos derivados
├── src/acueducto_v3/
│   ├── ingest/      un adaptador por fuente oficial
│   ├── contracts/   validaciones de esquema y fechas por serie
│   ├── panel/       construcción del panel PIT (as-of joins)
│   ├── metrics/     registro único de métricas (fórmula, polaridad, ventana)
│   ├── diagnosis/   estados, semáforo, vulnerabilidad
│   ├── history/     historia condicional por estado y épocas
│   ├── report/      informe HTML/MD en criollo, con fuentes y glosario
│   └── audit/       verificación, cobertura, canario de futuro
├── outputs/         informes y reportes de auditoría
├── tests/           unitarios, contratos, PIT, regresión
└── run.py           orquestador único fail-closed
```

### Capa 1 — HECHOS
Ingesta de fuentes oficiales. El crudo se guarda tal como se publica, con
metadata: `source`, `url`, `retrieved_at`, `observation_date`, `release_date`,
`known_at`, `units`, `frequency`, `hash`. Nada se modifica en el crudo.

### Capa 2 — DIAGNÓSTICO
Cada métrica se declara una sola vez en el registro con:
- código, nombre en criollo, descripción;
- fuente y transformación exacta;
- polaridad (`alto_malo` / `bajo_malo`);
- frecuencia de actualización y lag de publicación;
- ventana mínima de calibración;
- si puntúa o si es solo contexto/vulnerabilidad.

El estado de cada eslabón = peor indicador (por percentil de salud). El estado
global = peor eslabón (regla anti-escondite). No hay promedio ponderado.

### Capa 3 — LECTURA
Informe con hechos, diagnóstico, cobertura, fuentes, glosario y contexto
histórico con tamaño de muestra y por épocas. Sin predicciones, sin consejos de
compra/venta y sin narrativas.

---

## 5. Mapa de eslabones

```
FUENTE (tanque)
   → FONDEO (plomería fina / presión overnight)
      → CONDUCTOS (tasas y crédito)
         → BANCOS (crédito bancario)
            → MERCADOS (condiciones financieras y posicionamiento)
               → DESTINOS (contexto de activos, sin señal)

SATÉLITE: CHINA (crédito, reservas, yuan, inmobiliario) + candidato DÓLAR AMPLIO
```

### 5.1 FUENTE — el tanque
Qué mide: cuánta agua hay y cómo se mueve el nivel. Todo del mismo miércoles del H.4.1:
- `WALCL` balance total de la Fed (nivel del miércoles);
- `WRBWFRBL` reservas bancarias (nivel del miércoles);
- `WDTGAL` / TGA cuenta del Tesoro (nivel del miércoles);
- `RRPONTSYD` ON RRP de ese mismo miércoles (colchón);
- derivados: liquidez neta = WALCL − RRP − TGA; transmisión = WRBWFRBL / liquidez;
  cambios 4s de liquidez, TGA y reservas; el panel falla si los componentes H.4.1
  no comparten fecha/base (en feriado de miércoles sin ON RRP admite solo el día
  anterior y lo declara). `WRESBAL`/`WTREGEN` (promedios semanales) quedaron legacy.

### 5.2 FONDEO — la plomería fina (nuevo, ciudadano de primera clase)
Qué mide: si conseguir efectivo overnight es fácil o caro, y cuánto colchón queda.
- `SOFR` tasa repo sec overnight (FRED / NY Fed);
- `EFFR` tasa efectiva de fondos federales (FRED);
- `IORB` interés pagado por reservas (FRED);
- derivados: **SOFR − IORB** y **EFFR − IORB** en pb (promedio semanal y máximo
  semanal point-in-time);
- derivado visible: **SOFR − EFFR** (alerta de repo tenso según Howell; se deriva
  de los dos spreads anteriores);
- uso del **SRP/SRF** (operaciones de repo de pie del NY Fed): monto tomado,
  promedio 4 semanas y máximo;
- colchón **ON RRP**: nivel y distancia a cero, marcado como *vulnerabilidad*,
  no como puntaje lineal;
- candidato a evaluar (aporte Howell): **volatilidad realizada de Treasuries**
  calculada con DGS10/DGS2 (proxy oficial de MOVE; MOVE de ICE es propietario y
  no está en FRED);
- contexto: **volumen de SOFR** (NY Fed API; no puntaje por tendencia secular);
- cambios de TGA y reservas como flujo (ya existen en FUENTE; aquí se usan para
  explicar la presión);
- nota de límite: los haircuts/multiplicador del colateral de EE.UU. no tienen
  serie pública gratuita completa; se usan proxies y se declara el límite.

### 5.3 CONDUCTOS — tasas y crédito
- dirección de la Fed (DFF cambio 26s);
- curva 10y-2y;
- spread de crédito BAA10Y;
- candidato a evaluar: HY OAS (BAMLH0A0HYM2) y volatilidad realizada de Treasuries
  como canal de colateral/volatilidad.

### 5.4 BANCOS — crédito bancario
- TOTLL préstamos totales;
- TLAACBW027SBOG activos totales de bancos comerciales (H.8, contexto/análisis; no puntúa);
- Transmision_activos = reservas / activos bancarios, alineada al mismo miércoles (contexto; no puntúa);
- correlación reservas-préstamos 52s;
- desincronización 8s;
- SLOOS (DRTSCILM).

### 5.5 MERCADOS — condiciones y posicionamiento
- NFCI y su velocidad 8s;
- VIX;
- COT (posicionamiento Leveraged Funds / Asset Managers, S&P 500);
- candidato a evaluar: HY OAS (si no redundante).

### 5.6 SATÉLITE
- China: crédito (% PIB), reservas internacionales, yuan, precios inmobiliarios;
- candidato a evaluar: dólar amplio (DTWEXBGS). Solo entra si pasa la regla de
  admisión de la sección 7.
- contexto lento (candidato a capa aparte, no puntaje): pared de refinanciamiento
  del Tesoro / emisión / déficit (fuente oficial Tesoro).

---

## 6. Reglas de estado, semáforo y vulnerabilidad

### 6.1 Estados por eslabón
Percentil de salud de cada indicador contra su propia historia; **el peor
indicador del eslabón manda directamente (salud directa, base desde 2026-12-22)**.
Sin segunda capa en producción; la doble capa histórica (percentil móvil del
peor indicador, 260/130) queda como variante de sensibilidad `doble_capa`.

Cortes de estado del eslabón (percentil de salud):
- `>= 0.40` SANO
- `>= 0.25` ATENCION
- `>= 0.10` ESTRES
- `< 0.10` CRISIS

### 6.2 Estado y luz global (calibrados aparte del peor indicador)
Para evitar la saturación del mínimo de 19 indicadores (92% CRISIS / 100% ROJA),
el estado global usa un índice propio:
- `indice_global =` promedio simple de la salud de los 5 eslabones (base);
  alternativa de sensibilidad: mediana;
- `pct_global =` percentil PIT expandente del índice (mínimo 52 semanas);
- frecuencias objetivo definidas antes de probar: CRISIS 10%, ESTRES 15%,
  ATENCION 25%, SANO 50% (cortes 0.10/0.25/0.50);
- luz derivada del estado global: ROJA = ESTRES/CRISIS, AMARILLA = ATENCION,
  VERDE = SANO; tope anti-escondite: no VERDE si algún eslabón está en CRISIS
  (solo CRISIS, no ESTRES, deliberado; en 119 semanas PIT: ROJA 39 / AMARILLA 70 / VERDE 10);
- el peor indicador/eslabón y las piezas rotas se siguen mostrando aparte; ya no
  hay override por una sola pieza. Frecuencias realizadas PIT al 18-dic:
  CRISIS 18%, ESTRES 14%, ATENCION 15%, SANO 52%.

### 6.3 Vulnerabilidad (separada del estado)
Se muestra aparte, sin convertirse en score:
- colchón ON RRP cerca de cero / agotado;
- drenaje fuerte de TGA con reservas cayendo;
- Fed apretando (dirección de tasas) mientras el colchón es bajo;
- uso creciente del SRP o presión SOFR−IORB en el percentil alto de su historia.

La lectura debe decir: "estado X; vulnerabilidades Y" — nunca un único número
que mezcle ambas.

---

## 7. Regla de admisión de fuentes y datos candidatos

Cualquier serie nueva debe cumplir:
1. Razón económica clara y un lugar definido en el mapa.
2. Fuente oficial, gratuita, estable y con publicación point-in-time verificable.
3. No ser redundante con lo que ya está.
4. Mejorar el diagnóstico en episodios históricos sin agregar falsos positivos
   (documentado en reporte de admisión). Si no pasa, se archiva.

**Criterio fijo (2026-12-20): solo fuentes oficiales y gratuitas.**
No se compra ni se usa data propietaria o de pago (ni terminales, ni índices
licenciados sin acceso libre). Si un concepto útil no tiene fuente oficial
gratuita y point-in-time, se hace una de tres cosas: (a) reemplazarlo por un
proxy oficial gratuito, (b) declararlo como límite de cobertura, o (c) archivarlo.
En particular:
- **MOVE (ICE BofA): excluido** (propietario, no está en FRED). No se usa Yahoo
  ^MOVE para el sistema. Proxy opcional: volatilidad realizada de Treasuries con
  DGS10/DGS2 (FRED), solo si pasa la regla de admisión.
- **Haircuts / multiplicador del colateral EE.UU.: excluido como medición
  directa** (no hay serie pública gratuita completa). Queda como límite declarado;
  se usan proxies oficiales ya previstos (SOFR−IORB, SRP, ON RRP, etc.).

Candidatos a evaluar (solo gratuitos y oficiales, sin compromiso de inclusión):
- **Volatilidad realizada de Treasuries** (proxy oficial gratuito con FRED
  DGS10/DGS2) — canal de colateral/volatilidad (aporte Howell).
- **SOFR − EFFR** como lectura derivada de FONDEO (ya disponibles SOFR/EFFR).
- **Volumen de SOFR** (NY Fed API) como contexto, no puntaje.
- **Dólar amplio (DTWEXBGS)** — canal global del dólar (FRED, verificado).
- **HY OAS (BAMLH0A0HYM2)** — estrés de crédito de menor calidad (FRED,
  verificado).
- **Contexto lento de refinanciamiento** (Tesoro) — capa de contexto, no estado.
No se proponen global M2 ni índices de sentimiento (más ruido que señal).
Todos los candidatos pasan por: fuente oficial/gratuita, PIT verificable, no
redundancia y mejora histórica sin falsos positivos. Ver `INVESTIGACION_HOWELL.md`.

---

## 8. Reglas point-in-time y contratos de datos

### 8.1 Fechas
Cada serie declara:
- `observation_date`: cuándo ocurrió el dato;
- `release_date`: cuándo lo publicó la fuente;
- `known_at`: fecha y hora en que el mercado puede usarlo.

Reglas de lag (fijadas en el catálogo):
- COT (CFTC): histórico martes→viernes 15:30 ET; desde 2026-12-14 dos
  publicaciones: lunes→miércoles y miércoles→viernes 15:30 ET; el panel semanal
  sigue anclado a viernes;
- H.4.1 (WALCL, WRBWFRBL, WDTGAL): observación miércoles, publicación jueves
  16:30 ET; se usan con base del mismo miércoles junto con el ON RRP de ese día;
- H.8 (TOTLL y TLAACBW027SBOG): observación miércoles, publicación viernes;
  validar que la observación sea miércoles y que no se use antes de publicarse;
- SLOOS: trimestral; se usa la fecha real de publicación de FRED (`realtime_start`)
  a las 14:00 ET, sin lag fijo de 45 días;
- SOFR/EFFR: dato del día se publica al día siguiente hábil ~8:00 AM ET;
- IORB: tasa administrada; usar con lag conservador de 1 día hábil;
- SRP/SRF: resultados publicados tras cada operación; usar solo lo conocido al
  cierre del viernes y guardar crudo con hora de descarga;
- TGA diario (DTS): publicación al día siguiente hábil; usar con lag;
- NFCI: semanal; VIX/DGS/BAA: cierre diario; usar solo cierres, no intradía;
- China: mensual/trimestral con lag del catálogo.

### 8.2 Contratos mínimos por serie
- tipo de dato, unidades y conversión (documentada);
- día de observación esperado (p. ej. TOTLL miércoles; H.4.1 miércoles);
- rango plausible y chequeo de valores absurdos;
- sin fechas futuras ni fechas imposibles;
- cobertura mínima y reporte de última observación;
- hash del crudo y fecha de descarga.

### 8.3 Calibración
- Indicadores nuevos de fondeo: calibrar desde **2021** (disponibilidad de
  IORB/SRP), sin empalmar series viejas ni inventar historia.
- SOFR puede mostrarse como contexto desde 2018, pero el puntaje de eslabón se
  calcula solo en la ventana con datos completos.
- Manejo de series con muchos ceros (SRP): usar promedio 4 semanas; si la
  distribución es degenerada, informar "sin variación histórica" en vez de un
  percentil falso.

---

## 9. Reglas de ingeniería y auditoría

1. **Canario de futuro:** repetir el cálculo con datos futuros agregados; si
   cambia cualquier valor del pasado, el test falla.
2. **Valores dorados:** fechas conocidas con valores verificados (p. ej.
   SOFR 30-nov-2026 = 4.03; 4-dic-2026 = 3.91; TGA/reservas del panel del
   4-dic-2026) como tests de regresión.
3. **Doble verificación:** SOFR contra NY Fed API y FRED; COT contra CFTC;
   precios de cierre contra fuente independiente en fechas de control.
4. **Contratos de datos:** tests que fallen si TOTLL trae fecha no-miércoles, si
   una serie diaria se usa antes de su publicación o si hay unidades cambiadas.
5. **Fail-closed en la cadena:** cualquier paso con error detiene la activación y
   devuelve mensaje claro; nunca se genera informe con datos viejos.
6. **Auditoría reproducible:** un comando reconstruye crudos → panel →
   diagnóstico → informe y compara hashes/salidas.
7. **Cobertura visible:** el informe muestra qué series están disponibles, su
   última fecha de observación y su fecha de conocimiento.

---

## 10. Informe (lectura)

El informe es una **clase semanal pedagógica** (ver sección 17 y el alcance
mínimo). Formato: un solo informe HTML/MD con resumen arriba y clase desplegable.
Contenido mínimo:
- fecha de corte y hora de generación;
- resumen en 60 segundos: luz, estado global, eslabón más débil, qué cambió y
  qué vigilar;
- estado global y luz, con el eslabón más débil y la pieza más débil;
- bloque por eslabón: valor, fecha conocida, percentil histórico, tendencia,
  estado y explicación en criollo;
- bloque de **vulnerabilidad** separado (colchón, drenaje, presión);
- piezas a vigilar y "qué cambiaría la lectura" (condiciones, no predicciones);
- contexto histórico: situaciones parecidas con n, mediana, % negativos y por
  épocas; aclaración explícita de que no es predicción;
- cobertura y calidad de datos (qué falta, qué está viejo); debe declarar
  explícitamente que MOVE no se incluye (propietario) y que haircuts/multiplicador
  del colateral no son medibles gratis (solo proxies);
- glosario y fuentes;
- repaso, concepto nuevo, mini-ejercicio y preguntas para la decisión personal.

Sin recomendaciones de compra/venta, sin noticias ni narrativas.

---

## 11. Criterios de aceptación

Antes de considerar v3 operativo:
- [ ] Catálogo y contratos completos;
- [ ] Ingesta reproducible desde fuentes oficiales;
- [ ] Panel PIT y métricas con tests de contrato y canario de futuro;
- [ ] Valores dorados y doble verificación pasando;
- [ ] Auditoría reproducible sin diferencias no documentadas;
- [ ] Informe generado con cobertura y glosario;
- [ ] Informe pedagógico con resumen 60s, repaso, concepto nuevo, foto del
      sistema, diagnóstico, historia, decisión personal y mini-ejercicio;
- [ ] Todos los términos usados definidos en el glosario; textos curados (no IA);
- [ ] Corrida paralela con ACUEDUCTO v2 con documento de diferencias;
- [ ] Cero datos rellenados o fechas imposibles.

---

## 12. Etapas de construcción

1. Documento de diseño (este archivo).
2. Núcleo de datos: catálogo, crudos, contratos, panel PIT.
3. Métricas y diagnóstico: eslabones + FONDEO + vulnerabilidad.
4. Informe limpio.
5. Auditoría y tests completos.
6. Corrida paralela con ACUEDUCTO v2 y reemplazo solo tras validar.

---

## 13. Decisiones fijadas y pendientes

Fijadas:
- v3 no recomienda comprar ni vender; solo lectura robusta.
- Sin noticias, narrativas ni sentimiento.
- Cazador fuera del núcleo; COT queda como indicador.
- Más allá de EE.UU./China solo si pasa la regla de admisión.
- Formato pedagógico: un solo informe (resumen arriba, clase desplegable),
  mini-ejercicio con respuesta oculta, un concepto nuevo por semana con ciclo
  de 12 semanas y repaso espaciado.
- Top 3 de expertos como marco de lectura (sección 16); no se amplía el alcance
  de datos por ellos.
- Solo fuentes oficiales y gratuitas; no se compra data propietaria. MOVE y
  haircuts/multiplicador del colateral quedan fuera como medición directa
  (MOVE excluido; proxy opcional de volatilidad realizada con DGS10/DGS2 solo si
  pasa admisión; haircuts declarados como límite de cobertura).

Pendientes de confirmar al arrancar la implementación:
1. Nombre y carpeta definitivos (se creó `D:\ACUEDUCTO_V3` para este diseño).
2. Evaluación de candidatos gratuitos/oficiales con la regla de admisión:
   volatilidad realizada de Treasuries (proxy oficial con DGS10/DGS2), SOFR−EFFR,
   volumen SOFR, dólar amplio (DTWEXBGS), HY OAS (BAMLH0A0HYM2) y contexto lento
   de refinanciamiento. MOVE y haircuts directos NO son candidatos (propietario /
   sin fuente pública gratuita).
3. Calibración desde 2021 sin empalmar series viejas.
4. Fuente de precios de cierre para destinos (validar cierre oficial, sin intradía).

---

## 14. Investigación Howell — aportes adoptados como candidatos

Documento completo: `D:\ACUEDUCTO_V3\INVESTIGACION_HOWELL.md` (2026-12-20).

Se toma de Michael J. Howell (CrossBorder Capital):
- el canal de **colateral, haircuts y volatilidad de bonos** (MOVE) como
  mecanismo de contracción de liquidez;
- **SOFR − EFFR** como lectura de repo tenso (derivada de series ya previstas) y
  el volumen de SOFR como contexto;
- el foco en **flujos/momentum** (4s/8s/26s), no solo niveles;
- el **dólar global** y el **crédito HY** como candidatos a evaluar;
- el **contexto lento de refinanciamiento** de deuda como capa de contexto.

No se adopta:
- su índice Global Liquidity propietario ni sus pesos;
- el ciclo de 65 meses como reloj determinista (él lo fijó en 2000);
- sensibilidades de bolsillo sin fuente reproducible;
- recomendaciones de inversión (oro/BTC/S&P) ni narrativas políticas.

Límites declarados (criterio fijo solo fuentes oficiales gratuitas):
- **MOVE:** excluido del sistema; es propietario de ICE y no está en FRED
  (verificado 2026-12-20). No se usa Yahoo ^MOVE. Proxy opcional gratuito:
  volatilidad realizada de Treasuries con DGS10/DGS2, solo si pasa admisión.
- **Haircuts/multiplicador del colateral EE.UU.:** excluido como medición
  directa; no hay serie pública gratuita completa. Queda como límite de
  cobertura; la evidencia BIS muestra que el canal es real pero no único
  (importan también liquidez del título y restricciones de dealers). Se usan los
  proxies oficiales gratuitos ya previstos (SOFR−IORB, SRP, ON RRP, etc.).
- No se compra data propietaria ni terminales; si un concepto útil no tiene
  fuente oficial gratuita PIT, se declara el límite o se archiva.

---

## 15. Supuestos y robustez (epistemología del sistema)

No hay certeza sobre "proporciones" ni pesos; se separan tres niveles:

1. **Casi seguro — identidades contables/institucionales:** solo la Fed crea
   reservas; reservas/TGA/RRP son pasivos de la Fed; TGA arriba drena reservas o
   RRP; IORB fija el piso; SRP/RRP operan contra colateral; un banco no liquida
   sin reservas.
2. **Mapa funcional — hipótesis de trabajo, no dogma:** orden `FUENTE → FONDEO →
   CONDUCTOS → BANCOS → MERCADOS` basado en "money view" (Mehrling), documentación
   Fed y episodios (2019, 2020, 2023). Puede variar por régimen; los mercados a
   veces se adelantan; golpes idiosincráticos rompen el orden; China/dólar pueden
   pesar más en ciertos momentos. "Jerarquía" = de dónde suele venir la
   restricción, no quién importa más siempre.
3. **Convenciones — no leyes naturales:** cortes 0.40/0.25/0.10; ventana mínima
   2.5 años; ventana 5 años; "peor manda"; agrupamiento/orden de eslabones;
   "desde 40 zona sana". Elegidas por transparencia y prudencia. "Peor manda"
   evita pesos inventados pero un indicador ruidoso puede teñir todo el eslabón.

Compromisos de robustez antes de implementar:
- Clasificar cada regla en identidad / hecho / hipótesis / convención, con
  justificación, alternativa y cómo se falsaría.
- Prueba de sensibilidad: cambiar umbrales, ventanas y regla de agregación (peor
  manda vs. dos peores) y ver si la conclusión cambia; si cambia fácil, se dice.
- Sin proporciones ocultas ni pesos; mostrar todas las medidas y que el resumen
  sea explícito como regla, no como verdad.
- Validar la jerarquía contra episodios; documentar fallas y ajustar el mapa.

---

## 16. Expertos de referencia — top 3 (sin ampliar el alcance)

Decisión 2026-12-20: el sistema debe quedar limpio y sencillo. No se abre
investigación de más expertos ni se agregan módulos/datos por ellos. Solo se
conserva este top 3 como marco de lectura y fuente de conceptos; todo lo demás
queda fuera (Howell ya está integrado solo como lente de colateral/volatilidad
en la sección 14).

1. **Perry Mehrling** — *The New Lombard Street* / "money view": jerarquía del
   dinero y lectura por balances. Aporte: mapa conceptual (apéndice A). Sin datos
   ni señales.
2. **Equipo de plomería del NY Fed / BIS** (Perli, Afonso, Cipriani, La Spada,
   Remache) — fuente primaria de reservas, ON RRP, SRP, RMP y repo. Aporte:
   funcionamiento verificado de las herramientas del bloque FONDEO y contratos
   de datos oficiales.
3. **Hyun Song Shin (BIS)** — liquidez global, dólar y apalancamiento bancario.
   Aporte: marco para el satélite global/dólar; no se agregan series nuevas por
   ahora.

Fuera del top (no se incorporan): Darrell Duffie (liquidez de mercado requiere
datos de profundidad no disponibles gratis), Claudio Borio (contexto lento),
Zoltan Pozsar (cubierto por Mehrling), Lyn Alden (divulgación, no fuente primaria).

Criterio operativo: estos nombres sirven para consultar conceptos y documentos
oficiales, no para copiar modelos, pesos ni señales. El alcance de datos sigue
siendo el v3 mínimo: FUENTE, FONDEO, CONDUCTOS, BANCOS, MERCADOS + China.

---

## 17. Clase semanal pedagógica (modo aprendiz)

Objetivo: que cada invocación semanal sea una **clase ordenada de ~15 minutos**
que arroja datos y diagnóstico, y que al leerla el usuario aprenda, repase,
refuerce y decida por sí mismo. Sin datos nuevos: usa el v3 mínimo.

Decisiones tomadas (2026-12-20):
- **Un solo informe** HTML/MD: resumen de 60 segundos arriba y clase completa
  desplegable debajo.
- **Mini-ejercicio incluido**, con respuestas ocultas.
- **Un concepto nuevo por semana**, con ciclo de 12 semanas y repaso espaciado.
- Textos de conceptos **curados en plantillas/config** y datos por slots; no los
  inventa una IA en cada corrida. Sin jerga sin traducir.
- Sin recomendaciones de compra/venta: sección de preguntas para la decisión
  personal.

### 17.1 Estructura fija del informe

1. **Resumen en 60 segundos:** fecha de corte, luz, estado global, eslabón más
   débil; tres frases: qué pasó, qué no cambió, qué vigilar.
2. **Repaso relámpago:** 2 o 3 conceptos ya vistos en una línea cada uno;
   "cómo cambió la lectura desde el viernes pasado" (calculado del histórico).
3. **Concepto nuevo de la semana (uno solo):** qué es, cómo se calcula, qué NO
   es, ejemplo con el dato real de hoy y dónde vive en el mapa.
4. **Foto del sistema:** bloques en orden fijo FUENTE -> FONDEO -> CONDUCTOS ->
   BANCOS -> MERCADOS -> CHINA. Cada cifra: valor, fecha en que se conoció,
   percentil, estado y explicación en criollo. Detalle técnico desplegable.
5. **Diagnóstico del día:** estado global, luz, eslabón y pieza más débil;
   bloque de vulnerabilidad aparte; "qué cambiaría la lectura".
6. **Historia, no bola de cristal:** situaciones parecidas con n, mediana,
   % negativos y por épocas; aviso explícito de que no es predicción.
7. **Para tu decisión (sin consejos):** tres preguntas personales:
   (a) ¿qué está pasando y qué tan frágil es el sistema?
   (b) ¿mi exposición actual aguanta si esto se deteriora?
   (c) ¿qué condición concreta me haría cambiar de postura?
8. **Mini-ejercicio y cierre:** 2 o 3 preguntas cortas (una del concepto nuevo,
   otra de repaso) con respuesta oculta; glosario acumulado; cobertura y fuentes.

### 17.2 Reglas pedagógicas

- Un solo concepto nuevo por semana; nada de abrumar.
- Repaso espaciado de 2-3 conceptos previos en cada informe.
- Mismo orden, mismas palabras y analogías estables (tanque, cañón, colchón,
  presión) para fijar el mapa.
- Término en negrita en su primera aparición, definición inmediata y lugar en el
  glosario acumulado.
- Dos niveles de lectura: resumen de 1 minuto y clase completa desplegable.
- "Cómo cambió desde el viernes pasado" sale del histórico del sistema; no se
  requiere bitácora manual.
- Lenguaje llano; sin noticias, narrativas ni recomendaciones.

### 17.3 Temario de 12 semanas (se repite)

1. Qué es liquidez y el mapa del sistema.
2. FUENTE: balance Fed, reservas y liquidez neta.
3. TGA: la cuenta del Tesoro y el drenaje.
4. ON RRP: el colchón de rebose.
5. Repo y SOFR: presión de fondeo.
6. IORB, EFFR y SRP: piso, techo y ventanilla.
7. Vulnerabilidad vs crisis (colchón vacío, drenaje, Fed apretando).
8. CONDUCTOS: tasa Fed, curva y crédito.
9. BANCOS: préstamos, SLOOS y sincronía.
10. MERCADOS: NFCI, VIX y COT.
11. CHINA satélite: crédito, yuan, reservas, inmobiliario.
12. Cómo leer el informe y decidir sin adivinar.

### 17.4 Implementación del informe-clase (implementado 2026-12-21)

- `config/syllabus.yml`: 12 lecciones, orden, repaso espaciado (pasos configurables),
  mini-ejercicios con respuesta oculta, textos curados con slots de datos.
- `config/glosario.yml`: términos y definiciones en criollo.
- Generador en `src/acueducto_v3/report/generador.py` (CLI `src/acueducto_v3/informe.py`):
  resumen arriba, clase completa desplegable, respuestas y detalle técnico ocultos en
  `outputs/informe.md` y `outputs/informe.html`.
- Ciclo de la lección según `fecha_inicio_ciclo` en config; sin estado extra.
- Historia retrospectiva sin precios de destinos (D-04) con n, mediana, % negativos y épocas.
- Tests `tests/test_informe.py`: todo término usado está en el glosario; el ciclo está
  completo; el informe incluye las 8 secciones, valores dorados, respuestas ocultas y no
  contiene recomendaciones de compra/venta; la auditoría reconstruye y compara el informe.


## 18. Disciplina anti-deuda

Origen: la deuda técnica se heredó en prototipos anteriores por copiar/parchear el
proyecto previo, reutilizar datos/config viejos sin revalidar, dejar tests y
auditorías para el final, mezclar diseño e implementación, agregar funciones antes
de cerrar lo básico y parchar rápido. Reglas para v3:

1. **Nacer limpio, no heredar código.** `D:\ACUEDUCTO_V3` empieza de cero;
   `D:\ACUEDUCTO` (v2) es solo lectura. No se copian data, config ni código de v2;
   se re-descarga y valida desde la fuente oficial. Se heredan lecciones y
   contratos, no implementaciones.
2. **Un solo origen de verdad y datos inmutables.** Catálogo único por serie;
   crudo con hash y metadata; procesado derivado; prohibido editar datos a mano.
3. **Contratos y tests como puerta.** Tests de contrato, canario de futuro,
   valores dorados y doble verificación. Un bug primero se reproduce con un test y
   luego se corrige. Un test rojo detiene la activación.
4. **Alcance congelado y definición de terminado.** MVP definido: FUENTE, FONDEO,
   CONDUCTOS, BANCOS, MERCADOS + China y el informe-clase. Las ideas nuevas van a
   la lista de candidatos. Un módulo termina solo con contrato, test, explicación
   en criollo, línea en el informe y auditoría pasando.
5. **Módulos chicos y una sola calculadora por cosa.** Funciones puras; el informe
   solo presenta; una fórmula vive en un solo lugar; si algo suma complejidad sin
   ser imprescindible, no entra.
6. **Corrida paralela antes de reemplazar.** v3 y v2 conviven en paralelo varias
   semanas; `DIFERENCIAS_V2_V3.md`; las diferencias no explicadas frenan el avance.
7. **Registro de deuda visible.** `DEUDA.md` con límites, parches y pendientes;
   revisión semanal; si la deuda crece dos semanas seguidas, se frena el desarrollo
   y se limpia.
8. **Disciplina de sesión (incluye al asistente).** Separar diseño, implementación
   y revisión; leer diseño, estado y tests antes de tocar; cambio mínimo + diff +
   tests; commits chicos; etiquetar versiones; no arreglar datos a mano ni agregar
   funciones por entusiasmo.

Regla de oro: nada pasa a producción sin contrato, test y fuente; nada se hereda
sin revalidar; nada nuevo entra si no reemplaza o se justifica.

---

# APÉNDICE PEDAGÓGICO — Cómo leer la jerarquía del sistema macro

## A. La jerarquía del dinero

La forma más útil de ordenar el sistema es la "money view" (Perry Mehrling,
*The New Lombard Street*): hay capas de promesas, de más sólida a más riesgosa.

- **Capa 0 — dinero de liquidación:** reservas en la Fed y efectivo. Solo la Fed
  crea reservas.
- **Capa 1 — deuda soberana y colateral:** bonos del Tesoro; garantía de casi
  todo el sistema.
- **Capa 2 — bancos:** depósitos, crédito, reservas. Los bancos crean depósitos
  al prestar; necesitan reservas para liquidar.
- **Capa 3 — mercado monetario / plomería:** repos, fondos de dinero, dealers,
  SOFR, SRP, RRP. Aquí se financia el sistema día a día.
- **Capa 4 — mercados de riesgo:** tasas largas, crédito, acciones, semis, BTC.
  Aquí se precia el riesgo.
- **Capa 5 — dólar global y satélites:** China, tipo de cambio, liquidez global.

La jerarquía no es moral: **las restricciones nacen arriba y los precios se
forman abajo**. Si el colchón (ON RRP) está vacío, un movimiento del Tesoro o del
repo pega directo en reservas; cuando la plomería se tensa (SOFR > IORB), el
crédito y los activos de riesgo lo sienten después.

## B. Las seis preguntas que ubican cualquier dato

1. ¿Es stock (nivel) o flujo (cambio)?
2. ¿De quién es el balance que cambia y contra quién?
3. ¿Es cantidad o precio?
4. ¿Qué restricción está activa (reservas, colateral, apalancamiento, capital,
   regulación, tipo de cambio)?
5. ¿Cuándo se conoció y con qué lag de publicación?
6. ¿Cambia una restricción o solo el ánimo?

Si se responden las seis, el dato tiene lugar en el mapa y no es ruido.

## C. Fuentes primarias para estudiar

- **Fed Board:** *The Fed Explained*; H.4.1 (balance semanal), H.8 (bancos),
  H.15 (tasas).
- **NY Fed:** notas de implementación de política monetaria, SOMA Annual Report,
  discursos de Perli/Remache; API de SOFR y operaciones de repo/SRP.
- **Tesoro:** Daily Treasury Statement (TGA diario).
- **CFTC:** Commitment of Traders (posicionamiento).
- **BIS / IMF:** liquidez global, dólar, plomería.
- **Libros/artículos:** Mehrling, *The New Lombard Street*; Zoltan Pozsar,
  *Global Money Notes*. Para liquidez global/BTC, Lyn Alden como contexto, no
  como fuente primaria.

Jerarquía de evidencia: identidad contable > precio oficial de mercado >
posicionamiento > encuestas > narrativa de prensa. La narrativa sirve para
formular preguntas; la respuesta se busca en el dato oficial point-in-time.

## D. Cinco casos históricos para estudiar

1. **Repo spike de septiembre de 2019:** tras el QT, las reservas quedaron
   escasas; la tasa de repo se disparó y la Fed intervino con repos y compras de
   letras. Lección: nivel de reservas vs presión de plomería.
2. **Dash for cash de marzo de 2020 (COVID):** se vendieron Treasuries para
   conseguir efectivo; la Fed respondió con QE masivo, repos y líneas swap.
   Lección: en pánico se sube la jerarquía del dinero.
3. **QT y subidas de tasas de 2022:** la Fed subió de forma agresiva y redujo
   balance; el dólar subió y cayeron acciones y bonos. Lección: el costo del
   dinero y el dólar ordenan el riesgo.
4. **SVB, marzo de 2023:** riesgo de tasas en valores bancarios + fuga de
   depósitos; la Fed creó la BTFP. Lección: los bancos son el eslabón entre
   reservas y crédito.
5. **Noviembre–diciembre de 2026 (caso propio):** ON RRP agotado, TGA drenando
   reservas, Fed sube 25 pb el 9-dic; SOFR−IORB llegó a +13 pb el 30-nov y bajó
   a +1 pb el 4-dic; BTC cayó 26.9% en tres días por detonante cripto/apalancado.
   Lección: el sistema marcó AMARILLA por FUENTE el 4-dic, pero no tenía el
   manómetro de fondeo; el manómetro habría dicho "sin colchón y presión
   cediendo", no "BTC va a caer mañana".

## E. Lo que la estructura no promete

Que exista una estructura no significa predecir cada movimiento. La jerarquía
dice **dónde mirar y qué es fragilidad**; no dice qué precio tendrá mañana un
activo. Un sistema limpio sirve para posicionarse con menos riesgo y entender
mejor el entorno, no para adivinar el corto plazo.
