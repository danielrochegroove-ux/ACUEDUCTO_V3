"""Análisis de sensibilidad del diagnóstico (robustez de convenciones).

No cambia nada de producción: recalcula el diagnóstico con convenciones
alternativas (umbrales, ventanas, agregación, doble capa) y compara contra la
base. Si una conclusión cambia fácil, debe quedar dicho.

Uso: PYTHONPATH=src python3 -m acueducto_v3.sensibilidad
Salidas: outputs/sensibilidad.md y outputs/sensibilidad.csv
"""
from __future__ import annotations

import sys
from copy import deepcopy
from pathlib import Path

import pandas as pd

from . import diagnostico
from .metrics import registro
from .paths import ROOT

OUTPUTS_DIR = ROOT / "outputs"


def _variante(nombre: str, descripcion: str, reglas_base: dict, cambios: dict) -> dict:
    reglas = deepcopy(reglas_base)
    for clave, valor in cambios.items():
        if "." in clave:
            padre, hijo = clave.split(".", 1)
            reglas[padre][hijo] = valor
        else:
            reglas[clave] = valor
    return {"nombre": nombre, "descripcion": descripcion, "reglas": reglas}


def variantes_sensibilidad(reglas_base: dict) -> list[dict]:
    return [
        _variante("base", "Convenciones oficiales actuales", reglas_base, {}),
        _variante(
            "indicador_104",
            "Percentil propio del indicador con mínimo 2 años (104 semanas)",
            reglas_base,
            {"ventana_minima_indicador_semanas": 104},
        ),
        _variante(
            "indicador_130",
            "Percentil propio del indicador con mínimo 2.5 años (130 semanas)",
            reglas_base,
            {"ventana_minima_indicador_semanas": 130},
        ),
        _variante(
            "doble_capa_min_104",
            "Doble capa histórica con mínimo 2 años (104 semanas válidas) en el eslabón",
            reglas_base,
            {"estado_eslabon_modo": "percentil_historico", "minimo_estado_semanas": 104},
        ),
        _variante(
            "doble_capa_ventana_156",
            "Doble capa histórica sobre ventana móvil de 3 años (156 semanas)",
            reglas_base,
            {"estado_eslabon_modo": "percentil_historico", "ventana_estado_semanas": 156},
        ),
        _variante(
            "cortes_permisivos",
            "Cortes de estado más laxos: SANO>=0.35, ATENCION>=0.22, ESTRES>=0.08",
            reglas_base,
            {"cortes_estado": {"sano": 0.35, "atencion": 0.22, "estres": 0.08}},
        ),
        _variante(
            "cortes_exigentes",
            "Cortes de estado más estrictos: SANO>=0.45, ATENCION>=0.28, ESTRES>=0.12",
            reglas_base,
            {"cortes_estado": {"sano": 0.45, "atencion": 0.28, "estres": 0.12}},
        ),
        _variante(
            "global_indice_mediana",
            "Índice global = mediana de salud de los 5 eslabones (base: media)",
            reglas_base,
            {"estado_global.indice": "mediana_eslabones"},
        ),
        _variante(
            "global_min_78",
            "Percentil calibrado del índice global con mínimo 78 semanas (base: 52)",
            reglas_base,
            {"estado_global.minimo_semanas": 78},
        ),
        _variante(
            "global_min_104",
            "Percentil calibrado del índice global con mínimo 104 semanas (base: 52)",
            reglas_base,
            {"estado_global.minimo_semanas": 104},
        ),
        _variante(
            "agregacion_dos_peores",
            "El eslabón usa el promedio de sus dos peores indicadores (en vez del peor)",
            reglas_base,
            {"agregacion_eslabon": "dos_peores"},
        ),
        _variante(
            "doble_capa",
            "Doble capa histórica (convención anterior): salud del peor indicador + percentil histórico móvil del eslabón",
            reglas_base,
            {"estado_eslabon_modo": "percentil_historico"},
        ),
    ]


def _distintos(a, b) -> bool:
    if pd.isna(a) and pd.isna(b):
        return False
    if pd.isna(a) or pd.isna(b):
        return True
    return bool(a != b)


