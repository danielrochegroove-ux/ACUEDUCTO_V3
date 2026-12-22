# ACUEDUCTO v3 — Informe-clase semanal

Corte: 2026-12-18 16:30 ET · Ciclo semanal: lección 11 de 12 (CHINA satélite: crédito, yuan, reservas e inmobiliario) · Documento reproducible por corte (sin marca de ejecución).

## 1. Resumen en 60 segundos

Corte: 2026-12-18 16:30 ET · Lección 11 de 12 · Estado: CRISIS / luz ROJA.

Luz **ROJA** · Estado global **CRISIS** (percentil calibrado 6.5% del índice global) · Eslabón más débil: **FUENTE** · Pieza más débil: Llegada a reservas bancarias (FUENTE_transmision).

- **Qué pasó:** Sin cambio de luz ni de estado global; el **eslabón** que más se movió en la semana fue **FUENTE** (percentil de 10.0% a 0.6%).
- **Qué no cambió:** No cambiaron la luz (ROJA) ni el estado global (CRISIS); 4 de 5 eslabones mantuvieron su estado.
- **Qué vigilar:** Vigilar el eslabón FUENTE (peor pieza: Llegada a **reservas bancarias** (FUENTE_transmision)) y la **vulnerabilidad** activa: Colchón **ON RRP** cerca de cero/agotado: 0.4% de su máximo histórico; **TGA** subiendo en 4 semanas (32,089 M USD) con reservas cayendo (-82,317 M USD); Fed apretando (**DFF** +0.51 pp en 26 semanas) con colchón bajo; Uso del **SRP** creciendo: promedio 4s 5,451.5 M USD vs 9.2 M USD hace 4 semanas (último día 1,002 M USD; pico diario en las últimas 4 semanas 41,668 M USD el 2026-11-30); Presión **SOFR**-**IORB** en percentil alto de su historia (percentil 91%).

Lectura actual, no consejo: este informe no recomienda comprar ni vender.

<details>
<summary>Clase completa (secciones 2 a 8)</summary>

## 2. Repaso relámpago

### Conceptos que repasamos hoy

- **Lección 10 — MERCADOS: NFCI, VIX y COT:** **MERCADOS**: ESTRES (21.5%); **VIX** 17.39.
- **Lección 8 — CONDUCTOS: tasa de la Fed, curva y crédito:** **CONDUCTOS**: ATENCION (25.6%); DFF 26s +0.51 pp.

### Cómo cambió la lectura desde el viernes pasado

- Luz: ROJA (sin cambio).
- Estado global: CRISIS (sin cambio).
- Percentil global: 9.5% -> 6.5%.
- Eslabón más débil: FONDEO -> FUENTE.

## 3. Concepto nuevo de la semana

### Semana 11 de 12: CHINA satélite: crédito, yuan, reservas e inmobiliario

**Qué es:** China se mira como satélite, separado del estado global de EE.UU.: crédito total como porcentaje del PIB, reservas internacionales, tipo de cambio del yuan y precios inmobiliarios reales.

**Cómo se calcula:** Cambios a 52 semanas del crédito y del inmobiliario, cambio a 52 semanas de reservas y cambio a 26 semanas del yuan (DEXCHUS). Se aplican las fuentes realtime y vintages; no se rellena con lags fijos cuando la fuente publica tarde.

**Qué NO es:** No es un eslabón del semáforo global ni una predicción de lo que hará el mercado chino; es un viento de contexto que puede estar a favor, **neutro** o en **contra**.

**Ejemplo con el dato de hoy:** Crédito China 303.8 % del PIB (cambio 52 semanas +10.0 pp); reservas 3,482,386 M USD (dato observado 2026-06-01, conocido 2026-07-27: atrasado; cambio 52 semanas +97,748 M USD); yuan 6.6808 yuan/USD (cambio 26 semanas -0.0818 yuan/USD); inmobiliario 84.37 (cambio 52 semanas -6.31 puntos); CHINA está NEUTRO (36.1%).

