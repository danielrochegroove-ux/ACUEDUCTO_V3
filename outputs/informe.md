# ACUEDUCTO v3 — Informe-clase semanal

Corte: 2026-12-18 16:30 ET · Ciclo semanal: lección 11 de 12 (CHINA satélite: crédito, yuan, reservas e inmobiliario) · Documento reproducible por corte (sin marca de ejecución).

## 1. Resumen en 60 segundos

Corte: 2026-12-18 16:30 ET · Lección 11 de 12 · Estado: ESTRES / luz ROJA.

Luz **ROJA** · Estado global **ESTRES** (14.8% del mínimo de los cinco eslabones) · Eslabón más débil: **FUENTE** · Pieza más débil: Llegada a reservas bancarias (FUENTE_transmision).

- **Qué pasó:** Sin cambio de luz ni de estado global; el **eslabón** que más se movió en la semana fue **FUENTE** (percentil de 27.5% a 14.8%).
- **Qué no cambió:** No cambiaron la luz (ROJA) ni el estado global (ESTRES); 4 de 5 eslabones mantuvieron su estado.
- **Qué vigilar:** Vigilar el eslabón FUENTE (peor pieza: Llegada a **reservas bancarias** (FUENTE_transmision)) y la **vulnerabilidad** activa: Colchón **ON RRP** cerca de cero/agotado: 0.0% de su máximo histórico; Fed apretando (**DFF** +0.51 pp en 26 semanas) con colchón bajo; Uso del **SRP** creciendo: promedio 4s 5,451.5 M USD vs 9.2 M USD hace 4 semanas; Presión **SOFR**-**IORB** en percentil alto de su historia (percentil 91%).

Lectura actual, no consejo: este informe no recomienda comprar ni vender.

<details>
<summary>Clase completa (secciones 2 a 8)</summary>

## 2. Repaso relámpago

### Conceptos que repasamos hoy

- **Lección 10 — MERCADOS: NFCI, VIX y COT:** **MERCADOS**: SANO (51.8%); **VIX** 20.38.
- **Lección 8 — CONDUCTOS: tasa de la Fed, curva y crédito:** **CONDUCTOS**: ESTRES (19.7%); DFF 26s +0.51 pp.

### Cómo cambió la lectura desde el viernes pasado

- Luz: ROJA (sin cambio).
- Estado global: ESTRES (sin cambio).
- Percentil global: 19.3% -> 14.8%.
- Eslabón más débil: CONDUCTOS -> FUENTE.

## 3. Concepto nuevo de la semana

### Semana 11 de 12: CHINA satélite: crédito, yuan, reservas e inmobiliario

**Qué es:** China se mira como satélite, separado del estado global de EE.UU.: crédito total como porcentaje del PIB, reservas internacionales, tipo de cambio del yuan y precios inmobiliarios reales.

**Cómo se calcula:** Cambios a 52 semanas del crédito y del inmobiliario, cambio a 52 semanas de reservas y cambio a 26 semanas del yuan (DEXCHUS). Se aplican las fuentes realtime y vintages; no se rellena con lags fijos cuando la fuente publica tarde.

**Qué NO es:** No es un eslabón del semáforo global ni una predicción de lo que hará el mercado chino; es un viento de contexto que puede estar a favor, neutro o en contra.

**Ejemplo con el dato de hoy:** Crédito China 303.8 % del PIB (cambio 52 semanas +10.0 pp); reservas 3,482,386 M USD (cambio 52 semanas +97,748 M USD); yuan 6.6808 yuan/USD (cambio 26 semanas -0.0818 yuan/USD); inmobiliario 84.37 (cambio 52 semanas -6.31 puntos); CHINA está VIENTO_FAVOR (77.2%).

**Dónde vive en el mapa:** Satélite: se muestra al final de la foto, fuera del mínimo de los cinco eslabones.

## 4. Foto del sistema

### FUENTE · ESTRES

Estado **ESTRES** · percentil 14.8% · **tendencia** estable. Peor pieza: Llegada a reservas bancarias (FUENTE_transmision), **percentil de salud** 3.9%, conocido 2026-12-18 16:30 ET.

El tanque: cuánta **liquidez neta** hay y cuánto de eso llega de verdad a las reservas de los **bancos**. Si el tanque baja o la **transmisión** se cae, los bancos sienten el golpe.

<details>
<summary>Detalle técnico de FUENTE</summary>