def _comparar_variante(nombre: str, descripcion: str, reglas: dict, diag: pd.DataFrame, base_diag: pd.DataFrame) -> dict:
    fila = diag.iloc[-1]
    base = base_diag.iloc[-1]
    links = registro.ESLABONES_PUNTUAN
    links_cambiados = [
        eslabon for eslabon in links
        if _distintos(fila[f"{eslabon}_estado"], base[f"{eslabon}_estado"])
    ]
    sin_lectura = bool(pd.isna(fila["luz"]) or pd.isna(fila["estado_global"]))
    cambia_lectura = False if sin_lectura else (
        _distintos(fila["luz"], base["luz"])
        or _distintos(fila["estado_global"], base["estado_global"])
        or _distintos(fila["eslabon_debil"], base["eslabon_debil"])
        or bool(links_cambiados)
    )

    mascara_luz = diag["luz"].notna() & base_diag["luz"].notna()
    coincide_luz = (
        float((diag.loc[mascara_luz, "luz"] == base_diag.loc[mascara_luz, "luz"]).mean())
        if mascara_luz.any() else float("nan")
    )
    mascara_estado = diag["estado_global"].notna() & base_diag["estado_global"].notna()
    coincide_estado = (
        float((diag.loc[mascara_estado, "estado_global"] == base_diag.loc[mascara_estado, "estado_global"]).mean())
        if mascara_estado.any() else float("nan")
    )
    recientes = diag.index[-13:]
    mascara_reciente = diag.loc[recientes, "luz"].notna() & base_diag.loc[recientes, "luz"].notna()
    cambios_recientes = int(
        (diag.loc[recientes, "luz"] != base_diag.loc[recientes, "luz"])[mascara_reciente].sum()
    )

    return {
        "variante": nombre,
        "descripcion": descripcion,
        "indicador_min": int(reglas["ventana_minima_indicador_semanas"]),
        "estado_min": int(reglas["minimo_estado_semanas"]),
        "estado_ventana": int(reglas["ventana_estado_semanas"]),
        "agregacion": reglas["agregacion_eslabon"],
        "modo_estado": reglas["estado_eslabon_modo"],
        "indice_global": reglas["estado_global"]["indice"],
        "min_global": int(reglas["estado_global"]["minimo_semanas"]),
        "primer_global": (
            str(diag["pct_global"].first_valid_index().date())
            if diag["pct_global"].first_valid_index() is not None else None
        ),
        "n_global": int(diag["pct_global"].notna().sum()),
        "luz_ultimo": fila["luz"] if pd.notna(fila["luz"]) else None,
        "estado_ultimo": fila["estado_global"] if pd.notna(fila["estado_global"]) else None,
        "pct_global_ultimo": float(fila["pct_global"]) if pd.notna(fila["pct_global"]) else None,
        "debil_ultimo": fila["eslabon_debil"] if pd.notna(fila["eslabon_debil"]) else None,
        "sin_lectura_ultimo": sin_lectura,
        "cambia_lectura_ultimo": bool(cambia_lectura),
        "links_cambiados_ultimo": ", ".join(links_cambiados) if links_cambiados else "",
        "coincide_luz_pct": coincide_luz,
        "coincide_estado_pct": coincide_estado,
        "cambios_luz_ultimas13": cambios_recientes,
    }


