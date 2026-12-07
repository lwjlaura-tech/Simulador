"""Generación del reporte HTML de la planificación de CPU."""

from __future__ import annotations

import json
from html import escape
from pathlib import Path
from typing import Sequence

from planificacion import PlanificadorBase, ejecutar_todas
from planificacion.vistas import construir_variantes
from procesos import Proceso
from reporte.estilos_cpu import ESTILO_CPU
from reporte.script_cpu import SCRIPT_CPU
from tema import TIEMPO_CONTEXT_SWITCH, TEMA, color_de_proceso, estilos_como_css

PLANTILLA_CPU = """<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Políticas de planificación de CPU</title>
<style>
:root {
__VARIABLES_TEMA__
    --acento-seccion: var(--acento);
}
body {
    background: var(--fondo);
    color: var(--texto);
    font-family: 'Segoe UI', Roboto, system-ui, -apple-system, sans-serif;
    line-height: 1.55;
}
.globo {
    position: fixed; z-index: 99; pointer-events: none; opacity: 0;
    background: #0d1119; color: #e6ebf5; border: 1px solid var(--borde);
    padding: 6px 11px; border-radius: 8px; font-size: 12.5px;
    font-family: 'Cascadia Mono', Consolas, monospace;
    box-shadow: 0 6px 20px rgba(0, 0, 0, 0.45); transition: opacity .12s;
}
rect.barra { cursor: pointer; }
rect.barra:hover { stroke: #ffffff; stroke-width: 1.6; }
rect.barra-cs { cursor: help; }
__ESTILO_CPU__
</style>
</head>
<body>
<div class="envoltorio">
__CUERPO__
</div>
<script>
__SCRIPT__
</script>
</body>
</html>
"""


def tabla_html(
    encabezados: Sequence[str],
    filas: Sequence[Sequence],
    pie: Sequence | None = None,
    celdas_destacadas: Sequence[bool] | None = None,
) -> str:
    """Arma una tabla HTML. `celdas_destacadas` marca con la clase 'mejor'."""
    partes = ['<table class="tabla"><thead><tr>']
    partes += [f"<th>{escape(titulo)}</th>" for titulo in encabezados]
    partes.append("</tr></thead><tbody>")

    for indice, fila in enumerate(filas):
        partes.append("<tr>")
        for posicion, celda in enumerate(fila):
            clase = ""
            if celdas_destacadas and indice in celdas_destacadas and posicion == 1:
                clase = ' class="mejor"'
            partes.append(f"<td{clase}>{escape(str(celda))}</td>")
        partes.append("</tr>")

    partes.append("</tbody>")
    if pie:
        partes.append("<tfoot><tr>")
        partes += [f"<td>{escape(str(celda))}</td>" for celda in pie]
        partes.append("</tr></tfoot>")
    partes.append("</table>")
    return "".join(partes)


def seccion_carga(procesos: Sequence[Proceso]) -> str:
    """La primera sección: la tabla con los N procesos que se van a simular."""
    filas = [[p.id, p.t_llegada, p.duracion, p.tamano] for p in procesos]
    return f"""
<section class="seccion">
  <h2 class="titulo-seccion"><span class="numero">N</span>Carga de trabajo</h2>
  {tabla_html(["Proceso", "T. Llegada", "Duración", "Tamaño (KB)"], filas)}
</section>
"""


def controles_html(quantum: int = 2) -> str:
    """Barra con el interruptor de contexto y los controles de reproducción."""
    return f"""
<div class="controles">
  <button id="boton-cs" class="boton" type="button" aria-pressed="false">Cambio de contexto: OFF</button>
  <button id="boton-play" class="boton boton-primario" type="button">Reproducir</button>
  <button id="boton-reset" class="boton" type="button">Reiniciar</button>
  <label class="control-quantum">Quantum RR
    <input id="quantum" type="number" min="1" step="1" value="{int(quantum)}">
  </label>
  <label class="control-velocidad">Velocidad
    <select id="velocidad">
      <option value="lenta">Lenta</option>
      <option value="normal" selected>Normal</option>
      <option value="rapida">Rápida</option>
    </select>
  </label>
</div>
"""