| Indicador | Valor | Conocido | Percentil de salud | Estado | Qué mide |
|---|---|---|---|---|---|
| Salida de liquidez neta (4 semanas) | 75,097 M USD | 2026-12-18 16:30 ET | 69.4% | SANO | Cambio en 4 semanas de la liquidez neta (WALCL - RRP - TGA), en millones de USD. Si baja, el tanque se vacía. |
| Llegada a reservas bancarias | 0.508 (50.8%) | 2026-12-18 16:30 ET | 3.9% | CRISIS | Reservas bancarias divididas por liquidez neta (WRESBAL / (WALCL - RRP - TGA)). |
| Drenaje del Tesoro (TGA, 4 semanas) | -66,937 M USD | 2026-12-17 16:30 ET | 64.5% | SANO | Cambio en 4 semanas de la cuenta del Tesoro (TGA), en millones de USD. Si sube, chupa reservas. |
| Nivel del ON RRP (contexto/vulnerabilidad) | 468 M USD | 2026-12-18 16:30 ET | contexto | contexto | Saldo del ON RRP en millones de USD. Es el colchón de rebose; se evalúa como vulnerabilidad, no como puntaje lineal. |

</details>

### FONDEO · SANO

Estado **SANO** · percentil 44.9% · tendencia deteriorando. Peor pieza: Uso del **SRP/SRF** (promedio 4 semanas) (FONDEO_srp_prom_4s), percentil de salud 3.9%, conocido 2026-12-18 13:45 ET.

La plomería fina: precio del dinero a un día (SOFR y **EFFR** contra el piso IORB) y uso de la ventanilla SRP. Mide presión overnight y colchón; se lee aparte del tanque.

<details>
<summary>Detalle técnico de FONDEO</summary>

| Indicador | Valor | Conocido | Percentil de salud | Estado | Qué mide |
|---|---|---|---|---|---|
| Presión SOFR-IORB (promedio semanal) | +1.4 pb | 2026-12-18 08:00 ET | 9.2% | CRISIS | SOFR menos IORB en puntos base, promedio de las últimas 5 observaciones conocidas al corte. Positivo = presión de fondeo por encima del piso. |
| Presión SOFR-IORB (máximo semanal) | +5.0 pb | 2026-12-18 08:00 ET | 9.0% | CRISIS | SOFR menos IORB en puntos base, máximo de las últimas 5 observaciones conocidas al corte. |
| Presión EFFR-IORB (promedio semanal) | -1.0 pb | 2026-12-18 08:00 ET | 8.2% | CRISIS | EFFR menos IORB en puntos base, promedio de las últimas 5 observaciones conocidas al corte. |
| Presión EFFR-IORB (máximo semanal) | -1.0 pb | 2026-12-18 08:00 ET | 8.9% | CRISIS | EFFR menos IORB en puntos base, máximo de las últimas 5 observaciones conocidas al corte. |
| Uso del SRP/SRF (promedio 4 semanas) | 5,451 M USD | 2026-12-18 13:45 ET | 3.9% | CRISIS | Monto diario promedio aceptado en las operaciones repo de pie del NY Fed (SRP/SRF) en las últimas 4 semanas, en millones de USD. Si la serie es degenerada (sin variación histórica), no se le asigna percentil. |
| SOFR - EFFR (contexto) | +3.0 pb | 2026-12-18 08:00 ET | contexto | contexto | Diferencia entre SOFR y EFFR en puntos base; lectura derivada de repo tenso. |
| Volumen de SOFR (contexto) | 3,257 miles de millones USD | 2026-12-18 08:00 ET | contexto | contexto | Volumen diario negociado en repo garantizado SOFR, en miles de millones de USD (NY Fed). Contexto; no puntúa por tendencia secular. |
| Uso del SRP/SRF del día (contexto) | 1,002 M USD | 2026-12-18 13:45 ET | contexto | contexto | Monto aceptado el último día conocido en operaciones repo de pie del NY Fed, en millones de USD. |

</details>

### CONDUCTOS · ESTRES

Estado **ESTRES** · percentil 19.7% · tendencia estable. Peor pieza: Dirección de la Fed (26 semanas) (CONDUCTOS_fed_26s), percentil de salud 25.6%, conocido 2026-12-18 16:30 ET.

Tasas y crédito: si la Fed aprieta (DFF en 26 semanas), cómo está la **curva 10y-2y** y cuánto cobra el mercado por prestar a empresas (BAA10Y).

<details>
<summary>Detalle técnico de CONDUCTOS</summary>

