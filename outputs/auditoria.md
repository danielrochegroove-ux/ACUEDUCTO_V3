# Auditoría reproducible — ACUEDUCTO v3

Generado: datos al corte 2026-12-18 (sin marca de ejecución)
Comando reproducible: `PYTHONPATH=src python3 -m acueducto_v3.auditoria`
Sin red: reconstruye desde los crudos guardados y verifica hashes, contratos y coherencia.

## Resultado global

- Controles PASS: **31** | FALLA: **0**
- Estado: **PASS**
- Panel: 311 filas × 38 columnas; hash `9c40f51063404efe…`
- Diagnóstico: hash `02294c6f217bb97f…`
- Procesados: panel=coinciden (hash=9c40f5106340…; filas=311; columnas=38); diagnostico=coinciden (hash=02294c6f217b…; filas=311; columnas=60)
- Informe-clase: md=coinciden; html=coinciden; hash md `88fc65cd6a712b85…`

## Controles

| control | estado | detalle |
|---|---|---|
| Crudo FRED SOFR: metadata/hash sin api_key | PASS | hash=c1159bd739b3…; retrieved=2026-12-21T16:10:59Z |
| Crudo FRED EFFR: metadata/hash sin api_key | PASS | hash=dc07739818f8…; retrieved=2026-12-21T16:11:01Z |
| Crudo FRED IORB: metadata/hash sin api_key | PASS | hash=2415fbf98803…; retrieved=2026-12-21T05:16:09Z |
| Crudo FRED WALCL: metadata/hash sin api_key | PASS | hash=3bd89a82f328…; retrieved=2026-12-21T05:24:25Z |
| Crudo FRED WRESBAL: metadata/hash sin api_key | PASS | hash=41d2b05608ab…; retrieved=2026-12-21T05:24:26Z |
| Crudo FRED WTREGEN: metadata/hash sin api_key | PASS | hash=270792eebe87…; retrieved=2026-12-21T05:24:26Z |
| Crudo FRED RRPONTSYD: metadata/hash sin api_key | PASS | hash=3bda58eb9b76…; retrieved=2026-12-21T05:24:27Z |
| Crudo FRED DFF: metadata/hash sin api_key | PASS | hash=59b700894629…; retrieved=2026-12-21T05:24:28Z |
| Crudo FRED DGS10: metadata/hash sin api_key | PASS | hash=478d59968e50…; retrieved=2026-12-21T05:24:29Z |
| Crudo FRED DGS2: metadata/hash sin api_key | PASS | hash=b5d361b1f2cf…; retrieved=2026-12-21T05:24:30Z |
| Crudo FRED TOTLL: metadata/hash sin api_key | PASS | hash=4fdb7e557559…; retrieved=2026-12-21T05:24:31Z |
| Crudo FRED DRTSCILM: metadata/hash sin api_key | PASS | hash=f4ddce46b673…; retrieved=2026-12-21T05:24:32Z |
| Crudo FRED NFCI: metadata/hash sin api_key | PASS | hash=b5d929c1dd45…; retrieved=2026-12-21T05:24:40Z |
| Crudo FRED VIXCLS: metadata/hash sin api_key | PASS | hash=a4f5ad9f201f…; retrieved=2026-12-21T16:12:04Z |
| Crudo FRED BAA10Y: metadata/hash sin api_key | PASS | hash=0ac6e7f6b23c…; retrieved=2026-12-21T05:24:43Z |
| Crudo FRED TRESEGCNM052N: metadata/hash sin api_key | PASS | hash=b68cc5a20f19…; retrieved=2026-12-21T05:24:43Z |
| Crudo FRED DEXCHUS: metadata/hash sin api_key | PASS | hash=b9f3e75d29ae…; retrieved=2026-12-21T05:24:44Z |
| Crudo FRED QCNCAM770A: metadata/hash sin api_key | PASS | hash=a56f73bdb102…; retrieved=2026-12-21T05:24:45Z |
| Crudo FRED QCNR628BIS: metadata/hash sin api_key | PASS | hash=72fdb379cb0d…; retrieved=2026-12-21T05:24:46Z |
| Crudo NY Fed SOFR: metadata/hash sin api_key | PASS | hash=df24d0a28109…; retrieved=2026-12-21T16:12:14Z |
| Crudo NY Fed SRP: metadata/hash sin api_key | PASS | hash=02e329d0e5fc…; retrieved=2026-12-21T16:12:16Z |
| Crudo CFTC COT: metadata/hash sin api_key | PASS | hash=34137e998b08…; retrieved=2026-12-21T05:20:15Z |
| Contrato de vintages FRED (fechas, duplicados, zona) | PASS | 19 series revisadas |
| Doble verificación SOFR FRED vs NY Fed | PASS | 1488 fechas comparadas; diferencia maxima=0 |
| Canario de futuro (datos posteriores no cambian el pasado) | PASS | TOTLL, NFCI, SOFR, QCNCAM770A (credito China) y COT al corte 2026-12-04 |
| Contrato de panel semanal (viernes, orden, sin duplicados) | PASS | 311 filas; 2021-01-08 a 2026-12-18; 38 columnas |
| Contrato de diagnostico (luz, global y eslabones al ultimo corte) | PASS | 2026-12-18: luz=ROJA global=ESTRES (14.8%); debil=FUENTE |
| Panel reconstruido coincide con data/processed | PASS | hash=9c40f5106340…; filas=311; columnas=38 |
| Diagnostico reconstruido coincide con data/processed | PASS | hash=02294c6f217b…; filas=311; columnas=60 |
| Cobertura completa (serie, fuente, unidades, fechas, hash) | PASS | 24 filas de cobertura; 3 grupos |
| Informe-clase reconstruido coincide con outputs | PASS | informe.md=coinciden; informe.html=coinciden; hash_md=88fc65cd6a71… |