**Dónde vive en el mapa:** Satélite: se muestra al final de la foto, fuera del **índice global** de EE.UU.

## 4. Foto del sistema

### FUENTE · CRISIS

Estado **CRISIS** · percentil 0.6% · **tendencia** estable. Peor pieza: Llegada a reservas bancarias (FUENTE_transmision), **percentil de salud** 0.6%, conocido 2026-12-17 16:30 ET.

El tanque: cuánta **liquidez neta** hay y cuánto de eso llega de verdad a las reservas de los **bancos**. Si el tanque baja o la **transmisión** se cae, los bancos sienten el golpe.

<details>
<summary>Detalle técnico de FUENTE</summary>

| Indicador | Valor | Conocido | Percentil de salud | Estado | Qué mide |
|---|---|---|---|---|---|
| Cambio de liquidez neta (4 semanas) | -33,402 M USD | 2026-12-17 16:30 ET | 40.4% | SANO | Cambio en 4 semanas de la liquidez neta (WALCL - RRP - TGA), en millones de USD. WALCL, TGA y reservas son del mismo miércoles del H.4.1 y el ON RRP es de ese mismo miércoles. Si baja, el tanque se vacía. |
| Llegada a reservas bancarias | 0.502 (50.2%) | 2026-12-17 16:30 ET | 0.6% | CRISIS | Reservas bancarias (nivel del miércoles) divididas por liquidez neta (WRBWFRBL / (WALCL - RRP - TGA)). |
| Drenaje del Tesoro (TGA, 4 semanas) | 32,089 M USD | 2026-12-17 16:30 ET | 37.8% | ATENCION | Cambio en 4 semanas de la cuenta del Tesoro (TGA, nivel del miércoles), en millones de USD. Si sube, chupa reservas. |
| Nivel del ON RRP (contexto/vulnerabilidad) | 9,871 M USD | 2026-12-16 16:30 ET | contexto | contexto | Saldo del ON RRP en millones de USD. Es el colchón de rebose; se evalúa como vulnerabilidad, no como puntaje lineal. |

</details>

### FONDEO · CRISIS

Estado **CRISIS** · percentil 3.9% · tendencia estable. Peor pieza: Uso del **SRP/SRF** (promedio 4 semanas) (FONDEO_srp_prom_4s), percentil de salud 3.9%, conocido 2026-12-18 13:45 ET.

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

### CONDUCTOS · ATENCION

Estado **ATENCION** · percentil 25.6% · tendencia deteriorando. Peor pieza: Dirección de la Fed (26 semanas) (CONDUCTOS_fed_26s), percentil de salud 25.6%, conocido 2026-12-18 16:30 ET.

Tasas y crédito: si la Fed aprieta (DFF en 26 semanas), cómo está la **curva 10y-2y** y cuánto cobra el mercado por prestar a empresas (BAA10Y).

<details>
<summary>Detalle técnico de CONDUCTOS</summary>

| Indicador | Valor | Conocido | Percentil de salud | Estado | Qué mide |
|---|---|---|---|---|---|
| Dirección de la Fed (26 semanas) | +0.51 pp | 2026-12-18 16:30 ET | 25.6% | ATENCION | Cambio en 26 semanas de la tasa efectiva de fondos federales (DFF), en puntos porcentuales. Si sube, la Fed aprieta. |
| Curva de tasas 10y-2y | +0.18 pp | 2026-12-18 16:30 ET | 42.8% | SANO | Diferencia entre la tasa del Tesoro a 10 años y a 2 años (DGS10 - DGS2), en puntos porcentuales. Curva plana/invertida es señal de estrechez. |
| Spread de crédito BAA | +1.59 pp | 2026-12-18 16:30 ET | 78.0% | SANO | Diferencia entre el rendimiento corporativo BAA y el Tesoro a 10 años (BAA10Y), en puntos porcentuales. Si sube, el crédito se estresa. |

</details>