| Indicador | Valor | Conocido | Percentil de salud | Estado | Qué mide |
|---|---|---|---|---|---|
| Dirección de la Fed (26 semanas) | +0.51 pp | 2026-12-18 16:30 ET | 25.6% | ATENCION | Cambio en 26 semanas de la tasa efectiva de fondos federales (DFF), en puntos porcentuales. Si sube, la Fed aprieta. |
| Curva de tasas 10y-2y | +0.18 pp | 2026-12-18 16:30 ET | 42.8% | SANO | Diferencia entre la tasa del Tesoro a 10 años y a 2 años (DGS10 - DGS2), en puntos porcentuales. Curva plana/invertida es señal de estrechez. |
| Spread de crédito BAA | +1.59 pp | 2026-12-18 16:30 ET | 78.0% | SANO | Diferencia entre el rendimiento corporativo BAA y el Tesoro a 10 años (BAA10Y), en puntos porcentuales. Si sube, el crédito se estresa. |

</details>

### BANCOS · SANO

Estado **SANO** · percentil 63.5% · tendencia mejorando. Peor pieza: Desincronización reservas-préstamos (8 semanas) (BANCOS_dessincronia_8s), percentil de salud 21.5%, conocido 2026-12-18 16:15 ET.

Crédito bancario: si los préstamos crecen (**TOTLL**), si los bancos endurecen estándares (**SLOOS**) y si reservas y préstamos se mueven sincronizados.

<details>
<summary>Detalle técnico de BANCOS</summary>

| Indicador | Valor | Conocido | Percentil de salud | Estado | Qué mide |
|---|---|---|---|---|---|
| Sincronía reservas-préstamos (52 semanas) | -0.200 | 2026-12-18 16:15 ET | 30.2% | ATENCION | Correlación móvil de 52 semanas entre el cambio en 4 semanas de reservas (WRESBAL) y el cambio en 4 semanas de préstamos bancarios (TOTLL). |
| Desincronización reservas-préstamos (8 semanas) | 0.114 | 2026-12-18 16:15 ET | 21.5% | ESTRES | Caída de la sincronía reservas-préstamos en 8 semanas: correlación de hace 8 semanas menos la correlación actual. Si sube, se desacoplan. |
| Crecimiento de préstamos (4 semanas) | 80,324 M USD | 2026-12-18 16:15 ET | 73.9% | SANO | Cambio en 4 semanas de los préstamos totales de los bancos (TOTLL), en millones de USD. |
| Bancos endureciendo crédito (SLOOS) | 1.7% | 2026-11-15 16:30 ET | 68.9% | SANO | Porcentaje neto de bancos que endurecieron estándares de crédito (DRTSCILM). Si sube, prestan menos. |

</details>

### MERCADOS · SANO

Estado **SANO** · percentil 51.8% · tendencia estable. Peor pieza: Tensión financiera subiendo (8 semanas) (MERCADOS_nfci_vel_8s), percentil de salud 21.5%, conocido 2026-12-16 08:30 ET.

Condiciones financieras y posicionamiento: tensión (**NFCI** y su cambio en 8 semanas), volatilidad (VIX) y posición neta de fondos apalancados y gestoras en el S&P 500 (**COT**).

<details>
<summary>Detalle técnico de MERCADOS</summary>

| Indicador | Valor | Conocido | Percentil de salud | Estado | Qué mide |
|---|---|---|---|---|---|
| Condiciones financieras (NFCI) | -0.433 | 2026-12-16 08:30 ET | 29.1% | ATENCION | Índice nacional de condiciones financieras de Chicago. Positivo = más tenso. |
| Tensión financiera subiendo (8 semanas) | 0.063 | 2026-12-16 08:30 ET | 21.5% | ESTRES | Cambio en 8 semanas del NFCI. Si sube, las condiciones se tensan. |
| Volatilidad (VIX) | 20.380 | 2026-12-17 16:30 ET | 33.3% | ATENCION | Índice VIX de cierre. Si sube, el mercado cobra más por el riesgo. |
| Posicionamiento institucional (4 semanas) | 67,713 contratos | 2026-12-18 15:30 ET | 88.9% | SANO | Cambio en 4 semanas de la posición neta de fondos apalancados en el S&P 500 Consolidated (COT de la CFTC). Si baja, se están desarmando. |
| Posicionamiento de gestoras de activos (4 semanas, contexto) | -4,270 contratos | 2026-12-18 15:30 ET | contexto | contexto | Cambio en 4 semanas de la posición neta de Asset Managers en el S&P 500 Consolidated (COT de la CFTC). Contexto. |

</details>

### CHINA · VIENTO_FAVOR

Estado **VIENTO_FAVOR** · percentil 77.2% · tendencia deteriorando. Peor pieza: Inmobiliario chino (cambio anual) (CHINA_inmob_52s), percentil de salud 36.1%, conocido 2026-10-29 16:30 ET.