## Último diagnóstico reconstruido

- Fecha: 2026-12-18 | Luz: **ROJA** | Global: **ESTRES** (14.8%)
- Eslabón más débil: **FUENTE**

## Cobertura (último corte)

Última fecha de corte del panel: 2026-12-18 16:30 ET.

| serie | eslabon | frecuencia | unidades_panel | columna_panel | ultima_observacion | conocido_en | antiguedad_dias_observacion | ultimo_valor_panel | hash_crudo |
|---|---|---|---|---|---|---|---|---|---|
| SOFR | FONDEO | diaria | porcentaje | SOFR | 2026-12-17 | 2026-12-18 08:00:00-05:00 | 1 | 4.17 | c1159bd739b3… |
| EFFR | FONDEO | diaria | porcentaje | EFFR | 2026-12-17 | 2026-12-18 08:00:00-05:00 | 1 | 4.14 | dc07739818f8… |
| IORB | FONDEO | diaria | porcentaje | IORB | 2026-12-17 | 2026-12-18 08:00:00-05:00 | 1 | 4.15 | 2415fbf98803… |
| WALCL | FUENTE | semanal | millones de USD | WALCL | 2026-12-16 | 2026-12-17 16:30:00-05:00 | 2 | 6,749,679.00 | 3bd89a82f328… |
| WRESBAL | FUENTE | semanal | millones de USD | WRESBAL | 2026-12-16 | 2026-12-17 16:30:00-05:00 | 2 | 2,995,713.00 | 41d2b05608ab… |
| WTREGEN | FUENTE | semanal | millones de USD | TGA | 2026-12-16 | 2026-12-17 16:30:00-05:00 | 2 | 849,676.00 | 270792eebe87… |
| RRPONTSYD | FUENTE | diaria | millones de USD (crudo en miles de millones de USD × 1000) | RRP | 2026-12-18 | 2026-12-18 16:30:00-05:00 | 0 | 468 | 3bda58eb9b76… |
| DFF | CONDUCTOS | diaria | porcentaje | DFF | 2026-12-17 | 2026-12-18 16:30:00-05:00 | 1 | 4.14 | 59b700894629… |
| DGS10 | CONDUCTOS | diaria | porcentaje | DGS10 | 2026-12-17 | 2026-12-18 16:30:00-05:00 | 1 | 4.99 | 478d59968e50… |
| DGS2 | CONDUCTOS | diaria | porcentaje | DGS2 | 2026-12-17 | 2026-12-18 16:30:00-05:00 | 1 | 4.81 | b5d361b1f2cf… |
| TOTLL | BANCOS | semanal | millones de USD (crudo en miles de millones de USD × 1000) | TOTLL | 2026-12-09 | 2026-12-18 16:15:00-05:00 | 9 | 14,344,532.80 | 4fdb7e557559… |
| DRTSCILM | BANCOS | trimestral | porcentaje neto | SLOOS | 2026-10-01 | 2026-11-15 16:30:00-05:00 | 78 | 1.7 | f4ddce46b673… |
| NFCI | MERCADOS | semanal | índice | NFCI | 2026-12-11 | 2026-12-16 08:30:00-05:00 | 7 | -0.433 | b5d929c1dd45… |
| VIXCLS | MERCADOS | diaria | índice | VIX | 2026-12-18 | 2026-12-18 16:30:00-05:00 | 0 | 17.39 | a4f5ad9f201f… |
| BAA10Y | CONDUCTOS | diaria | puntos porcentuales | BAA10Y | 2026-12-17 | 2026-12-18 16:30:00-05:00 | 1 | 1.59 | 0ac6e7f6b23c… |
| TRESEGCNM052N | SATELITE | mensual | millones de USD | CN_Reservas | 2026-06-01 | 2026-07-27 16:30:00-04:00 | 200 | 3,482,385.62 | b68cc5a20f19… |
| DEXCHUS | SATELITE | diaria | yuanes por USD | CN_Yuan | 2026-12-11 | 2026-12-14 16:30:00-05:00 | 7 | 6.681 | b9f3e75d29ae… |
| QCNCAM770A | SATELITE | trimestral | porcentaje del PIB | CN_CreditoPIB | 2026-04-01 | 2026-12-07 16:30:00-05:00 | 261 | 303.8 | a56f73bdb102… |
| QCNR628BIS | SATELITE | trimestral | índice 2010=100 | CN_Inmob | 2026-04-01 | 2026-10-29 16:30:00-04:00 | 261 | 84.37 | 72fdb379cb0d… |
| SOFR_NYFED | FONDEO | diaria | miles de millones de USD (volumen) | SOFR_volumen_billones_usd | 2026-12-17 | 2026-12-18 08:00:00-05:00 | 1 | 3,257.00 | df24d0a28109… |
| SRP_SRF | FONDEO | diaria | millones de USD | SRP_uso_dia_millones, SRP_prom_4s_millones, SRP_max_4s_millones | 2026-12-18 | 2026-12-18 13:45:41-05:00 | 0 | 1,002.00 | 02e329d0e5fc… |
| CO_OpenInterest | MERCADOS | semanal | contratos | CO_OpenInterest | 2026-12-16 | 2026-12-18 15:30:00-05:00 | 2 | 2,693,103.00 | 34137e998b08… |
| CO_AssetMgr_Net | MERCADOS | semanal | contratos | CO_AssetMgr_Net | 2026-12-16 | 2026-12-18 15:30:00-05:00 | 2 | 893,278.00 | 34137e998b08… |
| CO_LevFunds_Net | MERCADOS | semanal | contratos | CO_LevFunds_Net | 2026-12-16 | 2026-12-18 15:30:00-05:00 | 2 | -157,561.00 | 34137e998b08… |