def paradoja_fondeo(panel: pd.DataFrame, reglas: dict) -> dict:
    """Contraste entre la regla base (salud directa) y la doble capa histórica."""
    indicadores, salud, degeneradas = diagnostico.evaluar_indicadores(panel, reglas)
    diag_base = diagnostico.calcular_diagnostico(panel, reglas)
    reglas_doble = deepcopy(reglas)
    reglas_doble["estado_eslabon_modo"] = "percentil_historico"
    diag_doble = diagnostico.calcular_diagnostico(panel, reglas_doble)
    metricas = registro.metricas_que_puntuan("FONDEO")
    filas = []
    for metrica in metricas:
        filas.append({
            "codigo": metrica.codigo,
            "nombre": metrica.nombre,
            "valor": float(indicadores[metrica.codigo].iloc[-1]),
            "salud_propia": float(salud[metrica.codigo].iloc[-1]),
        })
    peor_salud_fondeo = diag_base["FONDEO_peor_salud"].dropna()
    return {
        "fecha": str(diag_base.index[-1].date()),
        "metricas": pd.DataFrame(filas),
        "peor_salud_actual": float(diag_base["FONDEO_peor_salud"].iloc[-1]),
        "peor_codigo_actual": diag_base["FONDEO_peor"].iloc[-1],
        "pct_eslabon_actual": float(diag_base["FONDEO_pct"].iloc[-1]),
        "estado_actual": diag_base["FONDEO_estado"].iloc[-1],
        "pct_eslabon_doble": float(diag_doble["FONDEO_pct"].iloc[-1]),
        "estado_doble": diag_doble["FONDEO_estado"].iloc[-1],
        "mediana_peor_salud_hist": float(peor_salud_fondeo.median()),
        "percentil10_peor_salud_hist": float(peor_salud_fondeo.quantile(0.10)),
        "degeneradas": degeneradas,
    }


EPOCAS_FRECUENCIAS = [
    ("2021-2022", "2021-01-01", "2022-12-31"),
    ("2023-2024", "2023-01-01", "2024-12-31"),
    ("2025-2026", "2025-01-01", "2026-12-31"),
]


def frecuencias_por_epoca(diag: pd.DataFrame, reglas: dict) -> pd.DataFrame:
    estados = diag["estado_global"].dropna()
    filas = []
    for nombre, desde, hasta in EPOCAS_FRECUENCIAS + [("Total", "1900-01-01", "2999-12-31")]:
        sub = estados[(estados.index >= pd.Timestamp(desde)) & (estados.index <= pd.Timestamp(hasta))]
        n = int(len(sub))
        if n == 0:
            filas.append({"epoca": nombre, "n_semanas": "0", "CRISIS": "sin diagnostico",
                          "ESTRES": "sin diagnostico", "ATENCION": "sin diagnostico",
                          "SANO": "sin diagnostico"})
        else:
            conteo = sub.value_counts(normalize=True)
            filas.append({
                "epoca": nombre,
                "n_semanas": str(n),
                "CRISIS": f"{conteo.get('CRISIS', 0.0):.1%}",
                "ESTRES": f"{conteo.get('ESTRES', 0.0):.1%}",
                "ATENCION": f"{conteo.get('ATENCION', 0.0):.1%}",
                "SANO": f"{conteo.get('SANO', 0.0):.1%}",
            })
    frec = reglas["estado_global"]["frecuencias_objetivo"]
    filas.append({
        "epoca": "Objetivo (pre-fijado)",
        "n_semanas": "-",
        "CRISIS": f"{float(frec['crisis']):.1%}",
        "ESTRES": f"{float(frec['estres']):.1%}",
        "ATENCION": f"{float(frec['atencion']):.1%}",
        "SANO": f"{float(frec['sano']):.1%}",
    })
    return pd.DataFrame(filas)


def analizar_sensibilidad(panel: pd.DataFrame, reglas_base: dict | None = None) -> dict:
    reglas_base = reglas_base or diagnostico.cargar_reglas()
    base_diag = diagnostico.calcular_diagnostico(panel, reglas_base)
    filas = []
    for variante in variantes_sensibilidad(reglas_base):
        diag = diagnostico.calcular_diagnostico(panel, variante["reglas"])
        filas.append(
            _comparar_variante(
                variante["nombre"],
                variante["descripcion"],
                variante["reglas"],
                diag,
                base_diag,
            )
        )
    tabla = pd.DataFrame(filas)
    fondeo = paradoja_fondeo(panel, reglas_base)
    frecuencias = frecuencias_por_epoca(base_diag, reglas_base)
    return {
        "tabla": tabla, "fondeo": fondeo, "base_diag": base_diag,
        "reglas": reglas_base, "frecuencias": frecuencias,
    }


