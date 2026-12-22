"""Informe-clase semanal de ACUEDUCTO v3.

Genera un solo informe (Markdown y HTML) con resumen de 60 segundos arriba y la
clase completa desplegable debajo. Los textos están curados en
`config/syllabus.yml` y `config/glosario.yml`; los números salen por slots desde
el panel PIT, el diagnóstico, la vulnerabilidad y la cobertura. Sin IA, sin
noticias, sin recomendaciones de compra/venta y sin precios de destinos (D-04).

Comando: PYTHONPATH=src python3 -m acueducto_v3.informe
Salidas: outputs/informe.md y outputs/informe.html
"""
from __future__ import annotations

import html
import re
import sys
from pathlib import Path
from typing import Any

import pandas as pd
import yaml

from .. import auditoria, diagnostico
from ..contracts.catalogo import cargar_catalogo
from ..contracts.fuentes import cargar_fuentes
from ..ingest import cftc, fred, nyfed
from ..metrics import registro
from ..panel import construir_panel
from ..paths import ROOT

SYLLABUS_PATH = ROOT / "config" / "syllabus.yml"
GLOSARIO_PATH = ROOT / "config" / "glosario.yml"
OUTPUTS_DIR = ROOT / "outputs"
INFORME_MD = OUTPUTS_DIR / "informe.md"
INFORME_HTML = OUTPUTS_DIR / "informe.html"
ESLABONES = registro.ESLABONES_PUNTUAN + [registro.ESLABON_SATELITE]
HORA_CORTE = "16:30 ET"

TITULOS_SECCIONES = {
    1: "Resumen en 60 segundos",
    2: "Repaso relámpago",
    3: "Concepto nuevo de la semana",
    4: "Foto del sistema",
    5: "Diagnóstico del día",
    6: "Historia, no bola de cristal",
    7: "Para tu decisión (sin consejos)",
    8: "Mini-ejercicio y cierre",
}

CAMPOS_LECCION = (
    "id",
    "titulo",
    "que_es",
    "como_se_calcula",
    "que_no_es",
    "mapa",
    "ejemplo",
    "repaso_linea",
    "terminos",
    "ejercicio",
)

UNIDADES = {
    "millones_usd",
    "puntos_base",
    "puntos_porcentuales",
    "porcentaje",
    "indice",
    "contratos",
    "razon",
    "miles_de_millones_usd",
    "yuanes",
}


def cargar_glosario(path: Path | None = None) -> dict:
    ruta = path or GLOSARIO_PATH
    with ruta.open("r", encoding="utf-8") as fh:
        glosario = yaml.safe_load(fh)
    if not isinstance(glosario, dict) or glosario.get("version") != 1:
        raise RuntimeError("Glosario: version no soportada o archivo invalido")
    terminos = glosario.get("terminos")
    if not isinstance(terminos, dict) or not terminos:
        raise RuntimeError("Glosario: no hay terminos declarados")
    for termino, definicion in terminos.items():
        if not isinstance(termino, str) or not termino.strip():
            raise RuntimeError("Glosario: termino vacio")
        if not isinstance(definicion, str) or not definicion.strip():
            raise RuntimeError(f"Glosario: definicion vacia para '{termino}'")
    return glosario


def cargar_syllabus(path: Path | None = None) -> dict:
    ruta = path or SYLLABUS_PATH
    with ruta.open("r", encoding="utf-8") as fh:
        syllabus = yaml.safe_load(fh)
    if not isinstance(syllabus, dict) or syllabus.get("version") != 1:
        raise RuntimeError("Syllabus: version no soportada o archivo invalido")
    for clave in (
        "fecha_inicio_ciclo",
        "repaso_pasos",
        "resumen",
        "lectura_cambia",
        "diagnostico",
        "historia",
        "eslabones",
        "decision",
        "lecciones",
    ):
        if clave not in syllabus:
            raise RuntimeError(f"Syllabus: falta '{clave}'")
    try:
        pd.Timestamp(syllabus["fecha_inicio_ciclo"])
    except (ValueError, TypeError) as exc:
        raise RuntimeError("Syllabus: fecha_inicio_ciclo invalida") from exc
    pasos = syllabus["repaso_pasos"]
    if (
        not isinstance(pasos, list)
        or not 2 <= len(pasos) <= 3
        or any(not isinstance(p, int) or not 1 <= p < 12 for p in pasos)
        or len(set(pasos)) != len(pasos)
    ):
        raise RuntimeError("Syllabus: repaso_pasos debe tener 2 o 3 enteros distintos entre 1 y 11")
    lecciones = syllabus["lecciones"]
    if not isinstance(lecciones, list) or len(lecciones) != 12:
        raise RuntimeError("Syllabus: debe tener exactamente 12 lecciones")
    ids = [leccion.get("id") for leccion in lecciones if isinstance(leccion, dict)]
    if sorted(ids) != list(range(1, 13)):
        raise RuntimeError("Syllabus: los ids de leccion deben ser 1..12 sin repetir")
    for leccion in lecciones:
        faltan = [campo for campo in CAMPOS_LECCION if campo not in leccion]
        if faltan:
            raise RuntimeError(f"Syllabus: leccion {leccion.get('id')} sin campos: {', '.join(faltan)}")
        for campo in CAMPOS_LECCION:
            if campo in ("id", "terminos", "ejercicio"):
                continue
            if not isinstance(leccion[campo], str) or not leccion[campo].strip():
                raise RuntimeError(f"Syllabus: leccion {leccion['id']} con '{campo}' vacio")
        ejercicios = leccion["ejercicio"]
        if not isinstance(ejercicios, list) or not 2 <= len(ejercicios) <= 3:
            raise RuntimeError(f"Syllabus: leccion {leccion['id']} debe tener 2 o 3 ejercicios")
        tipos = set()
        for ejercicio in ejercicios:
            if not isinstance(ejercicio, dict):
                raise RuntimeError(f"Syllabus: leccion {leccion['id']} ejercicio invalido")
            if ejercicio.get("tipo") not in {"nuevo", "repaso"}:
                raise RuntimeError(f"Syllabus: leccion {leccion['id']} ejercicio sin tipo valido")
            if not str(ejercicio.get("pregunta", "")).strip() or not str(ejercicio.get("respuesta", "")).strip():
                raise RuntimeError(f"Syllabus: leccion {leccion['id']} ejercicio incompleto")
            tipos.add(ejercicio["tipo"])
        if tipos != {"nuevo", "repaso"}:
            raise RuntimeError(f"Syllabus: leccion {leccion['id']} debe tener ejercicio nuevo y de repaso")
    for eslabon in ESLABONES:
        cfg = syllabus["eslabones"].get(eslabon)
        if not isinstance(cfg, dict) or not str(cfg.get("explicacion", "")).strip():
            raise RuntimeError(f"Syllabus: falta explicacion del eslabon {eslabon}")
    decisiones = syllabus["decision"]
    if not isinstance(decisiones, list) or len(decisiones) != 3:
        raise RuntimeError("Syllabus: decision debe tener exactamente 3 preguntas")
    return syllabus


def validar_syllabus_glosario(syllabus: dict, glosario: dict) -> None:
    terminos = glosario["terminos"]
    for leccion in syllabus["lecciones"]:
        lista = leccion["terminos"]
        if not isinstance(lista, list) or not lista:
            raise RuntimeError(f"Syllabus: leccion {leccion['id']} sin terminos")
        faltan = [termino for termino in lista if termino not in terminos]
        if faltan:
            raise RuntimeError(
                f"Syllabus: leccion {leccion['id']} usa terminos fuera del glosario: {', '.join(faltan)}"
            )