La cobertura completa (hash largo, retrieved_at y notas) está en `outputs/cobertura.csv`.
Las series lentas (China/BIS, FMI) muestran mayor antigüedad por su calendario real de publicación; no se rellenan.

## Límites declarados

- **MOVE (ICE BofA):** Excluido: índice propietario, no está en FRED; no se usa Yahoo ^MOVE. Proxy candidato (no incluido): volatilidad realizada con DGS10/DGS2.
- **Haircuts / multiplicador del colateral EE.UU.:** No hay serie pública gratuita completa; no se mide directo. Se usan proxies oficiales gratuitos (SOFR−IORB, SRP, ON RRP, etc.).
- **TGA diario (DTS del Tesoro):** Fuera del MVP: la API Fiscal Data no conserva vintages históricos verificables point-in-time; se usa WTREGEN semanal con vintages.
- **Precios de cierre para destinos (SPY, QQQ, SMH, BTC, GLD):** Fuera del MVP: Yahoo no es fuente oficial ni PIT verificable (puede dar intradía); falta validar fuente de cierre.
- **Historia previa a 2021:** La calibración arranca el 2021-01-01; no se empalman series viejas. El diagnóstico global empieza cuando todas las ventanas están completas.
- **Candidatos gratuitos en backlog:** Volatilidad realizada (DGS10/DGS2), DTWEXBGS, HY OAS (índice ICE en FRED), refinanciamiento Tesoro: pendientes de admisión.
- **COT CFTC:** Fechas atípicas lunes/miércoles en feriados/retrasos; contrato: solo días hábiles, known_at = viernes siguiente 15:30 ET.
- **SRP/SRF NY Fed:** El filtro operationType de la URL es no-op; se filtra en código. Se suman operaciones Repo del día (mañana y tarde); Reverse Repo excluido.