Satélite aparte: crédito total, reservas internacionales, yuan e inmobiliario. No entra al estado global; se lee como viento a favor, neutro o en contra.

<details>
<summary>Detalle técnico de CHINA</summary>

| Indicador | Valor | Conocido | Percentil de salud | Estado | Qué mide |
|---|---|---|---|---|---|
| Crédito chino (cambio anual) | +10.00 pp | 2026-12-07 16:30 ET | 52.9% | SANO | Cambio en 52 semanas del crédito total de China como porcentaje del PIB (BIS). |
| Reservas de China (cambio anual) | 97,748 M USD | 2026-07-27 16:30 ET | 69.2% | SANO | Cambio en 52 semanas de las reservas internacionales de China (sin oro), FMI. |
| Yuan (26 semanas) | -0.0818 yuan/USD | 2026-12-14 16:30 ET | 58.5% | SANO | Cambio en 26 semanas del tipo de cambio yuan por dólar (DEXCHUS). Si sube, el yuan se debilita frente al dólar. |
| Inmobiliario chino (cambio anual) | -6.306 | 2026-10-29 16:30 ET | 36.1% | ATENCION | Cambio en 52 semanas de los precios inmobiliarios reales de China (BIS). |

</details>

## 5. Diagnóstico del día

El estado y la luz salen de percentiles propios y de la regla del peor indicador; la vulnerabilidad se muestra aparte y nunca se convierte en un puntaje único.

| Eslabón | Estado | Percentil | Tendencia | Peor pieza |
|---|---|---|---|---|
| FUENTE | ESTRES | 14.8% | estable | Llegada a reservas bancarias (FUENTE_transmision) |
| FONDEO | SANO | 44.9% | deteriorando | Uso del SRP/SRF (promedio 4 semanas) (FONDEO_srp_prom_4s) |
| CONDUCTOS | ESTRES | 19.7% | estable | Dirección de la Fed (26 semanas) (CONDUCTOS_fed_26s) |
| BANCOS | SANO | 63.5% | mejorando | Desincronización reservas-préstamos (8 semanas) (BANCOS_dessincronia_8s) |
| MERCADOS | SANO | 51.8% | estable | Tensión financiera subiendo (8 semanas) (MERCADOS_nfci_vel_8s) |
| CHINA | VIENTO_FAVOR | 77.2% | deteriorando | Inmobiliario chino (cambio anual) (CHINA_inmob_52s) |

Hoy: luz **ROJA**, estado global **ESTRES** (14.8%), eslabón más débil **FUENTE**, pieza más débil Llegada a reservas bancarias (FUENTE_transmision). Lleva 2 semanas en el estado global actual y 1 semana con el mismo eslabón débil. Tendencia global: estable.

Nota de **doble capa** en **FONDEO**: la salud propia del peor indicador es 3.9%, pero el percentil histórico del eslabón es 44.9% (SANO). La regla usa la segunda capa; la diferencia está documentada en la paradoja FONDEO de la sensibilidad.

### Qué cambiaría la lectura

Hoy la luz es ROJA: el peor eslabón está en ESTRES y el mínimo de los cinco eslabones es 14.8%.

Para dejar de estar en ROJA, el mínimo de los cinco eslabones debe llegar a 25.0% (0.25) y ningún eslabón puede quedar en ESTRES o CRISIS. Para VERDE, los cinco eslabones deben estar SANO y el mínimo debe llegar a 55.0% (0.55); hoy el mínimo es 14.8%.

La lectura empeoraría a CRISIS si el peor eslabón baja de 10.0% (0.10) (hoy el mínimo es 14.8%); el eslabón más débil hoy es FUENTE.

### Vulnerabilidad (aparte del estado, sin puntaje único)

- Colchón ON RRP cerca de cero/agotado: 0.0% de su máximo histórico.
- Fed apretando (DFF +0.51 pp en 26 semanas) con colchón bajo.
- Uso del SRP creciendo: promedio 4s 5,451.5 M USD vs 9.2 M USD hace 4 semanas.
- Presión SOFR-IORB en percentil alto de su historia (percentil 91%).

| Bandera de vulnerabilidad | Valor |
|---|---|
| Colchón ON RRP (% del máximo histórico) | 0.0% |
| Colchón ON RRP agotado (<5%) | sí |
| Drenaje TGA con reservas cayendo (4s) | no |
| Fed apretando con colchón bajo | sí |
| Presión SOFR-IORB (percentil histórico) | 91% |
| Uso del SRP creciendo (promedio 4s) | sí |

## 6. Historia, no bola de cristal