def semana_ciclo(fecha_corte: Any, syllabus: dict) -> int:
    inicio = pd.Timestamp(syllabus["fecha_inicio_ciclo"]).normalize()
    fecha = pd.Timestamp(fecha_corte).normalize()
    if fecha < inicio:
        raise RuntimeError(f"Syllabus: fecha de corte {fecha.date()} anterior al inicio del ciclo {inicio.date()}")
    semanas = (fecha - inicio).days // 7
    total = len(syllabus["lecciones"])
    return int(semanas % total) + 1


def leccion_por_id(syllabus: dict, leccion_id: int) -> dict:
    for leccion in syllabus["lecciones"]:
        if leccion["id"] == leccion_id:
            return leccion
    raise RuntimeError(f"Syllabus: leccion {leccion_id} inexistente")


def lecciones_repaso(syllabus: dict, semana: int) -> list[dict]:
    total = len(syllabus["lecciones"])
    ids = []
    for paso in syllabus["repaso_pasos"]:
        lid = ((semana - 1 - paso) % total) + 1
        if lid == semana or lid in ids:
            raise RuntimeError(f"Syllabus: repaso invalido para la semana {semana}")
        ids.append(lid)
    return [leccion_por_id(syllabus, lid) for lid in ids]


def _fmt_pct(valor: float, decimales: int = 1) -> str:
    return f"{float(valor):.{decimales}%}"


def _fmt_millones(valor: float, con_signo: bool = False) -> str:
    if pd.isna(valor):
        raise RuntimeError("Informe: valor en millones de USD ausente")
    return f"{float(valor):+,.0f} M USD" if con_signo else f"{float(valor):,.0f} M USD"


def _fmt_si_no(valor: bool) -> str:
    return "sí" if bool(valor) else "no"


def _formatear_unidad(valor: float, unidad: str) -> str:
    if pd.isna(valor):
        raise RuntimeError("Informe: valor de indicador ausente")
    if unidad == "millones_usd":
        return _fmt_millones(valor)
    if unidad == "puntos_base":
        return f"{float(valor):+.1f} pb"
    if unidad == "puntos_porcentuales":
        return f"{float(valor):+.2f} pp"
    if unidad == "porcentaje":
        return f"{float(valor):.1f}%"
    if unidad == "indice":
        return f"{float(valor):.3f}"
    if unidad == "contratos":
        return f"{float(valor):,.0f} contratos"
    if unidad == "razon":
        return f"{float(valor):.3f} ({_fmt_pct(valor)})"
    if unidad == "miles_de_millones_usd":
        return f"{float(valor):,.0f} miles de millones USD"
    if unidad == "yuanes":
        return f"{float(valor):+.4f} yuan/USD"
    raise RuntimeError(f"Informe: unidad de indicador desconocida: {unidad}")


def _fmt_conocido(ts: pd.Timestamp) -> str:
    if pd.isna(ts):
        raise RuntimeError("Informe: fecha de conocimiento ausente")
    return f"{ts.strftime('%Y-%m-%d %H:%M')} ET"


def _indice_cobertura(cobertura: pd.DataFrame) -> pd.DataFrame:
    requeridas = ("serie", "fuente", "ultima_observacion", "conocido_en", "antiguedad_dias_observacion", "unidades_panel", "notas")
    faltan = [col for col in requeridas if col not in cobertura.columns]
    if faltan:
        raise RuntimeError(f"Informe: cobertura sin columnas: {', '.join(faltan)}")
    if cobertura["serie"].duplicated().any():
        raise RuntimeError("Informe: cobertura con series duplicadas")
    return cobertura.set_index("serie")


def conocido_de_metrica(metrica: registro.Metrica, cobertura_idx: pd.DataFrame) -> pd.Timestamp:
    if not metrica.series:
        raise RuntimeError(f"Informe: metrica {metrica.codigo} sin series declaradas")
    marcas = []
    for serie in metrica.series:
        if serie not in cobertura_idx.index:
            raise RuntimeError(f"Informe: metrica {metrica.codigo} usa serie ausente en cobertura: {serie}")
        valor = cobertura_idx.loc[serie, "conocido_en"]
        if pd.isna(valor) or str(valor).strip() == "":
            raise RuntimeError(f"Informe: serie {serie} sin conocido_en en cobertura")
        marcas.append(pd.Timestamp(valor))
    return max(marcas)


def _motivo_luz(diag_fila: pd.Series, reglas: dict) -> str:
    luz = diag_fila["luz"]
    pct = float(diag_fila["pct_global"])
    estado = diag_fila["estado_global"]
    if luz == "ROJA":
        return f"el estado global es {estado} (percentil calibrado {_fmt_pct(pct)} del índice global)"
    if luz == "AMARILLA":
        if estado == "ATENCION":
            return f"el estado global es ATENCION (percentil calibrado {_fmt_pct(pct)} del índice global)"
        tope = reglas["estado_global"]["tope_luz"].get("no_verde_si_eslabon_estado", "CRISIS")
        congelados = {"CRISIS"} if tope == "CRISIS" else {"CRISIS", "ESTRES"}
        peor = [
            f"{eslabon} ({diag_fila[f'{eslabon}_estado']})"
            for eslabon in registro.ESLABONES_PUNTUAN
            if diag_fila[f"{eslabon}_estado"] in congelados
        ]
        if peor:
            return (
                f"el estado global es {estado} (percentil calibrado {_fmt_pct(pct)}), "
                f"pero hay un eslabón en crisis: {', '.join(peor)}"
            )
        return f"el estado global es {estado} (percentil calibrado {_fmt_pct(pct)} del índice global)"
    return f"el estado global es SANO (percentil calibrado {_fmt_pct(pct)} del índice global)"