### BANCOS · ATENCION

Estado **ATENCION** · percentil 27.1% · tendencia mejorando. Peor pieza: Desincronización reservas-préstamos (8 semanas) (BANCOS_desincronia_8s), percentil de salud 27.1%, conocido 2026-12-18 16:15 ET.

Crédito bancario: si los préstamos crecen (**TOTLL**), si los bancos endurecen estándares (**SLOOS**) y si reservas y préstamos se mueven sincronizados.

<details>
<summary>Detalle técnico de BANCOS</summary>

| Indicador | Valor | Conocido | Percentil de salud | Estado | Qué mide |
|---|---|---|---|---|---|
| Sincronía reservas-préstamos (52 semanas) | -0.157 | 2026-12-18 16:15 ET | 31.8% | ATENCION | Correlación móvil de 52 semanas entre el cambio en 4 semanas de reservas (WRBWFRBL, nivel del miércoles) y el cambio en 4 semanas de préstamos bancarios (TOTLL). |
| Desincronización reservas-préstamos (8 semanas) | 0.078 | 2026-12-18 16:15 ET | 27.1% | ATENCION | Caída de la sincronía reservas-préstamos en 8 semanas: correlación de hace 8 semanas menos la correlación actual. Si sube, se desacoplan. |
| Crecimiento de préstamos (4 semanas) | 80,324 M USD | 2026-12-18 16:15 ET | 73.9% | SANO | Cambio en 4 semanas de los préstamos totales de los bancos (TOTLL), en millones de USD. |
| Bancos endureciendo crédito (SLOOS) | 1.7% | 2026-11-02 14:00 ET | 69.4% | SANO | Porcentaje neto de bancos que endurecieron estándares de crédito (DRTSCILM). Si sube, prestan menos. |

</details>

### MERCADOS · ESTRES

Estado **ESTRES** · percentil 21.5% · tendencia estable. Peor pieza: Tensión financiera subiendo (8 semanas) (MERCADOS_nfci_vel_8s), percentil de salud 21.5%, conocido 2026-12-16 08:30 ET.

Condiciones financieras y posicionamiento: tensión (**NFCI** y su cambio en 8 semanas), volatilidad (VIX) y posición neta de fondos apalancados y gestoras en el S&P 500 (**COT**).

<details>
<summary>Detalle técnico de MERCADOS</summary>

| Indicador | Valor | Conocido | Percentil de salud | Estado | Qué mide |
|---|---|---|---|---|---|
| Condiciones financieras (NFCI) | -0.433 | 2026-12-16 08:30 ET | 29.1% | ATENCION | Índice nacional de condiciones financieras de Chicago. Positivo = más tenso. |
| Tensión financiera subiendo (8 semanas) | 0.063 | 2026-12-16 08:30 ET | 21.5% | ESTRES | Cambio en 8 semanas del NFCI. Si sube, las condiciones se tensan. |
| Volatilidad (VIX) | 17.390 | 2026-12-18 16:30 ET | 52.7% | SANO | Índice VIX de cierre. Si sube, el mercado cobra más por el riesgo. |
| Posicionamiento institucional (4 semanas) | 67,713 contratos | 2026-12-18 15:30 ET | 88.9% | SANO | Cambio en 4 semanas de la posición neta de fondos apalancados en el S&P 500 Consolidated (COT de la CFTC). Si baja, se están desarmando. |
| Posicionamiento de gestoras de activos (4 semanas, contexto) | -4,270 contratos | 2026-12-18 15:30 ET | contexto | contexto | Cambio en 4 semanas de la posición neta de Asset Managers en el S&P 500 Consolidated (COT de la CFTC). Contexto. |

</details>

### CHINA · NEUTRO

Estado **NEUTRO** · percentil 36.1% · tendencia deteriorando. Peor pieza: Inmobiliario chino (cambio anual) (CHINA_inmob_52s), percentil de salud 36.1%, conocido 2026-10-29 16:30 ET.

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

