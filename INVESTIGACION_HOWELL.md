# Investigación — Michael J. Howell (CrossBorder Capital) aplicada a ACUEDUCTO v3

**Fecha:** 2026-12-20
**Objetivo:** estudiar el marco de Howell con material público y decidir qué aporta
realmente a ACUEDUCTO v3 y qué se descarta. **Sin copiar caja negra ni señales.**

---

## 1. Resumen ejecutivo

Howell aporta una lente útil y un hueco real que v3 no cubría bien: **la
liquidez también se crea (o se destruye) en el mercado de colateral**, y la
volatilidad de los bonos (MOVE) es un canal de transmisión de esa contracción.
También refuerza dos ideas que ya estaban en el diseño: mirar **flujos/cambios**
(no solo niveles) y mirar el **dólar/entorno global**, no solo EE.UU.

Lo que **sí** tomamos como candidatos para v3 (sujeto a la regla de admisión):
1. **Canal de colateral/volatilidad de bonos**: candidato a métrica de FONDEO o
   CONDUCTOS usando un **proxy oficial** de volatilidad realizada de tasas
   (FRED DGS10/DGS2), porque el índice MOVE en sí es propietario de ICE y no
   está en FRED.
2. **SOFR − EFFR** como lectura explícita (se deriva de SOFR−IORB y EFFR−IORB;
   Howell lo usa como señal de repo tenso) y el **volumen de SOFR** como contexto.
3. **Dólar amplio (DTWEXBGS)** y **HY OAS (BAMLH0A0HYM2)** como candidatos a
   evaluar (fuente FRED verificada; hay que validar PIT y no redundancia).
4. **Contexto lento de refinanciamiento** (pared de deuda del Tesoro, emisión,
   déficit) como capa de contexto estructural, no como puntaje de estado.
5. **Énfasis en tasas de cambio**: el sistema debe mostrar explícitamente
   momentum (4s/8s/26s) y no solo nivel, coherente con su "liquidez al margen".

Lo que **no** tomamos:
- su índice Global Liquidity propietario y sus pesos (no auditable);
- el ciclo de 65 meses como reloj determinista (él mismo dice que lo fijó en
  2000 y no lo movió; riesgo de sobreajuste narrativo);
- sensibilidades de bolsillo ("+10% dólar = −10% liquidez", etc.) sin fuente
  reproducible;
- recomendaciones de inversión (oro, BTC, S&P 500) y narrativas políticas.

---

## 2. Quién es y qué dice (material público)

Michael J. Howell, CrossBorder Capital, autor de *Capital Wars: The Rise of
Global Liquidity* (2020). Su marco (posts gratuitos del 30-abr-2025 y 18-ago-2025;
entrevistas y actualizaciones de 2026):

- **Liquidez = flujos de crédito y capital por los mercados financieros**, no la
  oferta monetaria minorista ni solo las reservas. Él la estima en un pool global
  de ~185 billones USD en 2025 y ~197 billones a dic-2026 (su número propietario).
- **Los mercados son una máquina de refinanciar deuda**: gran parte de las
  emisiones primarias son rollover; de ahí la "pared de vencimientos" 2026-29 y
  el ciclo de liquidez (~65 meses según él).
- **~80% del crédito es colateralizado** (atribuye el dato al World Bank). El
  **multiplicador del colateral** depende de los *haircuts* que exigen los
  dealers; si sube la volatilidad de los bonos, suben los haircuts, baja el
  multiplicador y se contrae la liquidez.
- **MOVE** (volatilidad implícita de bonos del Tesoro) y los spreads de repo
  (SOFR vs EFFR) son avisos tempranos de tensión de refinanciamiento.
- **Precio = Liquidez × Apetito de riesgo** (`P = L × P/L`): las valoraciones
  no explican la dinámica de corto plazo; el apalancamiento y la duración sí.
- **Cuatro estaciones/regímenes** (primavera/verano/otoño "especulación"/invierno
  "turbulencia") y una lectura de 2026: crecimiento de liquidez global
  desacelerándose, dólar fuerte, QT de BCE/BoJ y gasto en IA absorbiendo efectivo
  hacia la economía real; posible piso del ciclo hacia el 2T-2027 (su opinión).