def _md_tabla(tabla: pd.DataFrame) -> str:
    columnas = list(tabla.columns)
    lineas = ["| " + " | ".join(columnas) + " |", "|" + "|".join(["---"] * len(columnas)) + "|"]
    for _, fila in tabla.iterrows():
        celdas = []
        for columna in columnas:
            valor = fila[columna]
            if isinstance(valor, float):
                if pd.isna(valor):
                    celdas.append("-")
                elif columna.startswith("coincide"):
                    celdas.append(f"{valor:.0%}")
                elif columna == "pct_global_ultimo":
                    celdas.append(f"{valor:.1%}")
                else:
                    celdas.append(f"{valor:.2f}")
            elif isinstance(valor, bool):
                celdas.append("sí" if valor else "no")
            elif valor is None or (isinstance(valor, float) and pd.isna(valor)):
                celdas.append("-")
            else:
                celdas.append(str(valor))
        lineas.append("| " + " | ".join(celdas) + " |")
    return "\n".join(lineas)


def generar_markdown(resultado: dict, generado_en: str | None = None) -> str:
    tabla = resultado["tabla"]
    fondeo = resultado["fondeo"]
    base = tabla[tabla["variante"] == "base"].iloc[0]
    fecha = fondeo["fecha"]
    generado_en = generado_en or f"datos al corte {fecha} (sin marca de ejecución)"
    sin_lectura = tabla[tabla["sin_lectura_ultimo"] == True]["variante"].tolist()  # noqa: E712
    cambian = tabla[
        (tabla["cambia_lectura_ultimo"] == True) & (tabla["sin_lectura_ultimo"] == False)  # noqa: E712
    ]["variante"].tolist()
    base_estados = resultado["base_diag"]["estado_global"].dropna()
    conteo_estados = base_estados.value_counts(normalize=True).to_dict() if len(base_estados) else {}
    conteo_txt = ", ".join(
        f"{estado} {conteo_estados.get(estado, 0.0):.0%}"
        for estado in ("CRISIS", "ESTRES", "ATENCION", "SANO")
    )
    frec = resultado["reglas"]["estado_global"]["frecuencias_objetivo"]
    frec_txt = ", ".join(
        f"{estado.upper()} {float(frec[clave]):.0%}"
        for estado, clave in (
            ("CRISIS", "crisis"), ("ESTRES", "estres"), ("ATENCION", "atencion"), ("SANO", "sano")
        )
    )
    lineas = [
        "# Sensibilidad del diagnóstico — ACUEDUCTO v3",
        "",
        f"Generado: {generado_en}",
        "Comando reproducible: `PYTHONPATH=src python3 -m acueducto_v3.sensibilidad`",
        "",
        "Prueba de robustez de las convenciones (umbrales, ventanas, agregación, índice global y doble capa).",
        "No modifica el diagnóstico de producción; solo mide si la lectura cambia fácil.",
        "",
        "## Lectura base al último corte",
        "",
        f"- Fecha de corte: {fondeo['fecha']}",
        f"- Luz: **{base['luz_ultimo']}** | Estado global: **{base['estado_ultimo']}** "
        f"({base['pct_global_ultimo']:.1%}) | Eslabón más débil: **{base['debil_ultimo']}**",
        f"- Primer viernes con diagnóstico global válido: {base['primer_global']} "
        f"({int(base['n_global'])} semanas válidas)",
        f"- Frecuencias objetivo global (definidas antes de probar): {frec_txt}. "
        f"Realizadas en el histórico PIT: {conteo_txt}.",
        "",
        "## Frecuencias globales por época (control de calibración)",
        "",
        _md_tabla(resultado["frecuencias"]),
        "",
        "Las frecuencias objetivo se fijaron antes de probar (CRISIS 10%, ESTRES 15%, ATENCION 25%, SANO 50%);",
        "las realizadas son el resultado PIT efectivo y no se re-calibraron después.",
        "",
        "## Tabla de variantes",
        "",
        _md_tabla(tabla),
        "",
        "## Conclusiones de robustez",
        "",
    ]
    if cambian:
        lineas.append(
            f"Variantes que **cambian** la lectura al {fecha} (luz, estado global, eslabón débil o algún eslabón): "
            + ", ".join(f"`{nombre}`" for nombre in cambian)
            + "."
        )
    else:
        lineas.append(
            f"Ninguna variante cambia la lectura al {fecha} (luz, estado global, eslabón débil ni estados por eslabón)."
        )
    if sin_lectura:
        lineas.append(
            f"Variantes **sin lectura** al {fecha} por ventana insuficiente: "
            + ", ".join(f"`{nombre}`" for nombre in sin_lectura)
            + "."
        )
    for _, fila in tabla.iterrows():
        if fila["variante"] == "base" or fila["sin_lectura_ultimo"]:
            continue
        if fila["cambia_lectura_ultimo"]:
            detalle = fila["links_cambiados_ultimo"] or "cambia luz/global/debil"
            coincide = "-" if pd.isna(fila["coincide_luz_pct"]) else f"{fila['coincide_luz_pct']:.0%}"
            lineas.append(
                f"- `{fila['variante']}`: luz {fila['luz_ultimo']} / global {fila['estado_ultimo']} "
                f"({fila['pct_global_ultimo']:.1%}) / débil {fila['debil_ultimo']} "
                f"[cambia: {detalle}; coincide luz histórica {coincide}]."
            )
    lineas.extend([
        "",
        "## Paradoja FONDEO (doble capa de percentiles, variante histórica)",
        "",
        f"Al {fondeo['fecha']}, la salud propia de los indicadores de FONDEO es baja "
        f"(el peor es `{fondeo['peor_codigo_actual']}` con salud {fondeo['peor_salud_actual']:.1%}). "
        f"Con la regla base (salud directa) el eslabón queda en {fondeo['pct_eslabon_actual']:.1%} "
        f"({fondeo['estado_actual']}); con la doble capa histórica habría quedado en "
        f"{fondeo['pct_eslabon_doble']:.1%} ({fondeo['estado_doble']}). Motivo: en la ventana "
        f"móvil hubo peores saludes (mediana histórica del peor: {fondeo['mediana_peor_salud_hist']:.1%}; "
        f"percentil 10: {fondeo['percentil10_peor_salud_hist']:.1%}).",
        "",
        _md_tabla(fondeo["metricas"]),
        "",
        "La variante `doble_capa` mantiene la convención anterior documentada para comparar; "
        "la base usa la salud directa del peor indicador (coherente con “el peor manda”).",
        "",
    ])
    return "\n".join(lineas)