Cada eslabón usa la salud de su peor indicador (pieza rota) y se muestra aparte. El estado y la luz global usan un índice calibrado: promedio de la salud de los 5 eslabones, con percentil PIT y frecuencias objetivo; la luz tiene tope: no puede estar VERDE si algún eslabón está en CRISIS (el tope es solo para CRISIS, no para ESTRES, de forma deliberada para no volver a saturar la luz). La vulnerabilidad se muestra aparte y nunca se convierte en un puntaje único.

| Eslabón | Estado | Percentil | Tendencia | Peor pieza |
|---|---|---|---|---|
| FUENTE | CRISIS | 0.6% | estable | Llegada a reservas bancarias (FUENTE_transmision) |
| FONDEO | CRISIS | 3.9% | estable | Uso del SRP/SRF (promedio 4 semanas) (FONDEO_srp_prom_4s) |
| CONDUCTOS | ATENCION | 25.6% | deteriorando | Dirección de la Fed (26 semanas) (CONDUCTOS_fed_26s) |
| BANCOS | ATENCION | 27.1% | mejorando | Desincronización reservas-préstamos (8 semanas) (BANCOS_desincronia_8s) |
| MERCADOS | ESTRES | 21.5% | estable | Tensión financiera subiendo (8 semanas) (MERCADOS_nfci_vel_8s) |
| CHINA | NEUTRO | 36.1% | deteriorando | Inmobiliario chino (cambio anual) (CHINA_inmob_52s) |

Hoy: luz **ROJA**, estado global **CRISIS** (6.5%), eslabón más débil **FUENTE**, pieza más débil Llegada a reservas bancarias (FUENTE_transmision). Lleva 13 semanas en el estado global actual y 1 semana con el mismo eslabón débil. Tendencia global: estable.

Regla del eslabón: en cada eslabón manda su peor indicador. Por ejemplo, en **FONDEO** la salud directa es 3.9%; hoy el eslabón más débil es FUENTE (salud 0.6%). La **doble capa** histórica quedó como variante de sensibilidad y su contraste con la regla base está documentado en outputs/sensibilidad.md.

### Qué cambiaría la lectura

Hoy la luz es ROJA: el estado global es CRISIS (percentil calibrado 6.5% del índice global).

Para dejar de estar en ROJA, el percentil calibrado del índice global debe llegar a 25.0% (0.25) (estado ATENCION o mejor); para VERDE debe llegar a 50.0% (0.50) (estado SANO) y ningún eslabón puede estar en CRISIS. Hoy el percentil global es 6.5% y el estado es CRISIS.

La lectura ya está en CRISIS, el nivel máximo de alerta (percentil calibrado 6.5%); para salir de CRISIS el percentil debe subir a 10.0% (0.10). El eslabón más débil hoy es FUENTE.

### Vulnerabilidad (aparte del estado, sin puntaje único)

- Colchón ON RRP cerca de cero/agotado: 0.4% de su máximo histórico.
- TGA subiendo en 4 semanas (32,089 M USD) con reservas cayendo (-82,317 M USD).
- Fed apretando (DFF +0.51 pp en 26 semanas) con colchón bajo.
- Uso del SRP creciendo: promedio 4s 5,451.5 M USD vs 9.2 M USD hace 4 semanas (último día 1,002 M USD; pico diario en las últimas 4 semanas 41,668 M USD el 2026-11-30).
- Presión SOFR-IORB en percentil alto de su historia (percentil 91%).

| Bandera de vulnerabilidad | Valor |
|---|---|
| Colchón ON RRP (% del máximo histórico) | 0.4% |
| Colchón ON RRP agotado (<5%) | sí |
| Drenaje TGA con reservas cayendo (4s) | sí |
| Fed apretando con colchón bajo | sí |
| Presión SOFR-IORB (percentil histórico) | 91% |
| Uso del SRP creciendo (promedio 4s) | sí |

### Prueba de transmisión (contexto)

