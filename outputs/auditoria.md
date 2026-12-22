# Auditoría reproducible — ACUEDUCTO v3

Generado: datos al corte 2026-12-18 (sin marca de ejecución)
Comando reproducible: `PYTHONPATH=src python3 -m acueducto_v3.auditoria`
Sin red: reconstruye desde los crudos guardados y verifica hashes, contratos y coherencia.

## Resultado global

- Controles PASS: **32** | FALLA: **0**
- Estado: **PASS**
- Panel: 311 filas × 41 columnas; hash `d50c72bb734b6619…`
- Diagnóstico: hash `5e9720b3837447fa…`
- Procesados: panel=coinciden (hash=d50c72bb734b…; filas=311; columnas=41); diagnostico=coinciden (hash=5e9720b38374…; filas=311; columnas=61)
- Informe-clase: md=coinciden; html=coinciden; hash md `0972a7671419968b…`

## Controles

| control | estado | detalle |
|---|---|---|
| Crudo FRED SOFR: metadata/hash sin api_key | PASS | hash=c9f3db7138a0…; retrieved=2026-12-22T20:32:12Z |
| Crudo FRED EFFR: metadata/hash sin api_key | PASS | hash=a6d178978460…; retrieved=2026-12-22T20:32:12Z |
| Crudo FRED IORB: metadata/hash sin api_key | PASS | hash=e126002c4bc7…; retrieved=2026-12-22T20:32:13Z |
| Crudo FRED WALCL: metadata/hash sin api_key | PASS | hash=3bd89a82f328…; retrieved=2026-12-21T05:24:25Z |
| Crudo FRED WRBWFRBL: metadata/hash sin api_key | PASS | hash=5b3f530bc188…; retrieved=2026-12-22T19:34:42Z |
| Crudo FRED WDTGAL: metadata/hash sin api_key | PASS | hash=7310b767e05d…; retrieved=2026-12-22T19:34:42Z |
| Crudo FRED RRPONTSYD: metadata/hash sin api_key | PASS | hash=c48896429b8d…; retrieved=2026-12-22T20:32:16Z |
| Crudo FRED DFF: metadata/hash sin api_key | PASS | hash=3fc3e4014649…; retrieved=2026-12-22T20:32:17Z |
| Crudo FRED DGS10: metadata/hash sin api_key | PASS | hash=a56dac4dae84…; retrieved=2026-12-22T20:32:18Z |
| Crudo FRED DGS2: metadata/hash sin api_key | PASS | hash=73c45d7224b4…; retrieved=2026-12-22T20:32:18Z |
| Crudo FRED TOTLL: metadata/hash sin api_key | PASS | hash=4fdb7e557559…; retrieved=2026-12-21T05:24:31Z |
| Crudo FRED TLAACBW027SBOG: metadata/hash sin api_key | PASS | hash=f0e412694bc8…; retrieved=2026-12-22T20:55:15Z |
| Crudo FRED DRTSCILM: metadata/hash sin api_key | PASS | hash=f4ddce46b673…; retrieved=2026-12-21T05:24:32Z |
| Crudo FRED NFCI: metadata/hash sin api_key | PASS | hash=b5d929c1dd45…; retrieved=2026-12-21T05:24:40Z |
| Crudo FRED VIXCLS: metadata/hash sin api_key | PASS | hash=b02f5d20d074…; retrieved=2026-12-22T20:32:25Z |
| Crudo FRED BAA10Y: metadata/hash sin api_key | PASS | hash=85caafa401ea…; retrieved=2026-12-22T20:32:26Z |
| Crudo FRED TRESEGCNM052N: metadata/hash sin api_key | PASS | hash=b68cc5a20f19…; retrieved=2026-12-21T05:24:43Z |
| Crudo FRED DEXCHUS: metadata/hash sin api_key | PASS | hash=f5ab10469992…; retrieved=2026-12-22T20:32:27Z |
| Crudo FRED QCNCAM770A: metadata/hash sin api_key | PASS | hash=a56f73bdb102…; retrieved=2026-12-21T05:24:45Z |
| Crudo FRED QCNR628BIS: metadata/hash sin api_key | PASS | hash=72fdb379cb0d…; retrieved=2026-12-21T05:24:46Z |
| Crudo NY Fed SOFR: metadata/hash sin api_key | PASS | hash=a3b55bfa960a…; retrieved=2026-12-22T20:32:30Z |
| Crudo NY Fed SRP: metadata/hash sin api_key | PASS | hash=13f24d906088…; retrieved=2026-12-22T20:32:32Z |
| Crudo CFTC COT: metadata/hash sin api_key | PASS | hash=34137e998b08…; retrieved=2026-12-21T05:20:15Z |
| Contrato de vintages FRED (fechas, duplicados, zona) | PASS | 20 series revisadas |
| Doble verificación SOFR FRED vs NY Fed | PASS | 1489 fechas comparadas; diferencia maxima=0 |
| Canario de futuro (datos posteriores no cambian el pasado) | PASS | TOTLL, NFCI, SOFR, QCNCAM770A (credito China) y COT al corte 2026-12-04 |
| Contrato de panel semanal (viernes, orden, sin duplicados) | PASS | 311 filas; 2021-01-08 a 2026-12-18; 41 columnas |
| Contrato de diagnostico (luz, global y eslabones al ultimo corte) | PASS | 2026-12-18: luz=ROJA global=CRISIS (6.5%); debil=FUENTE |
| Panel reconstruido coincide con data/processed | PASS | hash=d50c72bb734b…; filas=311; columnas=41 |
| Diagnostico reconstruido coincide con data/processed | PASS | hash=5e9720b38374…; filas=311; columnas=61 |
| Cobertura completa (serie, fuente, unidades, fechas, hash) | PASS | 25 filas de cobertura; 3 grupos |
| Informe-clase reconstruido coincide con outputs | PASS | informe.md=coinciden; informe.html=coinciden; hash_md=0972a7671419… |