- **Dominancia fiscal**: déficits y refinanciamiento obligan a los bancos
  centrales a respaldar el colateral; los activos "refugio" y los hedges de
  inflación monetaria se ven favorecidos en su relato.

Fuentes públicas revisadas (2026-12-20):
- M. Howell, "Global Liquidity: A Different Way to Understand Modern Finance",
  Capital Wars (Substack), 30-abr-2025 (gratuito).
- M. Howell, N. Bhatia, A. Carrasco, "Mapping Out The Liquidity Cycle ... and
  Bitcoin", Capital Wars, 18-ago-2025 (gratuito).
- Titulares/resúmenes públicos de Capital Wars (15-dic-2026; entrevista
  17-dic-2026) y entrevista FNArena (31-mar-2026): liquidez global desacelerando,
  dólar y QT de BCE/BoJ como frenos, piso del ciclo ~2T-2027.
- TFTC (ago-2026): él declara que fijó el ciclo de 65 meses en 2000 y no lo movió.

---

## 3. Contraste con evidencia oficial (para no comprar el relato entero)

- **BIS Bulletin 117 (dic-2025), "Unpacking repo haircuts and their implications
  for leverage"**: los haircuts suben con el plazo y son menores para colateral
  menos volátil; también hay haircuts cero/negativos en repo de hedge funds; el
  motive (cash vs colateral) importa. Confirma que el colateral y los haircuts
  son centrales, pero **no** que todo se reduzca a "MOVE sube → todo se contrae".
- **Breach & King (Review of Finance, 2024)**, encuesta a broker-dealers: los
  términos de financiamiento se mueven juntos, pero la **liquidez del título**
  subyacente pesa más que su volatilidad o riesgo de crédito; las restricciones
  de balance de los dealers también importan.
- **BIS Bulletin 92**: bond liquidity y volatilidad (MOVE) se relacionan en
  estrés (mar-2020), pero la relación no es lineal ni única.

**Conclusión del contraste:** la dirección conceptual de Howell es valiosa
(colateral, haircuts, volatilidad de bonos, restricciones de dealers), pero la
evidencia oficial muestra que es un canal más, no el único. En v3 debe entrar
como **medida candidata con límites explícitos**, no como dogma.

---

## 4. Disponibilidad de datos (verificada con FRED API y fuentes, 2026-12-20)

| Serie / concepto | Fuente | Estado | Observación |
|---|---|---|---|
| SOFR, EFFR, IORB | FRED (SOFR, EFFR, IORB) | Existen, diarias | Ya previstas en FONDEO; lag 1 día hábil PIT |
| MOVE (ICE BofA) | ICE Data Indices | **Propietario, licencia** | No está en FRED (API: "series does not exist"); Yahoo ^MOVE existe pero no es oficial ni PIT auditable |
| Volatilidad realizada de Treasuries (proxy MOVE) | FRED DGS10/DGS2 (oficial) | Disponible | Proxy calculable (p. ej. desvío estándar móvil de cambios diarios de tasas); validar ventana y PIT |
| SOFR − EFFR | derivado de SOFR/EFFR | Disponible | Se deriva de SOFR−IORB y EFFR−IORB; Howell lo usa como señal de repo |
| Volumen de SOFR | NY Fed API (markets.newyorkfed.org) | Disponible | Contexto; el volumen casi se duplicó desde 2024 (caveat de Howell) |
| Dólar amplio | FRED DTWEXBGS | Disponible, diaria | Verificar lag de publicación y PIT |
| HY OAS | FRED BAMLH0A0HYM2 | Disponible, diaria | Verificar lag/licencia y PIT |
| Pared de refinanciamiento / deuda Tesoro | Tesoro (Fiscal Data, subastas, MSF) | Disponible oficial | Capa de contexto lento; no puntaje de estado inicial |
| Haircuts / multiplicador del colateral EE.UU. | No hay serie pública gratuita completa | **Limitación** | BIS usa SFTDS (euro área); en EE.UU. no hay acceso público granular equivalente; usar proxies y declarar límite |