Semanas con el mismo estado global que hoy (ESTRES) desde 2021-01-01, con al menos 4 semanas posteriores para medir el resultado.

Resultado medido: cambio de la **liquidez** neta en las 4 semanas siguientes, en millones de USD (M USD).

| Época | n (semanas) | Mediana del cambio | % negativos |
|---|---|---|---|
| Todas las épocas | 12 | -48,292 M USD | 67% |
| 2021-2022 | 0 | sin casos | sin casos |
| 2023-2024 | 0 | sin casos | sin casos |
| 2025-2026 | 12 | -48,292 M USD | 67% |

Esto es historia retrospectiva con los datos disponibles (2021-01-01 a 2026-12-18); no es una predicción ni una recomendación. La muestra es corta y puede no repetirse. No incluye precios de activos: esa fuente de cierre quedó fuera del MVP (D-04).

## 7. Para tu decisión (sin consejos)

1. ¿Qué está pasando y qué tan frágil es el sistema? (mirá la luz, el estado global, el eslabón más débil y el bloque de vulnerabilidad).
2. ¿Mi exposición actual aguanta si esto se deteriora? (el sistema no decide por vos ni te dice qué hacer).
3. ¿Qué condición concreta me haría cambiar de postura? (definila de antemano por escrito, no después de un movimiento).

Estas preguntas son para tu decisión personal. El informe no recomienda comprar ni vender.

## 8. Mini-ejercicio y cierre

### Mini-ejercicio (respuestas ocultas)

<details>
<summary>[nuevo] ¿Por qué China no entra al estado global?</summary>

Respuesta: Porque es un satélite de contexto: el estado global usa los cinco eslabones de EE.UU. y China se informa aparte.

</details>

<details>
<summary>[repaso] ¿Qué significa NFCI positivo?</summary>

Respuesta: Que las condiciones financieras están más tensas que en su promedio histórico.

</details>

### Glosario acumulado