def seccion_politica(vista: dict, numero: int, indice: int, clave: str) -> str:
    """Una sección por política: su Gantt, sus colas y su tabla de métricas."""
    resumen = vista["resumen"]
    filas = [
        [p["id"], p["t_llegada"], p["duracion"], p["tf"], p["tr"], p["te"]]
        for p in vista["procesos"]
    ]
    pie = [
        "PROMEDIO", "",
        round(resumen["rafaga_total"], 2),
        round(resumen["tf_prom"], 2),
        round(resumen["tr_prom"], 2),
        round(resumen["te_prom"], 2),
    ]

    return f"""
<section class="seccion" style="--acento-seccion: {vista['acento']}">
  <h2 class="titulo-seccion">
    <span class="numero">{numero}</span><span id="nombre-{clave}-{indice}">{escape(vista['nombre'])}</span>
  </h2>
  <p class="descripcion">{escape(vista['descripcion'])}</p>
  <p class="rotulo">Diagrama de Gantt</p>
  <div class="contiene-gantt"><div id="gantt-{clave}-{indice}"></div></div>
  <p class="rotulo">Estado de las colas</p>
  <div class="colas" id="colas-{clave}-{indice}">
    <div class="cola" data-cola="cpu"><h4>CPU</h4><div class="chips"></div></div>
    <div class="cola" data-cola="listos"><h4>Listos</h4><div class="chips"></div></div>
    <div class="cola" data-cola="terminados"><h4>Terminados</h4><div class="chips"></div></div>
  </div>
  <p class="rotulo">Métricas por proceso</p>
  <div id="tabla-{clave}-{indice}">
    {tabla_html(["Proceso", "T. Llegada", "Ráfaga", "T. Fin (TF)", "Retorno (TR)",
                 "Espera (TE)"], filas, pie=pie)}
  </div>
</section>
"""


def seccion_comparativa(vistas: Sequence[dict], con_cs: bool, clave: str) -> str:
    """Tabla final que enfrenta a las cuatro políticas de una variante."""
    mejor_te = min(v["resumen"]["te_prom"] for v in vistas)
    indice_mejor = next(
        i for i, v in enumerate(vistas) if v["resumen"]["te_prom"] == mejor_te
    )

    encabezados = ["Política", "Espera prom.", "Retorno prom.", "TF prom.",
                   "Peor espera", "Franjas"]
    if con_cs:
        encabezados.append("Cambios")
    encabezados.append("Duración total")

    filas, destacadas = [], []
    for indice, vista in enumerate(vistas):
        resumen = vista["resumen"]
        fila = [
            vista["nombre"],
            f"{resumen['te_prom']:.2f}",
            f"{resumen['tr_prom']:.2f}",
            f"{resumen['tf_prom']:.2f}",
            resumen["te_max"],
            len(vista["bloques"]),
        ]
        if con_cs:
            fila.append(len(vista["bloques_cs"]))
        fila.append(vista["tiempo_total"])
        filas.append(fila)
        if indice == indice_mejor:
            destacadas.append(indice)

    return f"""
<section class="seccion">
  <h2 class="titulo-seccion"><span class="numero">Σ</span>Comparativa de las cuatro políticas</h2>
  <div id="comparativa-{clave}">
    {tabla_html(encabezados, filas, celdas_destacadas=destacadas)}
  </div>
</section>
"""