def construir_slots(
    panel: pd.DataFrame,
    diag: pd.DataFrame,
    indicadores: pd.DataFrame,
    vuln: dict[str, Any],
    reglas: dict,
    catalogo: dict,
    syllabus: dict,
    cobertura: pd.DataFrame | None = None,
) -> dict[str, str]:
    if panel.empty or diag.empty:
        raise RuntimeError("Informe: panel o diagnostico vacio")
    for metrica in registro.METRICAS:
        if metrica.codigo not in indicadores.columns:
            raise RuntimeError(f"Informe: falta indicador {metrica.codigo}")
        if pd.isna(indicadores[metrica.codigo].iloc[-1]):
            raise RuntimeError(f"Informe: indicador {metrica.codigo} sin valor al ultimo corte")
    fila = diag.iloc[-1]
    fecha = pd.Timestamp(diag.index[-1])
    for eslabon in ESLABONES:
        for sufijo in ("_pct", "_estado", "_peor", "_tendencia"):
            if pd.isna(fila[f"{eslabon}{sufijo}"]):
                raise RuntimeError(f"Informe: {eslabon}{sufijo} vacio al ultimo corte")
    if pd.isna(fila["luz"]) or pd.isna(fila["estado_global"]) or pd.isna(fila["pct_global"]):
        raise RuntimeError("Informe: diagnostico global vacio al ultimo corte")

    fila_panel = panel.iloc[-1]
    faltantes_panel = fila_panel[fila_panel.isna()].index.tolist()
    if faltantes_panel:
        raise RuntimeError(f"Informe: panel con datos ausentes al ultimo corte: {', '.join(faltantes_panel)}")
    if pd.isna(fila["FONDEO_peor_salud"]):
        raise RuntimeError("Informe: FONDEO_peor_salud vacio al ultimo corte")
    valores = {m.codigo: float(indicadores[m.codigo].iloc[-1]) for m in registro.METRICAS}
    nombres = {m.codigo: m.nombre for m in registro.METRICAS}
    cortes = reglas["cortes_estado"]
    cortes_g = reglas["estado_global"]["cortes_estado_global"]
    umbral_salir_roja = float(cortes_g["atencion"])
    umbral_verde = float(cortes_g["sano"])

    slots: dict[str, str] = {
        "fecha_corte": str(fecha.date()),
        "hora_corte": HORA_CORTE,
        "fecha_inicio_calibracion": str(catalogo["inicio_calibracion"]),
        "luz": str(fila["luz"]),
        "estado_global": str(fila["estado_global"]),
        "pct_global": _fmt_pct(fila["pct_global"]),
        "eslabon_debil": str(fila["eslabon_debil"]),
    }
    debil = str(fila["eslabon_debil"])
    codigo_debil = str(fila[f"{debil}_peor"])
    slots["pieza_debil"] = f"{nombres[codigo_debil]} ({codigo_debil})"
    slots["eslabon_debil_salud"] = _fmt_pct(fila[f"{debil}_peor_salud"])
    slots["global_tendencia"] = str(fila["tendencia_global"])
    semanas_global = int(fila["semanas_global_en_estado"])
    semanas_debil = int(fila["semanas_eslabon_debil"])
    slots["semanas_global_estado"] = str(semanas_global)
    slots["semanas_eslabon_debil"] = str(semanas_debil)
    slots["semanas_global_estado_txt"] = f"{semanas_global} semana" + ("s" if semanas_global != 1 else "")
    slots["semanas_eslabon_debil_txt"] = f"{semanas_debil} semana" + ("s" if semanas_debil != 1 else "")
    slots["umbral_sano"] = f"{_fmt_pct(cortes['sano'])} ({float(cortes['sano']):.2f})"
    slots["umbral_atencion"] = f"{_fmt_pct(cortes['atencion'])} ({float(cortes['atencion']):.2f})"
    slots["umbral_estres"] = f"{_fmt_pct(cortes['estres'])} ({float(cortes['estres']):.2f})"
    slots["umbral_estres_global"] = f"{_fmt_pct(cortes_g['estres'])} ({float(cortes_g['estres']):.2f})"
    slots["umbral_salir_roja"] = f"{_fmt_pct(umbral_salir_roja)} ({umbral_salir_roja:.2f})"
    slots["umbral_verde"] = f"{_fmt_pct(umbral_verde)} ({umbral_verde:.2f})"
    slots["motivo_luz"] = _motivo_luz(fila, reglas)

    for eslabon in ESLABONES:
        prefijo = eslabon.lower()
        slots[f"{prefijo}_estado"] = str(fila[f"{eslabon}_estado"])
        slots[f"{prefijo}_pct"] = _fmt_pct(fila[f"{eslabon}_pct"])
        slots[f"{prefijo}_tendencia"] = str(fila[f"{eslabon}_tendencia"])
        peor = str(fila[f"{eslabon}_peor"])
        slots[f"{prefijo}_peor"] = f"{nombres[peor]} ({peor})"

    if len(diag) > 1:
        prev = diag.iloc[-2]
        slots["luz_anterior"] = str(prev["luz"]) if pd.notna(prev["luz"]) else "sin lectura"
        slots["estado_global_anterior"] = str(prev["estado_global"]) if pd.notna(prev["estado_global"]) else "sin lectura"
        slots["pct_global_anterior"] = _fmt_pct(prev["pct_global"]) if pd.notna(prev["pct_global"]) else "sin lectura"
        slots["eslabon_debil_anterior"] = str(prev["eslabon_debil"]) if pd.notna(prev["eslabon_debil"]) else "sin lectura"
        iguales = sum(
            1 for eslabon in registro.ESLABONES_PUNTUAN
            if pd.notna(prev[f"{eslabon}_estado"]) and prev[f"{eslabon}_estado"] == fila[f"{eslabon}_estado"]
        )
        movimientos = {}
        for eslabon in registro.ESLABONES_PUNTUAN:
            a, b = prev[f"{eslabon}_pct"], fila[f"{eslabon}_pct"]
            if pd.notna(a) and pd.notna(b):
                movimientos[eslabon] = (float(b - a), float(a), float(b))
        if movimientos:
            movio = max(movimientos, key=lambda e: abs(movimientos[e][0]))
            _, antes, despues = movimientos[movio]
            slots["eslabon_movio"] = movio
            slots["eslabon_movio_antes"] = _fmt_pct(antes)
            slots["eslabon_movio_despues"] = _fmt_pct(despues)
        else:
            slots["eslabon_movio"] = "sin dato"
            slots["eslabon_movio_antes"] = "sin dato"
            slots["eslabon_movio_despues"] = "sin dato"
    else:
        for clave in ("luz_anterior", "estado_global_anterior", "pct_global_anterior", "eslabon_debil_anterior"):
            slots[clave] = "sin dato"
        slots["n_links_iguales"] = "0"
        slots["eslabon_movio"] = "sin dato"
        slots["eslabon_movio_antes"] = "sin dato"
        slots["eslabon_movio_despues"] = "sin dato"
    if "n_links_iguales" not in slots:
        slots["n_links_iguales"] = str(iguales)

    activas = vuln.get("activas", [])
    slots["n_activas"] = str(len(activas))
    slots["vulnerabilidad_resumen"] = (
        "; ".join(item.rstrip(".") for item in activas) if activas else "ninguna bandera activa"
    )
    slots["rrp_pct_max"] = diagnostico.formato_pct_max_historico(vuln["rrp_pct_max_historico"])
    slots["rrp_agotado"] = _fmt_si_no(vuln["colchon_rrp_agotado"])
    slots["drenaje_tga"] = _fmt_si_no(vuln["drenaje_tga_reservas"])
    slots["fed_apretando"] = _fmt_si_no(vuln["fed_apretando_con_colchon_bajo"])
    slots["presion_pct"] = _fmt_pct(vuln["sofr_iorb_pct_historico"], 0)
    slots["srp_creciente"] = _fmt_si_no(vuln["srp_creciente"])

    slots.update({
        "walcl": _fmt_millones(fila_panel["WALCL"]),
        "reservas": _fmt_millones(fila_panel["RESERVAS"]),
        "tga": _fmt_millones(fila_panel["TGA"]),
        "rrp": _fmt_millones(fila_panel["RRP"]),
        "liquidez_neta": _fmt_millones(fila_panel["Liquidez_neta"]),
        "liquidez_cambio_4s": _fmt_millones(panel["Liquidez_neta"].diff(4).iloc[-1], con_signo=True),
        "transmision": _fmt_pct(fila_panel["Transmision"]),
        "tga_cambio_4s": _fmt_millones(panel["TGA"].diff(4).iloc[-1], con_signo=True),
        "reservas_cambio_4s": _fmt_millones(panel["RESERVAS"].diff(4).iloc[-1], con_signo=True),
        "sofr": f"{float(fila_panel['SOFR']):.2f} %",
        "effr": f"{float(fila_panel['EFFR']):.2f} %",
        "iorb": f"{float(fila_panel['IORB']):.2f} %",
        "sofr_iorb_bp": f"{float(fila_panel['SOFR_IORB_bp']):+.1f} pb",
        "effr_iorb_bp": f"{float(fila_panel['EFFR_IORB_bp']):+.1f} pb",
        "sofr_effr_bp": f"{float(fila_panel['SOFR_EFFR_bp']):+.1f} pb",
        "sofr_iorb_prom": f"{float(fila_panel['SOFR_IORB_bp_sem_prom']):+.1f} pb",
        "sofr_iorb_max": f"{float(fila_panel['SOFR_IORB_bp_sem_max']):+.1f} pb",
        "effr_iorb_prom": f"{float(fila_panel['EFFR_IORB_bp_sem_prom']):+.1f} pb",
        "effr_iorb_max": f"{float(fila_panel['EFFR_IORB_bp_sem_max']):+.1f} pb",
        "srp_uso_dia": _fmt_millones(fila_panel["SRP_uso_dia_millones"]),
        "srp_prom_4s": _fmt_millones(fila_panel["SRP_prom_4s_millones"]),
        "srp_max_4s": _fmt_millones(fila_panel["SRP_max_4s_millones"]),
        "srp_max_4s_fecha": (
            str(pd.Timestamp(fila_panel["SRP_max_4s_fecha"]).date())
            if pd.notna(fila_panel["SRP_max_4s_fecha"]) else "sin dato"
        ),
        "srp_hace_4s": _fmt_millones(panel["SRP_prom_4s_millones"].shift(4).iloc[-1]),
        "sofr_volumen": f"{float(fila_panel['SOFR_volumen_billones_usd']):,.0f} miles de millones USD",
        "dff": f"{float(fila_panel['DFF']):.2f} %",
        "dff_26s": f"{float(panel['DFF'].diff(26).iloc[-1]):+.2f} pp",
        "curva": f"{float(fila_panel['Curva_10Y2Y']):+.2f} pp",
        "baa10y": f"{float(fila_panel['BAA10Y']):.2f} pp",
        "totll": _fmt_millones(fila_panel["TOTLL"]),
        "totll_4s": _fmt_millones(panel["TOTLL"].diff(4).iloc[-1], con_signo=True),
        "sloos": f"{float(fila_panel['SLOOS']):.1f}%",
        "corr_52s": f"{valores['BANCOS_corr_52s']:.3f}",
        "desincronia_8s": f"{valores['BANCOS_desincronia_8s']:+.3f}",
        "nfci": f"{float(fila_panel['NFCI']):.3f}",
        "nfci_8s": f"{float(panel['NFCI'].diff(8).iloc[-1]):+.3f}",
        "vix": f"{float(fila_panel['VIX']):.2f}",
        "cot_oi": f"{float(fila_panel['CO_OpenInterest']):,.0f} contratos",
        "cot_lev_net": f"{float(fila_panel['CO_LevFunds_Net']):,.0f} contratos",
        "cot_lev_4s": f"{float(panel['CO_LevFunds_Net'].diff(4).iloc[-1]):+,.0f} contratos",
        "cot_am_net": f"{float(fila_panel['CO_AssetMgr_Net']):,.0f} contratos",
        "cn_reservas": _fmt_millones(fila_panel["CN_Reservas"]),
        "cn_reservas_52s": _fmt_millones(panel["CN_Reservas"].diff(52).iloc[-1], con_signo=True),
        "cn_reservas_obs": "sin dato",
        "cn_reservas_conocido": "sin dato",
        "cn_yuan": f"{float(fila_panel['CN_Yuan']):.4f} yuan/USD",
        "cn_yuan_26s": f"{float(panel['CN_Yuan'].diff(26).iloc[-1]):+.4f} yuan/USD",
        "cn_credito": f"{float(fila_panel['CN_CreditoPIB']):.1f}",
        "cn_credito_52s": f"{float(panel['CN_CreditoPIB'].diff(52).iloc[-1]):+.1f} pp",
        "cn_inmob": f"{float(fila_panel['CN_Inmob']):.2f}",
        "cn_inmob_52s": f"{float(panel['CN_Inmob'].diff(52).iloc[-1]):+.2f} puntos",
        "fondeo_peor_salud": _fmt_pct(fila["FONDEO_peor_salud"]),
    })
    trans_actual = float(fila_panel["Transmision"])
    trans_alt = float(fila_panel["Transmision_activos"])
    salud_trans_actual = float(
        panel["Transmision"].expanding(min_periods=78).rank(pct=True).iloc[-1]
    )
    salud_trans_alt = float(
        panel["Transmision_activos"].expanding(min_periods=78).rank(pct=True).iloc[-1]
    )
    comunes = panel[["Transmision", "Transmision_activos"]].dropna()
    corr_trans = (
        float(comunes["Transmision"].corr(comunes["Transmision_activos"]))
        if len(comunes) > 2 else float("nan")
    )
    slots.update({
        "transmision_actual": f"{trans_actual:.3f}",
        "transmision_actual_salud": _fmt_pct(salud_trans_actual),
        "transmision_activos": f"{trans_alt:.3f}",
        "transmision_activos_salud": _fmt_pct(salud_trans_alt),
        "transmision_corr": f"{corr_trans:.3f}",
    })
    if cobertura is not None and not cobertura.empty:
        cob = cobertura.set_index("serie")
        for serie, prefijo in (("TRESEGCNM052N", "cn_reservas"),):
            if serie in cob.index:
                obs = pd.Timestamp(cob.loc[serie, "ultima_observacion"])
                con = pd.Timestamp(cob.loc[serie, "conocido_en"])
                slots[f"{prefijo}_obs"] = str(obs.date()) if pd.notna(obs) else "sin dato"
                slots[f"{prefijo}_conocido"] = str(con.date()) if pd.notna(con) else "sin dato"
    return slots