- **Liquidez**: Es la facilidad para conseguir dinero efectivo cuando se necesita. En este sistema se mira la liquidez del sistema financiero de EE.UU. como el agua de un acueducto: el nivel del tanque y la presión en las cañerías finas.
- **Liquidez neta**: Es el agua disponible en el tanque: balance total de la Fed (WALCL) menos la cuenta del Tesoro (TGA) y menos el colchón de rebose (ON RRP). Se calcula como WALCL - ON RRP - TGA, en millones de USD.
- **Balance de la Fed (WALCL)**: Es el tamaño total del balance de la Reserva Federal (sus activos y pasivos), que se publica semanalmente en el reporte H.4.1. En este sistema se mide en millones de USD y se conoce el jueves a las 16:30 ET.
- **Reservas bancarias**: Es el dinero que los bancos tienen depositado en la Reserva Federal (serie WRESBAL). Es el nivel de agua que de verdad llega a los bancos para operar y liquidar pagos.
- **Cuenta del Tesoro (TGA)**: Es la cuenta que el Tesoro de EE.UU. tiene en la Reserva Federal (serie WTREGEN). Cuando sube, se lleva reservas bancarias; cuando baja, las devuelve.
- **Colchón de rebose (ON RRP)**: Es la ventanilla donde los fondos de dinero pueden dejar su efectivo sobrante en la Fed (serie RRPONTSYD). Funciona como un colchón que absorbe exceso de liquidez; si está cerca de cero, el sistema queda sin ese amortiguador.
- **TGA**: Sigla de la Cuenta del Tesoro de EE.UU. en la Reserva Federal; ver la entrada completa en "Cuenta del Tesoro (TGA)".
- **ON RRP**: Sigla de la ventanilla de reverse repo overnight de la Fed; ver "Colchón de rebose (ON RRP)".
- **SRP**: Sigla de la Standing Repo Facility (ventanilla de repos de pie de la Fed); ver "SRP/SRF".
- **FUENTE**: Primer eslabón del acueducto: el tanque de liquidez neta y las reservas bancarias.
- **Transmisión**: Es la proporción de la liquidez neta que efectivamente llega a las reservas bancarias: WRESBAL dividido por la liquidez neta. Si baja, el agua del tanque no está llegando a los bancos.
- **FONDEO**: Es el eslabón de la plomería fina: cuánto cuesta y cuán fácil es conseguir efectivo a un día (overnight) y cuánto colchón queda disponible.
- **Repo**: Es un préstamo de muy corto plazo (normalmente de un día) con un bono como garantía. Visto desde quien presta el dinero se llama reverse repo.
- **SOFR**: Es la tasa de interés del repo overnight garantizado en EE.UU. (Secured Overnight Financing Rate). Mide el precio del dinero a un día con garantía; se publica al día hábil siguiente alrededor de las 08:00 ET.
- **EFFR**: Es la tasa efectiva de fondos federales: el interés promedio que se cobran los bancos entre sí por prestarse reservas a un día. Se publica al día hábil siguiente.
- **IORB**: Es la tasa que la Reserva Federal paga a los bancos por sus reservas depositadas en la Fed (Interest on Reserve Balances). Funciona como piso de las tasas de fondeo.
- **SRP/SRF**: Es la ventanilla de repos de pie de la Reserva Federal de Nueva York: la Fed presta efectivo contra bonos cuando el mercado de repo se tensa. Se mide el monto aceptado por día y su promedio de 4 semanas.
- **Presión de fondeo**: Es la señal de que conseguir efectivo a un día se está poniendo difícil o caro. En este sistema se mira como SOFR - IORB y EFFR - IORB en puntos base: positivo significa presión por encima del piso.
- **Puntos base (pb)**: Es una centésima de punto porcentual (0.01 puntos porcentuales). Se usa para medir diferencias entre tasas sin confundirlas con puntos porcentuales enteros.
- **Percentil de salud**: Es la posición de un indicador dentro de su propia historia, de 0 a 1: valores bajos indican salud mala y valores altos salud buena. Un percentil de 0.15 significa que el indicador está peor que el 85% de su historia.
- **Eslabón**: Es cada tramo del mapa del acueducto: FUENTE, FONDEO, CONDUCTOS, BANCOS y MERCADOS; CHINA es un satélite separado. Cada eslabón agrupa indicadores relacionados.
- **Estado del eslabón**: Es la lectura cualitativa del eslabón según su percentil: SANO (>=0.40), ATENCION (>=0.25), ESTRES (>=0.10) o CRISIS (<0.10).
- **Peor manda**: Regla de agregación por la cual el estado de un eslabón lo define su peor indicador, sin promedios ponderados. Sirve para que una pieza rota no se esconda.
- **Semáforo anti-escondite**: Es la luz del sistema (ROJA, AMARILLA o VERDE). No puede estar VERDE si algún eslabón está en atención o peor; la luz ROJA aparece si el mínimo de percentiles baja de 0.20 o si el estado global es estrés o crisis.
- **Ventana móvil**: Es el periodo reciente que se usa para ubicar un indicador dentro de su historia (en este sistema, hasta 260 semanas o 5 años, con un mínimo de 130 semanas válidas).
- **Doble capa**: Es el uso de dos percentiles: primero el percentil de salud de cada indicador en su propia historia y luego el percentil histórico del peor indicador del eslabón dentro de una ventana móvil.
- **Vulnerabilidad**: Es lo que mide cuánto colchón y margen queda para absorber un golpe. Se muestra aparte del estado, sin convertirse en un puntaje único.
- **CONDUCTOS**: Es el eslabón de tasas de interés y crédito: la dirección de la Fed, la curva de tasas del Tesoro y el spread de crédito corporativo.
- **DFF**: Es la tasa efectiva diaria de fondos federales (Fed Funds). Su cambio en 26 semanas indica si la Fed está subiendo o bajando tasas.
- **Curva 10y-2y**: Es la diferencia entre la tasa del Tesoro a 10 años y la tasa a 2 años (DGS10 - DGS2). Una curva plana o invertida señala estrechez en las condiciones de tasas.
- **Spread de crédito (BAA10Y)**: Es la diferencia entre el rendimiento de bonos corporativos BAA y el bono del Tesoro a 10 años. Si sube, el mercado cobra más por prestar a empresas.
- **BANCOS**: Es el eslabón del crédito bancario: cuánto prestan los bancos y si están endureciendo las condiciones para dar crédito.
- **TOTLL**: Son los préstamos totales de los bancos comerciales en EE.UU. (serie H.8), publicados semanalmente. Se usa el cambio en 4 semanas para ver si el crédito crece o se frena.
- **SLOOS**: Es la encuesta de la Fed sobre estándares de préstamo (Senior Loan Officer Opinion Survey). En este sistema se mide el porcentaje neto de bancos que endurecen el crédito.
- **MERCADOS**: Es el eslabón de condiciones financieras y posicionamiento: tensión en los mercados, volatilidad y posición de los fondos en el S&P 500.
- **NFCI**: Es el Índice Nacional de Condiciones Financieras del Banco de la Reserva Federal de Chicago. Valores positivos indican condiciones más tensas; negativos, más holgadas.
- **VIX**: Es el índice de volatilidad implícita del mercado de opciones del S&P 500 (VIX de cierre). Si sube, el mercado cobra más por cubrirse del riesgo.
- **COT**: Es el reporte de posicionamiento de la CFTC (Commitments of Traders) en futuros del S&P 500. Muestra cuántos contratos netos tienen los fondos apalancados y las gestoras. Se publica los viernes a las 15:30 ET con datos del martes.
- **CHINA satélite**: Es un eslabón satélite, separado del índice global de EE.UU.: mira crédito total, reservas internacionales, tipo de cambio del yuan y precios inmobiliarios de China.
- **Point-in-time (PIT)**: Disciplina de usar cada dato solo desde la fecha y hora en que se conoció. Este sistema guarda la fecha de observación, la fecha de publicación y la hora de conocimiento.
- **Fuente oficial gratuita**: Solo se usan series publicadas por instituciones oficiales (Reserva Federal, NY Fed, Tesoro, CFTC, BIS, FMI) disponibles sin costo. No se compra data propietaria.
- **Umbral de estado**: Son los cortes numéricos que convierten un percentil en estado: 0.40 para SANO, 0.25 para ATENCION y 0.10 para ESTRES; por debajo de 0.10 es CRISIS.
- **Tendencia**: Es la comparación del percentil del eslabón contra el de hace 12 semanas. Si sube 0.10 o más se marca "mejorando"; si baja 0.10 o más, "deteriorando"; si no, "estable".
- **Cobertura**: Es el registro visible de qué series entran, desde qué fuente, con qué última fecha de observación y fecha de conocimiento, y qué límites quedan declarados.

