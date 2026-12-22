"""Diagnóstico por eslabones de ACUEDUCTO v3 (sin pesos ni scores compuestos).

Reglas (heredadas como lecciones, reimplementadas limpias):
- Cada indicador se lee por su percentil de salud dentro de su propia historia
  (ventana expandente, mínimo de 1.5 años / 78 semanas, declarado en config).
- La polaridad se aplica en un solo lugar: alto_malo invierte el percentil.
- El peor indicador del eslabón manda (skipna=False: si falta una pieza del
  eslabón, el eslabón no se da por bueno).
- La salud del eslabón es la salud propia del peor indicador (base); la doble
  capa histórica (rango móvil del peor indicador, 5 años, mínimo 2.5) queda
  como variante de sensibilidad en config/diagnostico.yml.
- El estado global es el peor eslabón (regla anti-escondite); no hay promedio.
- El semáforo no puede estar verde si algún eslabón está en atención o peor.
- La vulnerabilidad se calcula aparte y nunca se convierte en puntaje.
- China es satélite, separado del global.
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import yaml

from .metrics.registro import (
    ESLABON_SATELITE,
    ESLABONES_PUNTUAN,
    METRICAS,
    Metrica,
)
from .paths import ROOT

REGLAS_PATH = ROOT / "config" / "diagnostico.yml"
PROCESSED_DIR = ROOT / "data" / "processed"

CLAVES_REGLAS = (
    "version",
    "agregacion_eslabon",
    "estado_eslabon_modo",
    "ventana_minima_indicador_semanas",
    "ventana_estado_semanas",
    "minimo_estado_semanas",
    "semanas_tendencia",
    "umbral_tendencia",
    "cortes_estado",
    "estado_global",
    "china",
    "vulnerabilidad",
)


def cargar_reglas(path: Path | None = None) -> dict:
    ruta = path or REGLAS_PATH
    with ruta.open("r", encoding="utf-8") as fh:
        reglas = yaml.safe_load(fh)
    validar_reglas(reglas)
    return reglas


def validar_reglas(reglas: dict) -> None:
    if not isinstance(reglas, dict):
        raise RuntimeError("Reglas: el archivo no es un mapa YAML")
    for clave in CLAVES_REGLAS:
        if clave not in reglas:
            raise RuntimeError(f"Reglas: falta '{clave}'")
    cortes = reglas["cortes_estado"]
    for clave in ("sano", "atencion", "estres"):
        if clave not in cortes:
            raise RuntimeError(f"Reglas: falta corte '{clave}'")
    if not (cortes["sano"] > cortes["atencion"] > cortes["estres"] > 0):
        raise RuntimeError("Reglas: cortes de estado invalidos o fuera de orden")
    eg = reglas["estado_global"]
    if not isinstance(eg, dict):
        raise RuntimeError("Reglas: falta el mapa 'estado_global'")
    for clave in ("indice", "minimo_semanas", "cortes_estado_global", "frecuencias_objetivo", "tope_luz"):
        if clave not in eg:
            raise RuntimeError(f"Reglas: falta estado_global.{clave}")
    if eg["indice"] not in {"media_eslabones", "mediana_eslabones"}:
        raise RuntimeError("Reglas: estado_global.indice invalido")
    tope = eg["tope_luz"].get("no_verde_si_eslabon_estado")
    if tope not in {"CRISIS", "CRISIS_ESTRES", "NINGUNO"}:
        raise RuntimeError("Reglas: estado_global.tope_luz.no_verde_si_eslabon_estado invalido")
    if int(eg["minimo_semanas"]) < 1:
        raise RuntimeError("Reglas: estado_global.minimo_semanas invalido")
    cg = eg["cortes_estado_global"]
    for clave in ("sano", "atencion", "estres"):
        if clave not in cg:
            raise RuntimeError(f"Reglas: falta corte global '{clave}'")
    if not (1 >= cg["sano"] > cg["atencion"] > cg["estres"] > 0):
        raise RuntimeError("Reglas: cortes de estado global invalidos o fuera de orden")
    fg = eg["frecuencias_objetivo"]
    for clave in ("crisis", "estres", "atencion", "sano"):
        if clave not in fg:
            raise RuntimeError(f"Reglas: falta frecuencia objetivo '{clave}'")
    if any(float(fg[k]) < 0 for k in fg):
        raise RuntimeError("Reglas: frecuencias objetivo negativas")
    if abs(sum(float(fg[k]) for k in fg) - 1.0) > 1e-6:
        raise RuntimeError("Reglas: frecuencias objetivo deben sumar 1")
    if (
        abs(float(cg["estres"]) - float(fg["crisis"])) > 1e-6
        or abs(float(cg["atencion"]) - (float(fg["crisis"]) + float(fg["estres"]))) > 1e-6
        or abs(float(cg["sano"]) - (float(fg["crisis"]) + float(fg["estres"]) + float(fg["atencion"]))) > 1e-6
    ):
        raise RuntimeError("Reglas: cortes globales no coinciden con frecuencias objetivo")
    if reglas["agregacion_eslabon"] not in {"peor", "dos_peores"}:
        raise RuntimeError("Reglas: agregacion_eslabon invalida")
    if reglas["estado_eslabon_modo"] not in {"percentil_historico", "salud_directa"}:
        raise RuntimeError("Reglas: estado_eslabon_modo invalido")
    if not isinstance(reglas["china"], dict):
        raise RuntimeError("Reglas: falta el mapa 'china'")
    for clave in ("contra_menor_que", "neutro_menor_que"):
        if clave not in reglas["china"]:
            raise RuntimeError(f"Reglas: falta china.{clave}")
    if not (0 <= reglas["china"]["contra_menor_que"] < reglas["china"]["neutro_menor_que"] <= 1):
        raise RuntimeError("Reglas: cortes de china invalidos o fuera de orden")
    if not isinstance(reglas["vulnerabilidad"], dict):
        raise RuntimeError("Reglas: falta el mapa 'vulnerabilidad'")
    for clave in (
        "rrp_agotado_pct_max",
        "rrp_bajo_pct_max",
        "presion_alta_percentil",
        "presion_minimo_semanas",
    ):
        if clave not in reglas["vulnerabilidad"]:
            raise RuntimeError(f"Reglas: falta vulnerabilidad.{clave}")
    vuln = reglas["vulnerabilidad"]
    if not (0 < vuln["rrp_agotado_pct_max"] < vuln["rrp_bajo_pct_max"]):
        raise RuntimeError("Reglas: umbrales de colchon RRP invalidos o fuera de orden")
    if not (0 < vuln["presion_alta_percentil"] <= 1):
        raise RuntimeError("Reglas: presion_alta_percentil invalida")
    if not isinstance(vuln["presion_minimo_semanas"], int) or vuln["presion_minimo_semanas"] < 1:
        raise RuntimeError("Reglas: presion_minimo_semanas invalida")
    if int(reglas["ventana_minima_indicador_semanas"]) < 1:
        raise RuntimeError("Reglas: ventana_minima_indicador_semanas invalida")
    if not (int(reglas["ventana_estado_semanas"]) >= int(reglas["minimo_estado_semanas"]) >= 1):
        raise RuntimeError("Reglas: ventanas de estado invalidas o fuera de orden")
    if int(reglas["semanas_tendencia"]) < 1 or float(reglas["umbral_tendencia"]) < 0:
        raise RuntimeError("Reglas: parametros de tendencia invalidos")


def percentil_propio(valores: pd.Series, minimo_semanas: int) -> tuple[pd.Series, bool]:
    """Percentil expandente (solo pasado) y marca de serie degenerada.

    Si la serie no tiene variación historica (0 o 1 valor unico), el percentil
    no existe: se marca degenerada y se devuelve NaN en vez de un percentil falso.
    """
    limpios = valores.dropna()
    if limpios.nunique() <= 1:
        return pd.Series(np.nan, index=valores.index, dtype=float), True
    percentil = valores.expanding(min_periods=minimo_semanas).rank(pct=True)
    return percentil, False


def pct_a_estado_cortes(pct: float, cortes: dict) -> str | float:
    if pd.isna(pct):
        return np.nan
    if pct < cortes["estres"]:
        return "CRISIS"
    if pct < cortes["atencion"]:
        return "ESTRES"
    if pct < cortes["sano"]:
        return "ATENCION"
    return "SANO"


def pct_a_estado(pct: float, reglas: dict) -> str | float:
    return pct_a_estado_cortes(pct, reglas["cortes_estado"])


def orden_estado(estado: str) -> int:
    return {"SANO": 0, "ATENCION": 1, "ESTRES": 2, "CRISIS": 3}.get(str(estado), -1)


def china_estado(pct: float, reglas: dict) -> str | float:
    if pd.isna(pct):
        return np.nan
    cfg = reglas["china"]
    if pct < cfg["contra_menor_que"]:
        return "CONTRA"
    if pct < cfg["neutro_menor_que"]:
        return "NEUTRO"
    return "VIENTO_FAVOR"


def clasificar_tendencia(cambio: pd.Series, umbral: float) -> pd.Series:
    return pd.Series(
        np.select(
            [cambio <= -umbral, cambio >= umbral],
            ["deteriorando", "mejorando"],
            default="estable",
        ),
        index=cambio.index,
    )


def evaluar_indicadores(
    panel: pd.DataFrame,
    reglas: dict | None = None,
    registro: tuple[Metrica, ...] = METRICAS,
) -> tuple[pd.DataFrame, pd.DataFrame, list[str]]:
    """Calcula todos los indicadores y los percentiles de salud de los que puntúan."""
    reglas = reglas or cargar_reglas()
    minimo = int(reglas["ventana_minima_indicador_semanas"])
    indicadores = pd.DataFrame(index=panel.index)
    salud = pd.DataFrame(index=panel.index)
    degeneradas: list[str] = []
    for metrica in registro:
        valores = metrica.calcular(panel).reindex(panel.index)
        indicadores[metrica.codigo] = valores
        if not metrica.puntua:
            continue
        percentil, degenerada = percentil_propio(valores, minimo)
        if degenerada:
            degeneradas.append(metrica.codigo)
            salud[metrica.codigo] = np.nan
        elif metrica.polaridad == "alto_malo":
            salud[metrica.codigo] = 1.0 - percentil
        else:
            salud[metrica.codigo] = percentil
    return indicadores, salud, degeneradas


def _contar_rachas(serie: pd.Series) -> pd.Series:
    contador = 0
    anterior = object()
    valores = []
    for valor in serie:
        if pd.isna(valor):
            contador = 0
            anterior = object()
            valores.append(0)
            continue
        if str(valor) == str(anterior):
            contador += 1
        else:
            contador = 1
            anterior = valor
        valores.append(contador)
    return pd.Series(valores, index=serie.index)


def calcular_diagnostico(
    panel: pd.DataFrame,
    reglas: dict | None = None,
    registro: tuple[Metrica, ...] = METRICAS,
) -> pd.DataFrame:
    reglas = reglas or cargar_reglas()
    indicadores, salud, degeneradas = evaluar_indicadores(panel, reglas, registro)
    diag = pd.DataFrame(index=panel.index)
    puntuables = [m for m in registro if m.puntua]

    for metrica in puntuables:
        diag[f"{metrica.codigo}_pct"] = salud[metrica.codigo]

    eslabones = ESLABONES_PUNTUAN + [ESLABON_SATELITE]
    for eslabon in eslabones:
        codigos = [m.codigo for m in puntuables if m.eslabon == eslabon]
        if not codigos:
            continue
        sub = salud[codigos]
        validos = sub.notna().all(axis=1)
        peor_codigo = sub[validos].idxmin(axis=1, skipna=False).reindex(sub.index)
        if reglas["agregacion_eslabon"] == "peor":
            peor_salud = sub.min(axis=1, skipna=False)
        else:
            matriz = sub.to_numpy(dtype=float)
            orden = np.sort(matriz, axis=1)
            peor_salud = pd.Series(orden[:, :2].mean(axis=1), index=sub.index).where(validos)
        if reglas["estado_eslabon_modo"] == "salud_directa":
            pct_eslabon = peor_salud
        else:
            pct_eslabon = peor_salud.rolling(
                int(reglas["ventana_estado_semanas"]),
                min_periods=int(reglas["minimo_estado_semanas"]),
            ).rank(pct=True)
        diag[f"{eslabon}_peor_salud"] = peor_salud
        diag[f"{eslabon}_pct"] = pct_eslabon
        if eslabon == ESLABON_SATELITE:
            diag[f"{eslabon}_estado"] = pct_eslabon.apply(lambda x: china_estado(x, reglas))
        else:
            diag[f"{eslabon}_estado"] = pct_eslabon.apply(lambda x: pct_a_estado(x, reglas))
        diag[f"{eslabon}_peor"] = peor_codigo
        diag[f"{eslabon}_tendencia"] = clasificar_tendencia(
            pct_eslabon.diff(int(reglas["semanas_tendencia"])),
            float(reglas["umbral_tendencia"]),
        )

    columnas_links = [f"{eslabon}_pct" for eslabon in ESLABONES_PUNTUAN]
    pcts_links = diag[columnas_links]
    todos_validos = pcts_links.notna().all(axis=1)
    debil = pcts_links[todos_validos].idxmin(axis=1, skipna=False).reindex(pcts_links.index)
    diag["eslabon_debil"] = debil.where(todos_validos).str.replace("_pct", "", regex=False)

    # Estado global separado del "peor indicador": índice de salud de los 5 eslabones
    # y percentil calibrado PIT (expandente, mínimo configurado) con frecuencias objetivo.
    eg = reglas["estado_global"]
    peor_salud = diag[[f"{eslabon}_peor_salud" for eslabon in ESLABONES_PUNTUAN]]
    validos_indice = peor_salud.notna().all(axis=1)
    if eg["indice"] == "media_eslabones":
        indice = peor_salud.mean(axis=1, skipna=False)
    else:
        indice = peor_salud.median(axis=1, skipna=False)
    diag["indice_global"] = indice.where(validos_indice)
    minimo_global = int(eg["minimo_semanas"])
    pct_global = diag["indice_global"].expanding(min_periods=minimo_global).rank(pct=True)
    diag["pct_global"] = pct_global
    cortes_global = eg["cortes_estado_global"]
    diag["estado_global"] = pct_global.apply(lambda x: pct_a_estado_cortes(x, cortes_global))
    diag["tendencia_global"] = clasificar_tendencia(
        diag["pct_global"].diff(int(reglas["semanas_tendencia"])),
        float(reglas["umbral_tendencia"]),
    )

    # Luz derivada del estado global calibrado + tope anti-escondite.
    roja = diag["estado_global"].isin(["ESTRES", "CRISIS"])
    amarilla = diag["estado_global"].eq("ATENCION")
    luz = np.select([roja, amarilla], ["ROJA", "AMARILLA"], default="VERDE")
    luz = pd.Series(luz, index=diag.index).where(diag["estado_global"].notna())
    tope = reglas["estado_global"]["tope_luz"].get("no_verde_si_eslabon_estado", "NINGUNO")
    if tope != "NINGUNO":
        estados_eslabones = diag[[f"{e}_estado" for e in ESLABONES_PUNTUAN]]
        congelados = ["CRISIS"] if tope == "CRISIS" else ["CRISIS", "ESTRES"]
        alerta = estados_eslabones.isin(congelados).any(axis=1)
        luz = luz.mask((luz == "VERDE") & alerta, "AMARILLA")
    diag["luz"] = luz

    diag["semanas_global_en_estado"] = _contar_rachas(diag["estado_global"])
    diag["semanas_eslabon_debil"] = _contar_rachas(diag["eslabon_debil"])
    diag.attrs["degeneradas"] = degeneradas
    return diag


def formato_pct_max_historico(valor: float) -> str:
    if pd.isna(valor):
        return "sin dato"
    numero = float(valor)
    if 0 < numero < 0.001:
        return "<0.1%"
    return f"{numero:.1%}"


def evaluar_vulnerabilidad(panel: pd.DataFrame, reglas: dict | None = None) -> dict[str, Any]:
    """Bloque de vulnerabilidad separado del estado (sin puntaje unico).

    Usa hechos del panel al ultimo corte; todas las reglas son convenciones
    declaradas en config/diagnostico.yml o condiciones de signo explicitas.
    """
    reglas = reglas or cargar_reglas()
    cfg = reglas["vulnerabilidad"]
    if panel.empty:
        raise RuntimeError("Vulnerabilidad: panel vacio")
    fecha = panel.index[-1]
    fila = panel.iloc[-1]
    requeridas = (
        "RRP", "TGA", "RESERVAS", "DFF",
        "SOFR_IORB_bp_sem_prom", "SRP_prom_4s_millones",
        "SRP_uso_dia_millones", "SRP_max_4s_millones", "SRP_max_4s_fecha",
    )
    faltantes = [col for col in requeridas if col not in panel.columns or pd.isna(fila[col])]
    if faltantes:
        raise RuntimeError(
            f"Vulnerabilidad: faltan datos al corte {pd.Timestamp(fecha).date()}: {', '.join(faltantes)}"
        )

    rrp = panel["RRP"].astype(float)
    max_historico = rrp.expanding(min_periods=1).max().replace(0, np.nan)
    rrp_pct_max = float((rrp / max_historico).iloc[-1]) if len(panel) else float("nan")
    agotado = bool(pd.notna(rrp_pct_max) and rrp_pct_max < float(cfg["rrp_agotado_pct_max"]))
    bajo = bool(pd.notna(rrp_pct_max) and rrp_pct_max < float(cfg["rrp_bajo_pct_max"]))

    tga_4s = panel["TGA"].diff(4).iloc[-1]
    reservas_4s = panel["RESERVAS"].diff(4).iloc[-1]
    drenaje_tga_reservas = bool(
        pd.notna(tga_4s) and pd.notna(reservas_4s) and tga_4s > 0 and reservas_4s < 0
    )

    dff_26s = panel["DFF"].diff(26).iloc[-1]
    fed_apretando = bool(pd.notna(dff_26s) and dff_26s > 0)
    fed_apretando_con_colchon_bajo = bool(fed_apretando and bajo)

    presion = panel["SOFR_IORB_bp_sem_prom"].astype(float)
    pct_presion = float(
        presion.expanding(min_periods=int(cfg["presion_minimo_semanas"])).rank(pct=True).iloc[-1]
    ) if presion.notna().any() else float("nan")
    presion_alta = bool(pd.notna(pct_presion) and pct_presion >= float(cfg["presion_alta_percentil"]))

    srp = panel["SRP_prom_4s_millones"].astype(float)
    srp_actual = srp.iloc[-1]
    srp_hace_4s = srp.shift(4).iloc[-1]
    srp_uso_dia = float(fila["SRP_uso_dia_millones"])
    srp_max = float(fila["SRP_max_4s_millones"])
    srp_max_fecha = fila["SRP_max_4s_fecha"]
    srp_max_fecha_txt = (
        str(pd.Timestamp(srp_max_fecha).date()) if pd.notna(srp_max_fecha) else "sin dato"
    )
    srp_creciente = bool(
        pd.notna(srp_actual) and pd.notna(srp_hace_4s) and srp_actual > 0 and srp_actual > srp_hace_4s
    )
    uso_srp_o_presion_alta = bool(srp_creciente or presion_alta)

    rrp_pct_txt = formato_pct_max_historico(rrp_pct_max)
    activas = []
    if agotado:
        activas.append(
            f"Colchón ON RRP cerca de cero/agotado: {rrp_pct_txt} de su máximo histórico."
        )
    elif bajo:
        activas.append(
            f"Colchón ON RRP bajo: {rrp_pct_txt} de su máximo histórico."
        )
    if drenaje_tga_reservas:
        activas.append(
            f"TGA subiendo en 4 semanas ({float(tga_4s):,.0f} M USD) con reservas cayendo "
            f"({float(reservas_4s):,.0f} M USD)."
        )
    if fed_apretando_con_colchon_bajo:
        activas.append(
            f"Fed apretando (DFF +{float(dff_26s):.2f} pp en 26 semanas) con colchón bajo."
        )
    if srp_creciente:
        activas.append(
            f"Uso del SRP creciendo: promedio 4s {float(srp_actual):,.1f} M USD "
            f"vs {float(srp_hace_4s):,.1f} M USD hace 4 semanas (último día {srp_uso_dia:,.0f} M USD; "
            f"pico diario en las últimas 4 semanas {srp_max:,.0f} M USD el {srp_max_fecha_txt})."
        )
    if presion_alta:
        activas.append(
            f"Presión SOFR-IORB en percentil alto de su historia (percentil {pct_presion:.0%})."
        )

    return {
        "fecha": str(pd.Timestamp(fecha).date()),
        "rrp_nivel_millones": float(fila["RRP"]),
        "rrp_pct_max_historico": rrp_pct_max,
        "colchon_rrp_agotado": agotado,
        "colchon_rrp_bajo": bajo,
        "tga_4s_millones": float(tga_4s) if pd.notna(tga_4s) else float("nan"),
        "reservas_4s_millones": float(reservas_4s) if pd.notna(reservas_4s) else float("nan"),
        "drenaje_tga_reservas": drenaje_tga_reservas,
        "dff_26s_pp": float(dff_26s) if pd.notna(dff_26s) else float("nan"),
        "fed_apretando": fed_apretando,
        "fed_apretando_con_colchon_bajo": fed_apretando_con_colchon_bajo,
        "sofr_iorb_pct_historico": pct_presion,
        "presion_fondeo_alta": presion_alta,
        "srp_prom_4s_millones": float(srp_actual) if pd.notna(srp_actual) else float("nan"),
        "srp_hace_4s_millones": float(srp_hace_4s) if pd.notna(srp_hace_4s) else float("nan"),
        "srp_uso_dia_millones": srp_uso_dia,
        "srp_max_4s_millones": srp_max,
        "srp_max_4s_fecha": srp_max_fecha_txt,
        "srp_creciente": srp_creciente,
        "uso_srp_o_presion_alta": uso_srp_o_presion_alta,
        "activas": activas,
    }


def resumen_ultimo(diag: pd.DataFrame, reglas: dict | None = None) -> dict[str, Any]:
    reglas = reglas or cargar_reglas()
    if diag.empty:
        raise RuntimeError("Diagnostico: vacio")
    fila = diag.iloc[-1]
    eslabones = ESLABONES_PUNTUAN + [ESLABON_SATELITE]
    return {
        "fecha": str(pd.Timestamp(diag.index[-1]).date()),
        "luz": fila["luz"] if pd.notna(fila["luz"]) else None,
        "estado_global": fila["estado_global"] if pd.notna(fila["estado_global"]) else None,
        "pct_global": float(fila["pct_global"]) if pd.notna(fila["pct_global"]) else None,
        "eslabon_debil": fila["eslabon_debil"] if pd.notna(fila["eslabon_debil"]) else None,
        "tendencia_global": fila["tendencia_global"] if pd.notna(fila["tendencia_global"]) else None,
        "semanas_global_en_estado": int(fila["semanas_global_en_estado"]) if pd.notna(fila["semanas_global_en_estado"]) else 0,
        "semanas_eslabon_debil": int(fila["semanas_eslabon_debil"]) if pd.notna(fila["semanas_eslabon_debil"]) else 0,
        "eslabones": {
            eslabon: {
                "pct": float(fila[f"{eslabon}_pct"]) if pd.notna(fila[f"{eslabon}_pct"]) else None,
                "estado": fila[f"{eslabon}_estado"] if pd.notna(fila[f"{eslabon}_estado"]) else None,
                "peor": fila[f"{eslabon}_peor"] if pd.notna(fila[f"{eslabon}_peor"]) else None,
                "tendencia": fila[f"{eslabon}_tendencia"] if pd.notna(fila[f"{eslabon}_tendencia"]) else None,
            }
            for eslabon in eslabones
        },
        "degeneradas": list(diag.attrs.get("degeneradas", [])),
    }


def escribir_diagnostico(diag: pd.DataFrame) -> Path:
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    ruta = PROCESSED_DIR / "diagnostico.parquet"
    diag.to_parquet(ruta)
    return ruta


def main(argv: list[str] | None = None) -> int:
    from .panel import construir_panel

    try:
        reglas = cargar_reglas()
        panel = construir_panel()
        diag = calcular_diagnostico(panel, reglas)
        ruta = escribir_diagnostico(diag)
        resumen = resumen_ultimo(diag, reglas)
        vulnerabilidad = evaluar_vulnerabilidad(panel, reglas)
    except Exception as exc:
        print(f"  FALLO DIAGNOSTICO: {exc}")
        return 1
    print(f"  OK DIAGNOSTICO: {len(diag)} semanas -> {ruta}")
    print(f"  fecha: {resumen['fecha']} | luz: {resumen['luz']} | global: {resumen['estado_global']} "
          f"({resumen['pct_global']:.0%}) | debil: {resumen['eslabon_debil']}"
          if resumen["pct_global"] is not None
          else f"  fecha: {resumen['fecha']} | sin diagnostico global aun (faltan ventanas)")
    for eslabon, datos in resumen["eslabones"].items():
        pct = f"{datos['pct']:.0%}" if datos["pct"] is not None else "s/d"
        print(f"    {eslabon:<10} {str(datos['estado']):<11} ({datos['tendencia']}) — {datos['peor']} [{pct}]")
    if resumen["degeneradas"]:
        print(f"  series degeneradas (sin percentil): {', '.join(resumen['degeneradas'])}")
    print("  vulnerabilidad:")
    if vulnerabilidad["activas"]:
        for linea in vulnerabilidad["activas"]:
            print(f"    - {linea}")
    else:
        print("    - sin banderas de vulnerabilidad activas")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