class Resaltador:
    def __init__(self, terminos: list[str]):
        self.pendientes = sorted(terminos, key=len, reverse=True)

    def aplicar(self, texto: str) -> str:
        if not isinstance(texto, str):
            return texto
        for termino in list(self.pendientes):
            patron = re.compile(
                r"(?<![\w*])" + re.escape(termino) + r"(?![\w*])",
                re.IGNORECASE,
            )
            match = patron.search(texto)
            if match:
                ini, fin = match.span()
                texto = texto[:ini] + "**" + texto[ini:fin] + "**" + texto[fin:]
                self.pendientes.remove(termino)
        return texto


def _fmt(texto: str, slots: dict[str, str], resaltador: Resaltador) -> str:
    try:
        armado = texto.format(**slots)
    except KeyError as exc:
        raise RuntimeError(f"Informe: slot desconocido o ausente: {exc}") from exc
    return resaltador.aplicar(armado.strip())


def _contar_ventanas_sin_solape(fechas: pd.DatetimeIndex, semanas: int = 4) -> int:
    if len(fechas) == 0:
        return 0
    fechas = pd.DatetimeIndex(sorted(fechas))
    conteo = 0
    siguiente_permitida = None
    for fecha in fechas:
        if siguiente_permitida is None or fecha >= siguiente_permitida:
            conteo += 1
            siguiente_permitida = fecha + pd.Timedelta(weeks=semanas)
    return conteo