La razón actual reservas/**liquidez** neta es 0.502 (salud 0.6%); la alternativa reservas/activos bancarios (misma fecha del H.8) es 0.115 (salud 5.5%, también CRISIS). Ambas caen con el tiempo y quedan en percentil bajo. La correlación entre ambas (0.919) no se usa como prueba porque dos series con tendencia suelen correlacionar solas; este chequeo no confirma que la razón actual sea solo un artefacto de deriva (ver ANALISIS_TRANSMISION.md).

## 6. Historia, no bola de cristal

Semanas con el mismo estado global que hoy (CRISIS) desde 2021-01-01, con al menos 4 semanas posteriores para medir el resultado.

Resultado medido: cambio de la liquidez neta en las 4 semanas siguientes, en millones de USD (M USD).

Resultado histórico (todas las épocas): 18 semanas con estado CRISIS y resultado posterior; mediana -4,666 M USD; 50% de los cambios fueron negativos.

Base de comparación (todas las semanas diagnosticadas): 115 semanas con resultado posterior; mediana +7,526 M USD; 47% de los cambios fueron negativos. La racha actual de CRISIS aporta 9 de las 18 semanas con resultado: la muestra es chica.

Frecuencias realizadas en el histórico PIT (119 semanas): CRISIS 18.5%, ESTRES 14.3%, ATENCION 15.1%, SANO 52.1% vs objetivo CRISIS 10%, ESTRES 15%, ATENCION 25%, SANO 50%. Detalle por época en outputs/sensibilidad.md.

| Época | n (semanas) | Episodios (rachas) | Ventanas 4s sin solape | Mediana del cambio | % negativos |
|---|---|---|---|---|---|
| Todas las épocas | 18 | 5 | 6 | -4,666 M USD | 50% |
| 2021-2022 | sin diagnóstico | sin diagnóstico | sin diagnóstico | sin diagnóstico | sin diagnóstico |
| 2023-2024 | 0 | 0 | 0 | sin casos | sin casos |
| 2025-2026 | 18 | 5 | 6 | -4,666 M USD | 50% |

Las semanas pueden solaparse porque cada una mide las 4 semanas siguientes. Los episodios son rachas de semanas consecutivas con el mismo estado; las ventanas sin solape son bloques de 4 semanas que no se pisan. Si una época no tiene diagnóstico válido, se muestra 'sin diagnóstico' (no es que no hubiera estrés).

Esto es historia retrospectiva con los datos disponibles (2021-01-01 a 2026-12-18); no es una predicción ni una recomendación. La muestra es corta y puede no repetirse. No incluye precios de activos: esa fuente de cierre quedó fuera del MVP (D-04).

## 7. Para tu decisión (sin consejos)

1. ¿Qué está pasando y qué tan frágil es el sistema? (mira la luz, el estado global, el eslabón más débil y el bloque de vulnerabilidad).
2. ¿Mi exposición actual aguanta si esto se deteriora? (el sistema no decide por ti ni te dice qué hacer).
3. ¿Qué condición concreta me haría cambiar de postura? (defínela de antemano por escrito, no después de un movimiento).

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
- **Reservas bancarias**: Es el dinero que los bancos tienen depositado en la Reserva Federal (serie WRBWFRBL, nivel del miércoles del H.4.1). Es el nivel de agua que de verdad llega a los bancos para operar y liquidar pagos.
- **Cuenta del Tesoro (TGA)**: Es la cuenta que el Tesoro de EE.UU. tiene en la Reserva Federal (serie WDTGAL, nivel del miércoles del H.4.1). Cuando sube, se lleva reservas bancarias; cuando baja, las devuelve.
- **Colchón de rebose (ON RRP)**: Es la ventanilla donde los fondos de dinero pueden dejar su efectivo sobrante en la Fed (serie RRPONTSYD). Funciona como un colchón que absorbe exceso de liquidez; si está cerca de cero, el sistema queda sin ese amortiguador.
- **TGA**: Sigla de la Cuenta del Tesoro de EE.UU. en la Reserva Federal; ver la entrada completa en "Cuenta del Tesoro (TGA)".
- **ON RRP**: Sigla de la ventanilla de reverse repo overnight de la Fed; ver "Colchón de rebose (ON RRP)".
- **SRP**: Sigla de la Standing Repo Facility (ventanilla de repos de pie de la Fed); ver "SRP/SRF".
- **FUENTE**: Primer eslabón del acueducto: el tanque de liquidez neta y las reservas bancarias.
- **Transmisión**: Es la proporción de la liquidez neta que efectivamente llega a las reservas bancarias: WRBWFRBL (nivel del miércoles) dividido por la liquidez neta. Si baja, el agua del tanque no está llegando a los bancos.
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
- **Índice global**: Es el promedio simple de la salud de los cinco eslabones de EE.UU. (cada eslabón usa la salud de su peor indicador). Su percentil calibrado, calculado solo con historia pasada, define el estado global y la luz; es distinto del peor indicador, que se sigue mostrando como "pieza rota".
- **Semáforo anti-escondite**: Es la luz del sistema (ROJA, AMARILLA o VERDE), derivada del estado global calibrado: ROJA si el estado global es ESTRES o CRISIS, AMARILLA si es ATENCION y VERDE si es SANO. Tiene tope: no puede estar VERDE si algún eslabón está en CRISIS (el tope es solo para CRISIS, no para ESTRES: incluirlo dejaría la historia sin semanas VERDES). Las piezas rotas y el peor indicador se muestran aparte y no se esconden.
- **Ventana móvil**: Es el periodo reciente que se usa para ubicar un indicador dentro de su historia (en este sistema, hasta 260 semanas o 5 años, con un mínimo de 130 semanas válidas para la variante histórica de doble capa).
- **Doble capa**: Es una variante histórica de sensibilidad (no la regla base): usaba dos percentiles, primero el percentil de salud de cada indicador y luego el percentil histórico del peor indicador del eslabón dentro de una ventana móvil. La base actual usa salud directa del peor indicador y un índice global calibrado.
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
- **COT**: Es el reporte de posicionamiento de la CFTC (Commitments of Traders) en futuros del S&P 500. Muestra cuántos contratos netos tienen los fondos apalancados y las gestoras. Históricamente se publica los viernes a las 15:30 ET con datos del martes; desde el 14-dic-2026 la CFTC publica dos veces por semana: datos del lunes se conocen el miércoles 15:30 ET y datos del miércoles, el viernes 15:30 ET.
- **CHINA satélite**: Es un eslabón satélite, separado del índice global de EE.UU.: mira crédito total, reservas internacionales, tipo de cambio del yuan y precios inmobiliarios de China.
- **VIENTO_FAVOR**: Estado del satélite China cuando su percentil de salud es 0.50 o más: el contexto chino acompaña (viento a favor).
- **NEUTRO**: Estado del satélite China cuando su percentil de salud está entre 0.25 y 0.50: el contexto chino no empuja ni a favor ni en contra.
- **CONTRA**: Estado del satélite China cuando su percentil de salud es menor que 0.25: el contexto chino juega en contra.
- **Point-in-time (PIT)**: Disciplina de usar cada dato solo desde la fecha y hora en que se conoció. Este sistema guarda la fecha de observación, la fecha de publicación y la hora de conocimiento.
- **Fuente oficial gratuita**: Solo se usan series publicadas por instituciones oficiales (Reserva Federal, NY Fed, Tesoro, CFTC, BIS, FMI) disponibles sin costo. No se compra data propietaria.
- **Umbral de estado**: Son los cortes numéricos que convierten un percentil en estado. En el eslabón: 0.40 para SANO, 0.25 para ATENCION y 0.10 para ESTRES; por debajo de 0.10 es CRISIS. En el índice global calibrado: 0.50 para SANO, 0.25 para ATENCION y 0.10 para ESTRES (frecuencias objetivo: CRISIS 10%, ESTRES 15%, ATENCION 25%, SANO 50%).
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
| WALCL | FRED (St. Louis Fed) / Reserva Federal (H.4.1) | 2026-12-16 | 2026-12-17 16:30 ET | 2 | millones de USD | H.4.1 nivel del miércoles → jueves 16:30 ET; vintage; base miércoles con WDTGAL/WRBWFRBL/RRPONTSYD |
| WRBWFRBL | FRED (St. Louis Fed) / Reserva Federal (H.4.1) | 2026-12-16 | 2026-12-17 16:30 ET | 2 | millones de USD | H.4.1 nivel del miércoles → jueves 16:30 ET; vintage; misma fecha que WALCL/WDTGAL |
| WDTGAL | FRED (St. Louis Fed) / Reserva Federal (H.4.1) | 2026-12-16 | 2026-12-17 16:30 ET | 2 | millones de USD | H.4.1 nivel del miércoles → jueves 16:30 ET; vintage; misma fecha que WALCL/WRBWFRBL |
| RRPONTSYD | FRED (St. Louis Fed) / Reserva Federal de Nueva York | 2026-12-16 | 2026-12-16 16:30 ET | 2 | millones de USD (crudo en miles de millones de USD × 1000) | En FUENTE se usa el ON RRP del mismo miércoles del H.4.1 (no el del viernes); mismo día 16:30 ET |
| DFF | FRED (St. Louis Fed) / Reserva Federal | 2026-12-17 | 2026-12-18 16:30 ET | 1 | porcentaje | Lag 1 día hábil 16:30 ET |
| DGS10 | FRED (St. Louis Fed) / Reserva Federal (H.15) | 2026-12-17 | 2026-12-18 16:30 ET | 1 | porcentaje | Lag 1 día hábil 16:30 ET |
| DGS2 | FRED (St. Louis Fed) / Reserva Federal (H.15) | 2026-12-17 | 2026-12-18 16:30 ET | 1 | porcentaje | Lag 1 día hábil 16:30 ET |
| TOTLL | FRED (St. Louis Fed) / Reserva Federal (H.8) | 2026-12-09 | 2026-12-18 16:15 ET | 9 | millones de USD (crudo en miles de millones de USD × 1000) | H.8 con realtime ALFRED (sin lookahead) |
| TLAACBW027SBOG | FRED (St. Louis Fed) / Reserva Federal (H.8) | 2026-12-09 | 2026-12-18 16:15 ET | 9 | millones de USD (crudo en miles de millones de USD × 1000) | H.8 activos bancos; realtime + vintage; usado alineado (reservas misma fecha) en Transmision_activos (contexto, no puntúa) |
| DRTSCILM | FRED (St. Louis Fed) / Reserva Federal (SLOOS) | 2026-10-01 | 2026-11-02 14:00 ET | 78 | porcentaje neto |  |
| NFCI | FRED (St. Louis Fed) / Banco de la Reserva Federal de Chicago | 2026-12-11 | 2026-12-16 08:30 ET | 7 | índice | Vintage + lag 3 días hábiles 08:30 ET |
| VIXCLS | FRED (St. Louis Fed) / Cboe | 2026-12-18 | 2026-12-18 16:30 ET | 0 | índice | Mismo día 16:30 ET |
| BAA10Y | FRED (St. Louis Fed) / Reserva Federal (H.15) | 2026-12-17 | 2026-12-18 16:30 ET | 1 | puntos porcentuales | Lag 1 día hábil 16:30 ET |
| TRESEGCNM052N | FRED (St. Louis Fed) / Fondo Monetario Internacional | 2026-06-01 | 2026-07-27 16:30 ET | 200 | millones de USD | Realtime FMI; Unidades normalizadas por versión |
| DEXCHUS | FRED (St. Louis Fed) / Reserva Federal (H.10) | 2026-12-11 | 2026-12-14 16:30 ET | 7 | yuanes por USD | H.10 realtime + vintage |
| QCNCAM770A | FRED (St. Louis Fed) / Banco de Pagos Internacionales (BIS) | 2026-04-01 | 2026-12-07 16:30 ET | 261 | porcentaje del PIB | BIS realtime + vintage (publicación tardía) |
| QCNR628BIS | FRED (St. Louis Fed) / Banco de Pagos Internacionales (BIS) | 2026-04-01 | 2026-10-29 16:30 ET | 261 | índice 2010=100 | BIS realtime + vintage (publicación tardía) |
| SOFR_NYFED | Reserva Federal de Nueva York | 2026-12-17 | 2026-12-18 08:00 ET | 1 | miles de millones de USD (volumen) | Tasa verificada contra FRED; volumen solo contexto |
| SRP_SRF | Reserva Federal de Nueva York | 2026-12-18 | 2026-12-18 13:45 ET | 0 | millones de USD | Solo operaciones Repo (SRP/SRF); Reverse Repo excluido; filtro en codigo |
| CO_OpenInterest | CFTC (TFF Futures Only, S&P 500 Consolidated) | 2026-12-16 | 2026-12-18 15:30 ET | 2 | contratos | Calendario CFTC: martes->viernes 15:30 ET (historico); desde 2026-12-14 lunes->miercoles y miercoles->viernes 15:30 ET; fechas atipicas permitidas en dia habil |
| CO_AssetMgr_Net | CFTC (TFF Futures Only, S&P 500 Consolidated) | 2026-12-16 | 2026-12-18 15:30 ET | 2 | contratos | Calendario CFTC: martes->viernes 15:30 ET (historico); desde 2026-12-14 lunes->miercoles y miercoles->viernes 15:30 ET; fechas atipicas permitidas en dia habil |
| CO_LevFunds_Net | CFTC (TFF Futures Only, S&P 500 Consolidated) | 2026-12-16 | 2026-12-18 15:30 ET | 2 | contratos | Calendario CFTC: martes->viernes 15:30 ET (historico); desde 2026-12-14 lunes->miercoles y miercoles->viernes 15:30 ET; fechas atipicas permitidas en dia habil |

</details>

### Límites declarados

- **MOVE (ICE BofA):** Excluido: índice propietario, no está en FRED; no se usa Yahoo ^MOVE. Proxy candidato (no incluido): volatilidad realizada con DGS10/DGS2.
- **Haircuts / multiplicador del colateral EE.UU.:** No hay serie pública gratuita completa; no se mide directo. Se usan proxies oficiales gratuitos (SOFR−IORB, SRP, ON RRP, etc.).
- **TGA diario (DTS del Tesoro):** Fuera del MVP: la API Fiscal Data no conserva vintages históricos verificables point-in-time; se usa WDTGAL (H.4.1, nivel del miércoles) con vintages.
- **Precios de cierre para destinos (SPY, QQQ, SMH, BTC, GLD):** Fuera del MVP: Yahoo no es fuente oficial ni PIT verificable (puede dar intradía); falta validar fuente de cierre.
- **Historia previa a 2021:** La calibración arranca el 2021-01-01; no se empalman series viejas. El diagnóstico global empieza cuando todas las ventanas están completas.
- **Candidatos gratuitos en backlog:** Volatilidad realizada (DGS10/DGS2), DTWEXBGS, HY OAS (índice ICE en FRED), refinanciamiento Tesoro: pendientes de admisión.
- **COT CFTC:** Dos publicaciones semanales desde 2026-12-14: datos del lunes se conocen el miércoles 15:30 ET y los del miércoles el viernes 15:30 ET; histórico martes->viernes 15:30 ET. Solo días hábiles; panel semanal anclado a viernes.
- **SRP/SRF NY Fed:** El filtro operationType de la URL es no-op; se filtra en código. Se suman operaciones Repo del día (mañana y tarde); Reverse Repo excluido.

</details>