## Último diagnóstico reconstruido

- Fecha: 2026-12-18 | Luz: **ROJA** | Global: **CRISIS** (6.5%)
- Eslabón más débil: **FUENTE**

## Cobertura (último corte)

Última fecha de corte del panel: 2026-12-18 16:30 ET.

| serie | eslabon | frecuencia | unidades_panel | columna_panel | ultima_observacion | conocido_en | antiguedad_dias_observacion | ultimo_valor_panel | hash_crudo |
|---|---|---|---|---|---|---|---|---|---|
| SOFR | FONDEO | diaria | porcentaje | SOFR | 2026-12-17 | 2026-12-18 08:00:00-05:00 | 1 | 4.17 | c9f3db7138a0… |
| EFFR | FONDEO | diaria | porcentaje | EFFR | 2026-12-17 | 2026-12-18 08:00:00-05:00 | 1 | 4.14 | a6d178978460… |
| IORB | FONDEO | diaria | porcentaje | IORB | 2026-12-17 | 2026-12-18 08:00:00-05:00 | 1 | 4.15 | e126002c4bc7… |
| WALCL | FUENTE | semanal | millones de USD | WALCL | 2026-12-16 | 2026-12-17 16:30:00-05:00 | 2 | 6,749,679.00 | 3bd89a82f328… |
| WRBWFRBL | FUENTE | semanal | millones de USD | RESERVAS | 2026-12-16 | 2026-12-17 16:30:00-05:00 | 2 | 2,919,473.00 | 5b3f530bc188… |
| WDTGAL | FUENTE | semanal | millones de USD | TGA | 2026-12-16 | 2026-12-17 16:30:00-05:00 | 2 | 924,399.00 | 7310b767e05d… |
| RRPONTSYD | FUENTE | diaria | millones de USD (crudo en miles de millones de USD × 1000) | RRP | 2026-12-16 | 2026-12-16 16:30:00-05:00 | 2 | 9,871.00 | c48896429b8d… |
| DFF | CONDUCTOS | diaria | porcentaje | DFF | 2026-12-17 | 2026-12-18 16:30:00-05:00 | 1 | 4.14 | 3fc3e4014649… |
| DGS10 | CONDUCTOS | diaria | porcentaje | DGS10 | 2026-12-17 | 2026-12-18 16:30:00-05:00 | 1 | 4.99 | a56dac4dae84… |
| DGS2 | CONDUCTOS | diaria | porcentaje | DGS2 | 2026-12-17 | 2026-12-18 16:30:00-05:00 | 1 | 4.81 | 73c45d7224b4… |
| TOTLL | BANCOS | semanal | millones de USD (crudo en miles de millones de USD × 1000) | TOTLL | 2026-12-09 | 2026-12-18 16:15:00-05:00 | 9 | 14,344,532.80 | 4fdb7e557559… |
| TLAACBW027SBOG | BANCOS | semanal | millones de USD (crudo en miles de millones de USD × 1000) | Activos_bancos | 2026-12-09 | 2026-12-18 16:15:00-05:00 | 9 | 26,406,208.80 | f0e412694bc8… |
| DRTSCILM | BANCOS | trimestral | porcentaje neto | SLOOS | 2026-10-01 | 2026-11-02 14:00:00-05:00 | 78 | 1.7 | f4ddce46b673… |
| NFCI | MERCADOS | semanal | índice | NFCI | 2026-12-11 | 2026-12-16 08:30:00-05:00 | 7 | -0.433 | b5d929c1dd45… |
| VIXCLS | MERCADOS | diaria | índice | VIX | 2026-12-18 | 2026-12-18 16:30:00-05:00 | 0 | 17.39 | b02f5d20d074… |
| BAA10Y | CONDUCTOS | diaria | puntos porcentuales | BAA10Y | 2026-12-17 | 2026-12-18 16:30:00-05:00 | 1 | 1.59 | 85caafa401ea… |
| TRESEGCNM052N | SATELITE | mensual | millones de USD | CN_Reservas | 2026-06-01 | 2026-07-27 16:30:00-04:00 | 200 | 3,482,385.62 | b68cc5a20f19… |
| DEXCHUS | SATELITE | diaria | yuanes por USD | CN_Yuan | 2026-12-11 | 2026-12-14 16:30:00-05:00 | 7 | 6.681 | f5ab10469992… |
| QCNCAM770A | SATELITE | trimestral | porcentaje del PIB | CN_CreditoPIB | 2026-04-01 | 2026-12-07 16:30:00-05:00 | 261 | 303.8 | a56f73bdb102… |
| QCNR628BIS | SATELITE | trimestral | índice 2010=100 | CN_Inmob | 2026-04-01 | 2026-10-29 16:30:00-04:00 | 261 | 84.37 | 72fdb379cb0d… |
| SOFR_NYFED | FONDEO | diaria | miles de millones de USD (volumen) | SOFR_volumen_billones_usd | 2026-12-17 | 2026-12-18 08:00:00-05:00 | 1 | 3,257.00 | a3b55bfa960a… |
| SRP_SRF | FONDEO | diaria | millones de USD | SRP_uso_dia_millones, SRP_prom_4s_millones, SRP_max_4s_millones, SRP_max_4s_fecha | 2026-12-18 | 2026-12-18 13:45:41-05:00 | 0 | 1,002.00 | 13f24d906088… |
| CO_OpenInterest | MERCADOS | semanal | contratos | CO_OpenInterest | 2026-12-16 | 2026-12-18 15:30:00-05:00 | 2 | 2,693,103.00 | 34137e998b08… |
| CO_AssetMgr_Net | MERCADOS | semanal | contratos | CO_AssetMgr_Net | 2026-12-16 | 2026-12-18 15:30:00-05:00 | 2 | 893,278.00 | 34137e998b08… |
| CO_LevFunds_Net | MERCADOS | semanal | contratos | CO_LevFunds_Net | 2026-12-16 | 2026-12-18 15:30:00-05:00 | 2 | -157,561.00 | 34137e998b08… |