def _contar_episodios_rachas(fechas: pd.DatetimeIndex) -> int:
    """Episodios reales: rachas de semanas consecutivas (corte semanal)."""
    if len(fechas) == 0:
        return 0
    fechas = pd.DatetimeIndex(sorted(fechas))
    conteo = 1
    for anterior, actual in zip(fechas[:-1], fechas[1:]):
        if (actual - anterior).days != 7:
            conteo += 1
    return conteo


def _tabla_cuerpo(panel: pd.DataFrame, diag: pd.DataFrame, syllabus: dict) -> list[list[str]]:
    estado_actual = str(diag.iloc[-1]["estado_global"])
    liquidez = panel["Liquidez_neta"].astype(float)
    resultado = liquidez.shift(-4) - liquidez
    filas = []
    periodos = [("Todas las épocas", pd.Timestamp("1900-01-01"), pd.Timestamp("2999-12-31"))]
    for epoca in syllabus["historia"]["epocas"]:
        periodos.append(
            (epoca["nombre"], pd.Timestamp(epoca["desde"]), pd.Timestamp(epoca["hasta"]))
        )
    for nombre, desde, hasta in periodos:
        en_rango = (diag.index >= desde) & (diag.index <= hasta)
        con_diagnostico = en_rango & diag["estado_global"].notna()
        if not con_diagnostico.any():
            filas.append([nombre] + ["sin diagnóstico"] * 5)
            continue
        mascara = (
            con_diagnostico
            & diag["estado_global"].eq(estado_actual)
            & resultado.reindex(diag.index).notna()
        )
        valores = resultado.reindex(diag.index)[mascara].astype(float)
        n = int(valores.notna().sum())
        if n == 0:
            filas.append([nombre, "0", "0", "0", "sin casos", "sin casos"])
        else:
            mediana = float(valores.median())
            negativos = float((valores < 0).mean()) * 100.0
            fechas = pd.DatetimeIndex(diag.index[mascara])
            episodios = _contar_episodios_rachas(fechas)
            ventanas = _contar_ventanas_sin_solape(fechas)
            filas.append([
                nombre,
                str(n),
                str(episodios),
                str(ventanas),
                _fmt_millones(mediana, con_signo=True),
                f"{negativos:.0f}%",
            ])
    return filas


