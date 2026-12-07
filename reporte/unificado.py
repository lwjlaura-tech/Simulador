"""Reporte HTML unificado: pestañas de CPU y de gestión de memoria."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Sequence

from memoria import SimuladorMemoria
from planificacion import PlanificadorBase, ejecutar_todas
from planificacion.vistas import construir_variantes
from procesos import Proceso
from reporte.estilos_cpu import ESTILO_CPU
from reporte.estilos_memoria import ESTILO_MEMORIA
from reporte.html_cpu import cuerpo_html, datos_graficos
from reporte.html_memoria import cuerpo_memoria, datos_memoria
from reporte.script_cpu import SCRIPT_CPU
from reporte.script_memoria import SCRIPT_MEMORIA
from tema import estilos_como_css

PLANTILLA_UNIFICADA = """<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Simulador de Sistemas Operativos</title>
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
    margin: 0; padding: 0 20px 80px;
}
.envoltorio { max-width: 1180px; margin: 0 auto; }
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
.pestanas-principales {
    position: sticky; top: 0; z-index: 60;
    display: flex; flex-wrap: wrap; gap: 10px; align-items: center;
    background: var(--carta); border: 1px solid var(--borde);
    border-radius: 13px; padding: 12px 16px; margin: 22px 0;
    box-shadow: 0 8px 24px rgba(0, 0, 0, 0.35);
}
.pestana-principal {
    font: inherit; font-size: 15px; cursor: pointer; font-weight: 600;
    background: var(--fondo-alterno); color: var(--texto);
    border: 1px solid var(--borde); border-radius: 10px; padding: 9px 20px;
}
.pestana-principal:hover { border-color: var(--acento); }
.pestana-principal.activa { background: var(--acento); color: #12161f; border-color: var(--acento); }
#tab-planificacion .controles { top: 74px; }
__ESTILO_CPU__
__ESTILO_MEMORIA__
</style>
</head>
<body>
<div class="envoltorio">
  <nav class="pestanas-principales">
    <button class="pestana-principal activa" data-tab="planificacion" type="button">Planificación de CPU</button>
    <button class="pestana-principal" data-tab="memoria" type="button">Gestión de Memoria</button>
  </nav>
  <div id="tab-planificacion" class="tab-panel">
__CUERPO_CPU__
  </div>
  <div id="tab-memoria" class="tab-panel" style="display:none">
__CUERPO_MEMORIA__
  </div>
</div>
<script>
__SCRIPT_PESTANAS__
</script>
<script>
__SCRIPT_CPU__
</script>
<script>
__SCRIPT_MEMORIA__
</script>
</body>
</html>
"""

SCRIPT_PESTANAS = """
(function () {
    const INICIAL = "__TAB_INICIAL__";
    const botones = document.querySelectorAll('.pestana-principal');
    function activar(nombre) {
        botones.forEach(function (b) {
            b.classList.toggle('activa', b.getAttribute('data-tab') === nombre);
        });
        document.querySelectorAll('.tab-panel').forEach(function (panel) {
            panel.style.display = (panel.id === 'tab-' + nombre) ? '' : 'none';
        });
    }
    botones.forEach(function (b) {
        b.addEventListener('click', function () { activar(b.getAttribute('data-tab')); });
    });
    activar(INICIAL);
})();
"""


def generar_reporte_unificado(
    procesos: Sequence[Proceso],
    planificadores: Sequence[PlanificadorBase],
    escenarios_memoria: Sequence[SimuladorMemoria],
    configuracion_memoria: dict,
    ruta_salida: str | Path = "reporte.html",
    tab_inicial: str = "planificacion",
    procesos_memoria: Sequence[Proceso] | None = None,
    quantum: int = 2,
) -> Path:
    """Escribe el reporte con las dos pestañas y devuelve su ruta."""
    ejecutar_todas(planificadores)
    vistas_sin_cs, vistas_con_cs = construir_variantes(planificadores)

    cuerpo_cpu = cuerpo_html(vistas_sin_cs, vistas_con_cs, procesos, "", quantum)
    cuerpo_mem = cuerpo_memoria(escenarios_memoria, configuracion_memoria)

    datos_gantt = json.dumps(
        datos_graficos(vistas_sin_cs, vistas_con_cs, procesos, quantum),
        ensure_ascii=True,
    )
    script_cpu = SCRIPT_CPU.replace("__DATOS__", datos_gantt)

    datos_mem = json.dumps(
        datos_memoria(escenarios_memoria, configuracion_memoria, procesos_memoria),
        ensure_ascii=True,
    )
    script_mem = SCRIPT_MEMORIA.replace("__DATOS_MEMORIA__", datos_mem)

    script_pestanas = SCRIPT_PESTANAS.replace("__TAB_INICIAL__", tab_inicial)

    html = (
        PLANTILLA_UNIFICADA
        .replace("__VARIABLES_TEMA__", estilos_como_css())
        .replace("__ESTILO_CPU__", ESTILO_CPU)
        .replace("__ESTILO_MEMORIA__", ESTILO_MEMORIA)
        .replace("__CUERPO_CPU__", cuerpo_cpu)
        .replace("__CUERPO_MEMORIA__", cuerpo_mem)
        .replace("__SCRIPT_PESTANAS__", script_pestanas)
        .replace("__SCRIPT_CPU__", script_cpu)
        .replace("__SCRIPT_MEMORIA__", script_mem)
    )

    destino = Path(ruta_salida)
    destino.write_text(html, encoding="utf-8")
    return destino