### Cobertura y fuentes (último corte)

Solo fuentes oficiales y gratuitas. Cada serie muestra su última observación, la fecha y hora en que se conoció (hora de Nueva York, ET) y su antigüedad.

<details>
<summary>Tabla de cobertura (serie, fuente, observación, conocido, unidades)</summary>

| Serie | Fuente | Última observación | Conocido en | Antigüedad (días) | Unidades del panel | Notas |
|---|---|---|---|---|---|---|
| SOFR | FRED (St. Louis Fed) / Reserva Federal de Nueva York | 2026-12-17 | 2026-12-18 08:00 ET | 1 | porcentaje |  |
| EFFR | FRED (St. Louis Fed) / Reserva Federal | 2026-12-17 | 2026-12-18 08:00 ET | 1 | porcentaje |  |
| IORB | FRED (St. Louis Fed) / Reserva Federal | 2026-12-17 | 2026-12-18 08:00 ET | 1 | porcentaje |  |
| WALCL | FRED (St. Louis Fed) / Reserva Federal (H.4.1) | 2026-12-16 | 2026-12-17 16:30 ET | 2 | millones de USD | H.4.1 miércoles → jueves 16:30 ET; vintage |
| WRESBAL | FRED (St. Louis Fed) / Reserva Federal (H.4.1) | 2026-12-16 | 2026-12-17 16:30 ET | 2 | millones de USD | H.4.1 miércoles → jueves 16:30 ET; Unidades normalizadas por versión |
| WTREGEN | FRED (St. Louis Fed) / Reserva Federal (H.4.1) | 2026-12-16 | 2026-12-17 16:30 ET | 2 | millones de USD | H.4.1 miércoles → jueves 16:30 ET; Unidades normalizadas por versión |
| RRPONTSYD | FRED (St. Louis Fed) / Reserva Federal de Nueva York | 2026-12-18 | 2026-12-18 16:30 ET | 0 | millones de USD (crudo en miles de millones de USD × 1000) | Corte mismo día 16:30 ET |
| DFF | FRED (St. Louis Fed) / Reserva Federal | 2026-12-17 | 2026-12-18 16:30 ET | 1 | porcentaje | Lag 1 día hábil 16:30 ET |
| DGS10 | FRED (St. Louis Fed) / Reserva Federal (H.15) | 2026-12-17 | 2026-12-18 16:30 ET | 1 | porcentaje | Lag 1 día hábil 16:30 ET |
| DGS2 | FRED (St. Louis Fed) / Reserva Federal (H.15) | 2026-12-17 | 2026-12-18 16:30 ET | 1 | porcentaje | Lag 1 día hábil 16:30 ET |
| TOTLL | FRED (St. Louis Fed) / Reserva Federal (H.8) | 2026-12-09 | 2026-12-18 16:15 ET | 9 | millones de USD (crudo en miles de millones de USD × 1000) | H.8 con realtime ALFRED (sin lookahead) |
| DRTSCILM | FRED (St. Louis Fed) / Reserva Federal (SLOOS) | 2026-10-01 | 2026-11-15 16:30 ET | 78 | porcentaje neto |  |
| NFCI | FRED (St. Louis Fed) / Banco de la Reserva Federal de Chicago | 2026-12-11 | 2026-12-16 08:30 ET | 7 | índice | Vintage + lag 3 días hábiles 08:30 ET |
| VIXCLS | FRED (St. Louis Fed) / Cboe | 2026-12-17 | 2026-12-17 16:30 ET | 1 | índice | Mismo día 16:30 ET |
| BAA10Y | FRED (St. Louis Fed) / Reserva Federal (H.15) | 2026-12-17 | 2026-12-18 16:30 ET | 1 | puntos porcentuales | Lag 1 día hábil 16:30 ET |
| TRESEGCNM052N | FRED (St. Louis Fed) / Fondo Monetario Internacional | 2026-06-01 | 2026-07-27 16:30 ET | 200 | millones de USD | Realtime FMI; Unidades normalizadas por versión |
| DEXCHUS | FRED (St. Louis Fed) / Reserva Federal (H.10) | 2026-12-11 | 2026-12-14 16:30 ET | 7 | yuanes por USD | H.10 realtime + vintage |
| QCNCAM770A | FRED (St. Louis Fed) / Banco de Pagos Internacionales (BIS) | 2026-04-01 | 2026-12-07 16:30 ET | 261 | porcentaje del PIB | BIS realtime + vintage (publicación tardía) |
| QCNR628BIS | FRED (St. Louis Fed) / Banco de Pagos Internacionales (BIS) | 2026-04-01 | 2026-10-29 16:30 ET | 261 | índice 2010=100 | BIS realtime + vintage (publicación tardía) |
| SOFR_NYFED | Reserva Federal de Nueva York | 2026-12-17 | 2026-12-18 08:00 ET | 1 | miles de millones de USD (volumen) | Tasa verificada contra FRED; volumen solo contexto |
| SRP_SRF | Reserva Federal de Nueva York | 2026-12-18 | 2026-12-18 13:45 ET | 0 | millones de USD | Solo operaciones Repo (SRP/SRF); Reverse Repo excluido; filtro en codigo |
| CO_OpenInterest | CFTC (TFF Futures Only, S&P 500 Consolidated) | 2026-12-16 | 2026-12-18 15:30 ET | 2 | contratos | Observado martes; conocido viernes 15:30 ET; fechas atipicas permitidas en dia habil |
| CO_AssetMgr_Net | CFTC (TFF Futures Only, S&P 500 Consolidated) | 2026-12-16 | 2026-12-18 15:30 ET | 2 | contratos | Observado martes; conocido viernes 15:30 ET; fechas atipicas permitidas en dia habil |
| CO_LevFunds_Net | CFTC (TFF Futures Only, S&P 500 Consolidated) | 2026-12-16 | 2026-12-18 15:30 ET | 2 | contratos | Observado martes; conocido viernes 15:30 ET; fechas atipicas permitidas en dia habil |