def construir_contenido(
    panel: pd.DataFrame,
    diag: pd.DataFrame,
    cobertura: pd.DataFrame,
    reglas: dict,
    catalogo: dict,
    syllabus: dict,
    glosario: dict,
) -> list[dict[str, Any]]:
    validar_syllabus_glosario(syllabus, glosario)
    indicadores, salud, _ = diagnostico.evaluar_indicadores(panel, reglas)
    vuln = diagnostico.evaluar_vulnerabilidad(panel, reglas)
    slots = construir_slots(panel, diag, indicadores, vuln, reglas, catalogo, syllabus, cobertura=cobertura)
    fecha = pd.Timestamp(diag.index[-1])
    semana = semana_ciclo(fecha, syllabus)
    leccion = leccion_por_id(syllabus, semana)
    repaso = lecciones_repaso(syllabus, semana)
    resaltador = Resaltador(list(glosario["terminos"].keys()))
    fila = diag.iloc[-1]
    cobertura_idx = _indice_cobertura(cobertura)
    metricas_por_codigo = {m.codigo: m for m in registro.METRICAS}

    def bloque_parrafo(texto: str) -> dict[str, Any]:
        return {"tipo": "parrafo", "texto": texto}

    resumen = syllabus["resumen"]
    if len(diag) <= 1:
        que_paso = _fmt(resumen["que_paso_primer_corte"], slots, resaltador)
    elif slots["luz"] != slots["luz_anterior"] or slots["estado_global"] != slots["estado_global_anterior"]:
        que_paso = _fmt(resumen["que_paso_cambio"], slots, resaltador)
    elif slots.get("eslabon_movio", "sin dato") != "sin dato":
        que_paso = _fmt(resumen["que_paso_movio"], slots, resaltador)
    else:
        que_paso = _fmt(resumen["que_paso_sin_cambio"], slots, resaltador)
    que_no_cambio = _fmt(resumen["que_no_cambio"], slots, resaltador)
    plantilla_vigilar = resumen["vigilar"] if vuln["activas"] else resumen["vigilar_sin_vulnerabilidad"]
    que_vigilar = _fmt(plantilla_vigilar, slots, resaltador)

    secciones: list[dict[str, Any]] = []
    secciones.append({
        "numero": 1,
        "titulo": TITULOS_SECCIONES[1],
        "bloques": [
            bloque_parrafo(
                "Corte: {fecha_corte} {hora_corte} · Lección {semana} de 12 · Estado: {estado_global} / luz {luz}.".format(
                    fecha_corte=slots["fecha_corte"],
                    hora_corte=slots["hora_corte"],
                    semana=semana,
                    estado_global=slots["estado_global"],
                    luz=slots["luz"],
                )
            ),
            bloque_parrafo(
                "Luz **{}** · Estado global **{}** (percentil calibrado {} del índice global) · "
                "Eslabón más débil: **{}** · Pieza más débil: {}.".format(
                    slots["luz"], slots["estado_global"], slots["pct_global"],
                    slots["eslabon_debil"], slots["pieza_debil"],
                )
            ),
            {
                "tipo": "lista",
                "items": [
                    f"**Qué pasó:** {que_paso}",
                    f"**Qué no cambió:** {que_no_cambio}",
                    f"**Qué vigilar:** {que_vigilar}",
                ],
            },
            bloque_parrafo(_fmt(resumen["nota"], slots, resaltador)),
        ],
    })

    items_repaso = []
    for lec in repaso:
        linea_repaso = _fmt(lec["repaso_linea"], slots, resaltador)
        items_repaso.append(f"**Lección {lec['id']} — {lec['titulo']}:** {linea_repaso}")
    cambios_semana = [
        f"Luz: {slots['luz_anterior']} -> {slots['luz']}." if slots["luz_anterior"] != slots["luz"]
        else f"Luz: {slots['luz']} (sin cambio).",
        f"Estado global: {slots['estado_global_anterior']} -> {slots['estado_global']}." if slots["estado_global_anterior"] != slots["estado_global"]
        else f"Estado global: {slots['estado_global']} (sin cambio).",
        f"Percentil global: {slots['pct_global_anterior']} -> {slots['pct_global']}.",
    ]
    if slots["eslabon_debil_anterior"] != slots["eslabon_debil"]:
        cambios_semana.append(
            f"Eslabón más débil: {slots['eslabon_debil_anterior']} -> {slots['eslabon_debil']}."
        )
    else:
        cambios_semana.append(f"Eslabón más débil: {slots['eslabon_debil']} (sin cambio).")
    secciones.append({
        "numero": 2,
        "titulo": TITULOS_SECCIONES[2],
        "bloques": [
            {"tipo": "subtitulo", "texto": "Conceptos que repasamos hoy"},
            {"tipo": "lista", "items": items_repaso},
            {"tipo": "subtitulo", "texto": "Cómo cambió la lectura desde el viernes pasado"},
            {"tipo": "lista", "items": cambios_semana},
        ],
    })

    secciones.append({
        "numero": 3,
        "titulo": TITULOS_SECCIONES[3],
        "bloques": [
            {"tipo": "subtitulo", "texto": f"Semana {semana} de 12: {leccion['titulo']}"},
            bloque_parrafo(f"**Qué es:** {_fmt(leccion['que_es'], slots, resaltador)}"),
            bloque_parrafo(f"**Cómo se calcula:** {_fmt(leccion['como_se_calcula'], slots, resaltador)}"),
            bloque_parrafo(f"**Qué NO es:** {_fmt(leccion['que_no_es'], slots, resaltador)}"),
            bloque_parrafo(f"**Ejemplo con el dato de hoy:** {_fmt(leccion['ejemplo'], slots, resaltador)}"),
            bloque_parrafo(f"**Dónde vive en el mapa:** {_fmt(leccion['mapa'], slots, resaltador)}"),
        ],
    })

    bloques_foto: list[dict[str, Any]] = []
    for eslabon in ESLABONES:
        prefijo = eslabon.lower()
        metricas_link = [m for m in registro.METRICAS if m.eslabon == eslabon]
        peor_codigo = str(fila[f"{eslabon}_peor"])
        peor_metrica = metricas_por_codigo[peor_codigo]
        peor_salud = float(salud[peor_codigo].iloc[-1])
        filas_tabla = []
        for metrica in metricas_link:
            valor = float(indicadores[metrica.codigo].iloc[-1])
            conocido = conocido_de_metrica(metrica, cobertura_idx)
            if metrica.puntua:
                pct = float(salud[metrica.codigo].iloc[-1])
                estado_txt = str(diagnostico.pct_a_estado(pct, reglas))
                pct_txt = _fmt_pct(pct)
            else:
                pct_txt = "contexto"
                estado_txt = "contexto"
            filas_tabla.append([
                metrica.nombre,
                _formatear_unidad(valor, metrica.unidad),
                _fmt_conocido(conocido),
                pct_txt,
                estado_txt,
                metrica.descripcion,
            ])
        bloques_foto.append({"tipo": "subtitulo", "texto": f"{eslabon} · {slots[f'{prefijo}_estado']}"})
        bloques_foto.append(bloque_parrafo(
            _fmt(
                f"Estado **{slots[f'{prefijo}_estado']}** · percentil {slots[f'{prefijo}_pct']} · "
                f"tendencia {slots[f'{prefijo}_tendencia']}. Peor pieza: {peor_metrica.nombre} "
                f"({peor_codigo}), percentil de salud {_fmt_pct(peor_salud)}, conocido "
                f"{_fmt_conocido(conocido_de_metrica(peor_metrica, cobertura_idx))}.",
                slots,
                resaltador,
            )
        ))
        bloques_foto.append(bloque_parrafo(_fmt(syllabus["eslabones"][eslabon]["explicacion"], slots, resaltador)))
        bloques_foto.append({
            "tipo": "detalles",
            "titulo": f"Detalle técnico de {eslabon}",
            "bloques": [{
                "tipo": "tabla",
                "encabezados": ["Indicador", "Valor", "Conocido", "Percentil de salud", "Estado", "Qué mide"],
                "filas": filas_tabla,
            }],
        })
    secciones.append({
        "numero": 4,
        "titulo": TITULOS_SECCIONES[4],
        "bloques": bloques_foto,
    })

    filas_diag = []
    for eslabon in ESLABONES:
        prefijo = eslabon.lower()
        filas_diag.append([
            eslabon,
            slots[f"{prefijo}_estado"],
            slots[f"{prefijo}_pct"],
            slots[f"{prefijo}_tendencia"],
            slots[f"{prefijo}_peor"],
        ])
    bloque_vuln = [
        {"tipo": "subtitulo", "texto": syllabus["diagnostico"]["vulnerabilidad_titulo"]},
    ]
    if vuln["activas"]:
        bloque_vuln.append({"tipo": "lista", "items": vuln["activas"]})
    else:
        bloque_vuln.append(bloque_parrafo("No hay banderas de vulnerabilidad activas al corte."))
    bloque_vuln.append({
        "tipo": "tabla",
        "encabezados": ["Bandera de vulnerabilidad", "Valor"],
        "filas": [
            ["Colchón ON RRP (% del máximo histórico)", slots["rrp_pct_max"]],
            ["Colchón ON RRP agotado (<5%)", slots["rrp_agotado"]],
            ["Drenaje TGA con reservas cayendo (4s)", slots["drenaje_tga"]],
            ["Fed apretando con colchón bajo", slots["fed_apretando"]],
            ["Presión SOFR-IORB (percentil histórico)", slots["presion_pct"]],
            ["Uso del SRP creciendo (promedio 4s)", slots["srp_creciente"]],
        ],
    })
    secciones.append({
        "numero": 5,
        "titulo": TITULOS_SECCIONES[5],
        "bloques": [
            bloque_parrafo(_fmt(syllabus["diagnostico"]["intro"], slots, resaltador)),
            {
                "tipo": "tabla",
                "encabezados": ["Eslabón", "Estado", "Percentil", "Tendencia", "Peor pieza"],
                "filas": filas_diag,
            },
            bloque_parrafo(
                _fmt(
                    f"Hoy: luz **{slots['luz']}**, estado global **{slots['estado_global']}** "
                    f"({slots['pct_global']}), eslabón más débil **{slots['eslabon_debil']}**, "
                    f"pieza más débil {slots['pieza_debil']}. Lleva {slots['semanas_global_estado_txt']} "
                    f"en el estado global actual y {slots['semanas_eslabon_debil_txt']} "
                    f"con el mismo eslabón débil. Tendencia global: {slots['global_tendencia']}.",
                    slots,
                    resaltador,
                )
            ),
            bloque_parrafo(_fmt(syllabus["diagnostico"]["fondeo_doble_capa"], slots, resaltador)),
            {"tipo": "subtitulo", "texto": "Qué cambiaría la lectura"},
            bloque_parrafo(_fmt(syllabus["lectura_cambia"]["actual"], slots, resaltador)),
            bloque_parrafo(_fmt(syllabus["lectura_cambia"]["mejorar"], slots, resaltador)),
            bloque_parrafo(
                _fmt(
                    syllabus["lectura_cambia"][
                        "empeorar_crisis" if slots["estado_global"] == "CRISIS" else "empeorar"
                    ],
                    slots,
                    resaltador,
                )
            ),
            *bloque_vuln,
            {"tipo": "subtitulo", "texto": "Prueba de transmisión (contexto)"},
            bloque_parrafo(
                _fmt(syllabus["diagnostico"]["transmision_prueba"], slots, resaltador)
            ),
        ],
    })

    historia = syllabus["historia"]
    filas_historia = _tabla_cuerpo(panel, diag, syllabus)
    fila_todas = filas_historia[0]
    estado_actual = str(diag["estado_global"].iloc[-1])
    liquidez_hist = panel["Liquidez_neta"].astype(float)
    resultado_hist = (liquidez_hist.shift(-4) - liquidez_hist).reindex(diag.index)
    diag_mask = diag["estado_global"].notna() & resultado_hist.notna()
    base_vals = resultado_hist[diag_mask]
    actual_mask = diag_mask & diag["estado_global"].eq(estado_actual)
    n_actual = int(resultado_hist[actual_mask].notna().sum())
    if str(fila_todas[1]).isdigit() and int(fila_todas[1]) > 0:
        resumen_historia = (
            f"Resultado histórico (todas las épocas): {fila_todas[1]} semanas con estado "
            f"{estado_actual} y resultado posterior; mediana {fila_todas[4]}; "
            f"{fila_todas[5]} de los cambios fueron negativos."
        )
    else:
        resumen_historia = "No hay semanas con resultado histórico para el estado actual."
    if len(base_vals):
        racha_actual = int(diag["semanas_global_en_estado"].iloc[-1])
        idx_racha = diag.index[-racha_actual:] if racha_actual > 0 else diag.index[:0]
        aporte_racha = int(resultado_hist.reindex(idx_racha).notna().sum())
        base_historia = (
            f"Base de comparación (todas las semanas diagnosticadas): {len(base_vals)} semanas "
            f"con resultado posterior; mediana {_fmt_millones(float(base_vals.median()), con_signo=True)}; "
            f"{float((base_vals < 0).mean()) * 100:.0f}% de los cambios fueron negativos. "
            f"La racha actual de {estado_actual} aporta {aporte_racha} de las {n_actual} semanas "
            f"con resultado: la muestra es chica."
        )
    else:
        base_historia = "No hay semanas diagnosticadas con resultado posterior."
    frec_estados = diag["estado_global"].dropna().value_counts(normalize=True)
    frec_obj = reglas["estado_global"]["frecuencias_objetivo"]
    frec_historia = (
        "Frecuencias realizadas en el histórico PIT ("
        f"{int(diag['estado_global'].notna().sum())} semanas): "
        + ", ".join(
            f"{estado} {frec_estados.get(estado, 0.0):.1%}"
            for estado in ("CRISIS", "ESTRES", "ATENCION", "SANO")
        )
        + " vs objetivo "
        + ", ".join(
            f"{estado} {float(frec_obj[clave]):.0%}"
            for estado, clave in (
                ("CRISIS", "crisis"), ("ESTRES", "estres"),
                ("ATENCION", "atencion"), ("SANO", "sano"),
            )
        )
        + ". Detalle por época en outputs/sensibilidad.md."
    )
    secciones.append({
        "numero": 6,
        "titulo": TITULOS_SECCIONES[6],
        "bloques": [
            bloque_parrafo(_fmt(historia["situacion"], slots, resaltador)),
            bloque_parrafo(_fmt(historia["variable"], slots, resaltador)),
            bloque_parrafo(resumen_historia),
            bloque_parrafo(base_historia),
            bloque_parrafo(frec_historia),
            {
                "tipo": "tabla",
                "encabezados": [
                    "Época", "n (semanas)", "Episodios (rachas)",
                    "Ventanas 4s sin solape", "Mediana del cambio", "% negativos",
                ],
                "filas": filas_historia,
            },
            bloque_parrafo(_fmt(historia["solapamiento"], slots, resaltador)),
            bloque_parrafo(_fmt(historia["aviso"], slots, resaltador)),
        ],
    })

    secciones.append({
        "numero": 7,
        "titulo": TITULOS_SECCIONES[7],
        "bloques": [
            {"tipo": "lista_ordenada", "items": list(syllabus["decision"])},
            bloque_parrafo("Estas preguntas son para tu decisión personal. El informe no recomienda comprar ni vender."),
        ],
    })

    ejercicios = []
    for ejercicio in leccion["ejercicio"]:
        ejercicios.append({
            "tipo": "detalles",
            "titulo": f"[{ejercicio['tipo']}] {ejercicio['pregunta']}",
            "bloques": [bloque_parrafo(f"Respuesta: {ejercicio['respuesta']}")],
        })
    items_glosario = [
        f"**{termino}**: {definicion.strip()}"
        for termino, definicion in glosario["terminos"].items()
    ]
    filas_cobertura = []
    for _, fila_cob in cobertura.iterrows():
        notas = "" if pd.isna(fila_cob["notas"]) else str(fila_cob["notas"])
        conocido = pd.Timestamp(fila_cob["conocido_en"])
        filas_cobertura.append([
            str(fila_cob["serie"]),
            str(fila_cob["fuente"]),
            str(fila_cob["ultima_observacion"]),
            _fmt_conocido(conocido),
            str(int(fila_cob["antiguedad_dias_observacion"])),
            str(fila_cob["unidades_panel"]),
            notas,
        ])
    limites = [f"**{tema}:** {texto}" for tema, texto in auditoria.LIMITES]
    secciones.append({
        "numero": 8,
        "titulo": TITULOS_SECCIONES[8],
        "bloques": [
            {"tipo": "subtitulo", "texto": "Mini-ejercicio (respuestas ocultas)"},
            *ejercicios,
            {"tipo": "subtitulo", "texto": "Glosario acumulado"},
            {"tipo": "lista", "items": items_glosario},
            {"tipo": "subtitulo", "texto": "Cobertura y fuentes (último corte)"},
            bloque_parrafo(
                "Solo fuentes oficiales y gratuitas. Cada serie muestra su última observación, "
                "la fecha y hora en que se conoció (hora de Nueva York, ET) y su antigüedad."
            ),
            {
                "tipo": "detalles",
                "titulo": "Tabla de cobertura (serie, fuente, observación, conocido, unidades)",
                "bloques": [{
                    "tipo": "tabla",
                    "encabezados": ["Serie", "Fuente", "Última observación", "Conocido en", "Antigüedad (días)", "Unidades del panel", "Notas"],
                    "filas": filas_cobertura,
                }],
            },
            {"tipo": "subtitulo", "texto": "Límites declarados"},
            {"tipo": "lista", "items": limites},
        ],
    })

    return secciones