La cobertura completa (hash largo, retrieved_at y notas) está en `outputs/cobertura.csv`.
Las series lentas (China/BIS, FMI) muestran mayor antigüedad por su calendario real de publicación; no se rellenan.

## Límites declarados

- **MOVE (ICE BofA):** Excluido: índice propietario, no está en FRED; no se usa Yahoo ^MOVE. Proxy candidato (no incluido): volatilidad realizada con DGS10/DGS2.
- **Haircuts / multiplicador del colateral EE.UU.:** No hay serie pública gratuita completa; no se mide directo. Se usan proxies oficiales gratuitos (SOFR−IORB, SRP, ON RRP, etc.).
- **TGA diario (DTS del Tesoro):** Fuera del MVP: la API Fiscal Data no conserva vintages históricos verificables point-in-time; se usa WDTGAL (H.4.1, nivel del miércoles) con vintages.
- **Precios de cierre para destinos (SPY, QQQ, SMH, BTC, GLD):** Fuera del MVP: Yahoo no es fuente oficial ni PIT verificable (puede dar intradía); falta validar fuente de cierre.
- **Historia previa a 2021:** La calibración arranca el 2021-01-01; no se empalman series viejas. El diagnóstico global empieza cuando todas las ventanas están completas.
- **Candidatos gratuitos en backlog:** Volatilidad realizada (DGS10/DGS2), DTWEXBGS, HY OAS (índice ICE en FRED), refinanciamiento Tesoro: pendientes de admisión.
- **COT CFTC:** Dos publicaciones semanales desde 2026-12-14: datos del lunes se conocen el miércoles 15:30 ET y los del miércoles el viernes 15:30 ET; histórico martes->viernes 15:30 ET. Solo días hábiles; panel semanal anclado a viernes.
- **SRP/SRF NY Fed:** El filtro operationType de la URL es no-op; se filtra en código. Se suman operaciones Repo del día (mañana y tarde); Reverse Repo excluido.