def escribir_resultados(resultado: dict) -> tuple[Path, Path]:
    OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)
    csv_path = OUTPUTS_DIR / "sensibilidad.csv"
    md_path = OUTPUTS_DIR / "sensibilidad.md"
    resultado["tabla"].to_csv(csv_path, index=False, lineterminator="\n")
    md_path.write_bytes(generar_markdown(resultado).encode("utf-8"))
    return md_path, csv_path


def main(argv: list[str] | None = None) -> int:
    from .panel import construir_panel

    try:
        reglas = diagnostico.cargar_reglas()
        panel = construir_panel()
        resultado = analizar_sensibilidad(panel, reglas)
        md_path, csv_path = escribir_resultados(resultado)
    except Exception as exc:
        print(f"  FALLO SENSIBILIDAD: {exc}")
        return 1
    print(f"  OK SENSIBILIDAD: {len(resultado['tabla'])} variantes -> {md_path} y {csv_path}")
    for fila in resultado["tabla"].itertuples(index=False):
        if fila.sin_lectura_ultimo:
            print(f"    {fila.variante:<24} SIN LECTURA al {resultado['fondeo']['fecha']} (ventana insuficiente)")
            continue
        marca = "CAMBIA" if fila.cambia_lectura_ultimo else "igual"
        coincide = "-" if pd.isna(fila.coincide_luz_pct) else f"{fila.coincide_luz_pct:.0%}"
        print(
            f"    {fila.variante:<24} {marca:<6} luz={fila.luz_ultimo} global={fila.estado_ultimo} "
            f"pct={fila.pct_global_ultimo:.3f} debil={fila.debil_ultimo} coincide_luz={coincide}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