def render_md(sections: list[dict[str, Any]], encabezado: str) -> str:
    def render_bloques(bloques: list[dict[str, Any]], nivel: int = 0) -> list[str]:
        salida: list[str] = []
        for bloque in bloques:
            tipo = bloque["tipo"]
            if tipo == "parrafo":
                salida.extend([bloque["texto"], ""])
            elif tipo == "subtitulo":
                salida.extend([f"{'#' * min(6, 3 + nivel)} {bloque['texto']}", ""])
            elif tipo == "lista":
                salida.extend([f"- {item}" for item in bloque["items"]])
                salida.append("")
            elif tipo == "lista_ordenada":
                salida.extend([f"{i}. {item}" for i, item in enumerate(bloque["items"], 1)])
                salida.append("")
            elif tipo == "tabla":
                encabezados = bloque["encabezados"]
                salida.append("| " + " | ".join(encabezados) + " |")
                salida.append("|" + "|".join(["---"] * len(encabezados)) + "|")
                for fila in bloque["filas"]:
                    celdas = [str(celda).replace("|", "\\|").replace("\n", " ") for celda in fila]
                    salida.append("| " + " | ".join(celdas) + " |")
                salida.append("")
            elif tipo == "detalles":
                salida.append("<details>")
                salida.append(f"<summary>{bloque['titulo']}</summary>")
                salida.append("")
                salida.extend(render_bloques(bloque["bloques"], nivel + 1))
                salida.append("</details>")
                salida.append("")
            else:
                raise RuntimeError(f"Informe: tipo de bloque desconocido: {tipo}")
        return salida

    lineas = [
        "# ACUEDUCTO v3 — Informe-clase semanal",
        "",
        encabezado,
        "",
        f"## 1. {sections[0]['titulo']}",
        "",
    ]
    lineas.extend(render_bloques(sections[0]["bloques"]))
    lineas.extend([
        "<details>",
        "<summary>Clase completa (secciones 2 a 8)</summary>",
        "",
    ])
    for seccion in sections[1:]:
        lineas.extend([f"## {seccion['numero']}. {seccion['titulo']}", ""])
        lineas.extend(render_bloques(seccion["bloques"]))
    lineas.extend(["</details>", ""])
    return "\n".join(lineas)