---

## 5. Plan de admisión de candidatos (según regla de v3)

Para cada candidato, antes de entrar al estado/semáforo:
1. **Mapa:** definir si mide tanque, presión de fondeo, conductos, bancos,
   mercados o contexto lento.
2. **PIT:** fijar observation/release/known_at y lag; verificar que no se use
   antes de publicarse.
3. **Redundancia:** correlación/percentil contra VIX, NFCI, BAA10Y, SOFR−IORB,
   etc.; si no agrega información, se archiva o queda como contexto.
4. **Valor histórico:** probar en episodios (repo 2019, mar-2020, QT 2022,
   SVB 2023, nov-dic 2026) si mejora el diagnóstico y no agrega falsos positivos.
5. **Sensibilidad:** cambiar ventanas/umbrales; si la conclusión cambia fácil,
   se documenta y no se usa como puntaje.

Candidatos concretos a testear:
- **Volatilidad realizada de Treasuries** (proxy oficial de MOVE) → FONDEO o
  CONDUCTOS, como indicador de estrés de colateral/volatilidad.
- **SOFR − EFFR** → visualización derivada en FONDEO (sin nueva serie).
- **Volumen de SOFR** → contexto de FONDEO (no puntaje, por tendencia secular).
- **DTWEXBGS** → satélite/global; candidato a presión de dólar.
- **BAMLH0A0HYM2** → MERCADOS; candidato a estrés de crédito.
- **Pared de refinanciamiento** → capa de contexto lento (no estado).

---

## 6. Qué queda incorporado a DISEÑO_V3 (decisión)

- Se agrega el **canal de colateral/volatilidad de bonos** como candidato de
  primera clase en FONDEO/CONDUCTOS, con proxy oficial y limitación declarada
  (MOVE propietario).
- Se agrega **SOFR − EFFR** como lectura derivada y **volumen SOFR** como contexto.
- Se agregan **DTWEXBGS** y **BAMLH0A0HYM2** a la lista de candidatos (ya estaban
  mencionados dólar/HY OAS; ahora con verificación FRED y pruebas pendientes).
- Se agrega **contexto lento de refinanciamiento** como capa separada de contexto.
- Se refuerza que el informe muestre **momentum** (4s/8s/26s), no solo niveles.
- Se rechaza: índice propietario, ciclo 65m como reloj, sensibilidades sin fuente,
  recomendaciones de inversión y narrativas.
- Se actualiza DISEÑO_V3 con la sección de **supuestos y robustez** y esta
  investigación queda referenciada.

---

## 7. Criterio fijo adoptado (2026-12-20)

ACUEDUCTO v3 usa **solo fuentes oficiales y gratuitas**. No se compra data
propietaria ni terminales.
- **MOVE:** excluido (ICE propietario; no está en FRED; no se usa Yahoo ^MOVE).
  Proxy opcional gratuito: volatilidad realizada de Treasuries con FRED
  DGS10/DGS2, solo si pasa la regla de admisión.
- **Haircuts / multiplicador del colateral EE.UU.:** excluido como medición
  directa; queda como límite declarado en la cobertura; se usan proxies oficiales
  gratuitos ya previstos (SOFR−IORB, SRP, ON RRP, etc.).
- Si un concepto útil no tiene fuente oficial gratuita point-in-time: se
  reemplaza por proxy oficial, se declara como límite o se archiva.

## 8. Límites de este estudio

- No se accedió a publicaciones pagas de CrossBorder Capital; se usó material
  público y entrevistas/resúmenes.
- Sus cifras (pool de liquidez, ciclo de 65 meses, sensibilidades) son
  estimaciones propietarias no reproducibles con fuentes abiertas.
- La medición directa de haircuts/multiplicador del colateral en EE.UU. no está
  disponible gratuitamente; v3 lo dirá como límite en la cobertura.
- Esta investigación no convierte a Howell en fuente de verdad: solo aporta
  hipótesis y candidatos de medición que deben pasar la regla de admisión.