def datos_graficos(
    vistas_sin_cs: Sequence[dict],
    vistas_con_cs: Sequence[dict],
    procesos: Sequence[Proceso] | None = None,
    quantum: int = 2,
) -> dict:
    """Arma el diccionario que el JavaScript usa para dibujar y animar."""

    def juego(vistas: Sequence[dict], clave: str, con_cs: bool) -> dict:
        graficos = []
        for indice, vista in enumerate(vistas):
            ids = vista["ids"]
            colores = {
                id_proceso: color_de_proceso(posicion)
                for posicion, id_proceso in enumerate(ids)
            }
            graficos.append({
                "contenedor": f"gantt-{clave}-{indice}",
                "colas": f"colas-{clave}-{indice}",
                "tiempo_total": vista["tiempo_total"],
                "procesos": ids,
                "colores": colores,
                "con_cs": con_cs,
                "bloques": [
                    {"id": b.id_proceso, "inicio": b.inicio, "fin": b.fin}
                    for b in vista["bloques"]
                ],
                "bloques_cs": [
                    {"inicio": b.inicio, "fin": b.fin} for b in vista["bloques_cs"]
                ],
                "info": [
                    {"id": f["id"], "llegada": f["t_llegada"], "tf": f["tf"]}
                    for f in vista["procesos"]
                ],
            })
        return {"graficos": graficos}

    def metadatos(vistas: Sequence[dict]) -> list:
        return [
            {
                "nombre": vista["nombre"],
                "te_prom": vista["resumen"]["te_prom"],
                "tr_prom": vista["resumen"]["tr_prom"],
                "tf_prom": vista["resumen"]["tf_prom"],
                "te_max": vista["resumen"]["te_max"],
                "rafaga_total": vista["resumen"]["rafaga_total"],
                "franjas": len(vista["bloques"]),
                "cambios": len(vista["bloques_cs"]),
                "tiempo_total": vista["tiempo_total"],
                "filas": vista["procesos"],
            }
            for vista in vistas
        ]

    return {
        "sin_cs": juego(vistas_sin_cs, "sin-cs", False),
        "con_cs": juego(vistas_con_cs, "con-cs", True),
        "estilos": {
            "borde": TEMA["borde"],
            "fondo": TEMA["carta"],
            "texto": TEMA["texto"],
            "textoSuave": TEMA["texto_suave"],
        },
        "procesos": [
            {
                "id": p.id,
                "t_llegada": p.t_llegada,
                "duracion": p.duracion,
                "tamano": p.tamano,
                "prioridad": p.prioridad,
            }
            for p in (procesos or [])
        ],
        "quantum": int(quantum),
        "tiempo_contexto": TIEMPO_CONTEXT_SWITCH,
        "meta": {
            "sin_cs": metadatos(vistas_sin_cs),
            "con_cs": metadatos(vistas_con_cs),
        },
    }


def cuerpo_html(
    vistas_sin_cs: Sequence[dict],
    vistas_con_cs: Sequence[dict],
    procesos: Sequence[Proceso],
    origen: str,
    quantum: int,
) -> str:
    """Construye todo el contenido visible de la página."""
    portada = f"""
<header class="seccion portada">
  <h1>Simulador de políticas de planificación de CPU</h1>
  <p class="subtitulo">FCFS &nbsp;·&nbsp; SJF &nbsp;·&nbsp; SRTF &nbsp;·&nbsp; Round Robin</p>
</header>
"""

    def vista_completa(vistas: Sequence[dict], clave: str, con_cs: bool) -> str:
        secciones = []
        for numero, vista in enumerate(vistas, start=1):
            secciones.append(seccion_politica(vista, numero, numero - 1, clave))
        secciones.append(seccion_comparativa(vistas, con_cs, clave))
        return "".join(secciones)

    return (
        portada
        + controles_html(quantum)
        + seccion_carga(procesos)
        + f'<div id="vista-sin-cs">{vista_completa(vistas_sin_cs, "sin-cs", False)}</div>'
        + f'<div id="vista-con-cs">{vista_completa(vistas_con_cs, "con-cs", True)}</div>'
    )


def generar_reporte_html(
    procesos: Sequence[Proceso],
    planificadores: Sequence[PlanificadorBase],
    ruta_salida: str | Path = "reporte.html",
    origen: str = "",
    quantum: int = 2,
) -> Path:
    """
    Escribe el reporte completo en un solo archivo HTML y devuelve su ruta.
    Las políticas se simulan aquí si aún no se habían corrido.
    """
    ejecutar_todas(planificadores)
    vistas_sin_cs, vistas_con_cs = construir_variantes(planificadores)
    destino = Path(ruta_salida)

    cuerpo = cuerpo_html(vistas_sin_cs, vistas_con_cs, procesos, origen, quantum)
    datos = json.dumps(
        datos_graficos(vistas_sin_cs, vistas_con_cs, procesos, quantum),
        ensure_ascii=True,
    )
    script = SCRIPT_CPU.replace("__DATOS__", datos)

    html = (
        PLANTILLA_CPU
        .replace("__VARIABLES_TEMA__", estilos_como_css())
        .replace("__ESTILO_CPU__", ESTILO_CPU)
        .replace("__CUERPO__", cuerpo)
        .replace("__SCRIPT__", script)
    )

    destino.write_text(html, encoding="utf-8")
    return destino