def _inline_html(texto: str) -> str:
    escapado = html.escape(str(texto))
    return re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", escapado)


def render_html(sections: list[dict[str, Any]], encabezado: str) -> str:
    def render_bloques(bloques: list[dict[str, Any]]) -> str:
        partes: list[str] = []
        for bloque in bloques:
            tipo = bloque["tipo"]
            if tipo == "parrafo":
                partes.append(f"<p>{_inline_html(bloque['texto'])}</p>")
            elif tipo == "subtitulo":
                partes.append(f"<h3>{_inline_html(bloque['texto'])}</h3>")
            elif tipo == "lista":
                items = "".join(f"<li>{_inline_html(item)}</li>" for item in bloque["items"])
                partes.append(f"<ul>{items}</ul>")
            elif tipo == "lista_ordenada":
                items = "".join(f"<li>{_inline_html(item)}</li>" for item in bloque["items"])
                partes.append(f"<ol>{items}</ol>")
            elif tipo == "tabla":
                encabezados = "".join(f"<th>{_inline_html(c)}</th>" for c in bloque["encabezados"])
                filas = []
                for fila in bloque["filas"]:
                    celdas = "".join(f"<td>{_inline_html(c)}</td>" for c in fila)
                    filas.append(f"<tr>{celdas}</tr>")
                partes.append(
                    f'<div class="tabla"><table><thead><tr>{encabezados}</tr></thead>'
                    f"<tbody>{''.join(filas)}</tbody></table></div>"
                )
            elif tipo == "detalles":
                partes.append(
                    f"<details><summary>{_inline_html(bloque['titulo'])}</summary>"
                    f"{render_bloques(bloque['bloques'])}</details>"
                )
            else:
                raise RuntimeError(f"Informe: tipo de bloque desconocido: {tipo}")
        return "".join(partes)

    cuerpo_resumen = render_bloques(sections[0]["bloques"])
    cuerpo_clase = "".join(
        f'<section id="s{sec["numero"]}"><h2>{sec["numero"]}. {html.escape(sec["titulo"])}</h2>'
        f"{render_bloques(sec['bloques'])}</section>"
        for sec in sections[1:]
    )
    return f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ACUEDUCTO v3 — Informe-clase semanal</title>
<style>
body {{ font-family: system-ui, sans-serif; line-height: 1.5; margin: 0; background: #f7f7f5; color: #1f2328; }}
main {{ max-width: 1040px; margin: 0 auto; padding: 24px; }}
header {{ border-bottom: 3px solid #1f2328; margin-bottom: 16px; }}
header h1 {{ margin-bottom: 4px; }}
.meta {{ color: #57606a; }}
details {{ background: #fff; border: 1px solid #d0d7de; border-radius: 8px; padding: 12px 16px; margin: 12px 0; }}
summary {{ cursor: pointer; font-weight: 600; }}
section {{ background: #fff; border: 1px solid #d0d7de; border-radius: 8px; padding: 12px 18px; margin: 14px 0; }}
.tabla {{ overflow-x: auto; }}
table {{ border-collapse: collapse; width: 100%; margin: 8px 0; font-size: 0.92em; }}
th, td {{ border: 1px solid #d0d7de; padding: 6px 8px; text-align: left; vertical-align: top; }}
th {{ background: #f0f3f6; }}
.nota {{ color: #57606a; font-size: 0.92em; }}
</style>
</head>
<body>
<main>
<header>
<h1>ACUEDUCTO v3 — Informe-clase semanal</h1>
<p class="meta">{_inline_html(encabezado)}</p>
</header>
<section id="s1">
<h2>1. {html.escape(sections[0]['titulo'])}</h2>
{cuerpo_resumen}
</section>
<details class="clase">
<summary>Clase completa (secciones 2 a 8)</summary>
{cuerpo_clase}
</details>
<p class="nota">Documento reproducible por corte: no lleva hora de ejecución. Sin recomendaciones de compra o venta.</p>
</main>
</body>
</html>
"""


def generar_informe(
    panel: pd.DataFrame,
    diag: pd.DataFrame,
    cobertura: pd.DataFrame,
    reglas: dict | None = None,
    catalogo: dict | None = None,
    syllabus: dict | None = None,
    glosario: dict | None = None,
) -> dict[str, Any]:
    reglas = reglas or diagnostico.cargar_reglas()
    catalogo = catalogo or cargar_catalogo()
    syllabus = syllabus or cargar_syllabus()
    glosario = glosario or cargar_glosario()
    secciones = construir_contenido(panel, diag, cobertura, reglas, catalogo, syllabus, glosario)
    fecha = str(pd.Timestamp(diag.index[-1]).date())
    semana = semana_ciclo(fecha, syllabus)
    leccion = leccion_por_id(syllabus, semana)
    encabezado = (
        f"Corte: {fecha} {HORA_CORTE} · Ciclo semanal: lección {semana} de 12 "
        f"({leccion['titulo']}) · Documento reproducible por corte (sin marca de ejecución)."
    )
    markdown = render_md(secciones, encabezado)
    documento_html = render_html(secciones, encabezado)
    return {
        "markdown": markdown,
        "html": documento_html,
        "secciones": secciones,
        "semana": semana,
        "leccion": leccion,
        "fecha_corte": fecha,
        "encabezado": encabezado,
    }


def recolectar_entrada() -> dict[str, Any]:
    catalogo = cargar_catalogo()
    fuentes = cargar_fuentes()
    reglas = diagnostico.cargar_reglas()
    panel = construir_panel(catalogo, fuentes)
    diag = diagnostico.calcular_diagnostico(panel, reglas)
    versiones = {codigo: fred.cargar_versiones(codigo, catalogo) for codigo in catalogo["series"]}
    cot = cftc.cargar_cot(fuentes)
    sofr_nyfed = nyfed.cargar_sofr(fuentes)
    srp_diario = nyfed.cargar_srp_diario(fuentes)
    cobertura = auditoria.construir_cobertura(catalogo, panel, versiones, sofr_nyfed, srp_diario, cot)
    return {
        "panel": panel,
        "diag": diag,
        "cobertura": cobertura,
        "reglas": reglas,
        "catalogo": catalogo,
    }


def _escribir_atomico(ruta: Path, contenido: str) -> None:
    temporal = ruta.with_suffix(ruta.suffix + ".tmp")
    temporal.write_bytes(contenido.replace("\r\n", "\n").encode("utf-8"))
    temporal.replace(ruta)


def escribir_informe(resultado: dict[str, Any]) -> tuple[Path, Path]:
    OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)
    _escribir_atomico(INFORME_MD, resultado["markdown"])
    _escribir_atomico(INFORME_HTML, resultado["html"])
    return INFORME_MD, INFORME_HTML


def main(argv: list[str] | None = None) -> int:
    try:
        entrada = recolectar_entrada()
        resultado = generar_informe(**entrada)
        md_path, html_path = escribir_informe(resultado)
    except Exception as exc:
        print(f"  FALLO INFORME: {exc}")
        return 1
    print(
        f"  OK INFORME: corte {resultado['fecha_corte']}, semana {resultado['semana']} "
        f"({resultado['leccion']['titulo']}) -> {md_path} y {html_path}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