</details>

### Límites declarados

- **MOVE (ICE BofA):** Excluido: índice propietario, no está en FRED; no se usa Yahoo ^MOVE. Proxy candidato (no incluido): volatilidad realizada con DGS10/DGS2.
- **Haircuts / multiplicador del colateral EE.UU.:** No hay serie pública gratuita completa; no se mide directo. Se usan proxies oficiales gratuitos (SOFR−IORB, SRP, ON RRP, etc.).
- **TGA diario (DTS del Tesoro):** Fuera del MVP: la API Fiscal Data no conserva vintages históricos verificables point-in-time; se usa WTREGEN semanal con vintages.
- **Precios de cierre para destinos (SPY, QQQ, SMH, BTC, GLD):** Fuera del MVP: Yahoo no es fuente oficial ni PIT verificable (puede dar intradía); falta validar fuente de cierre.
- **Historia previa a 2021:** La calibración arranca el 2021-01-01; no se empalman series viejas. El diagnóstico global empieza cuando todas las ventanas están completas.
- **Candidatos gratuitos en backlog:** Volatilidad realizada (DGS10/DGS2), DTWEXBGS, HY OAS (índice ICE en FRED), refinanciamiento Tesoro: pendientes de admisión.
- **COT CFTC:** Fechas atípicas lunes/miércoles en feriados/retrasos; contrato: solo días hábiles, known_at = viernes siguiente 15:30 ET.
- **SRP/SRF NY Fed:** El filtro operationType de la URL es no-op; se filtra en código. Se suman operaciones Repo del día (mañana y tarde); Reverse Repo excluido.

</details>
