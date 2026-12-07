"""Generación del contenido y los datos del reporte de memoria."""

from __future__ import annotations

from typing import Sequence

from memoria import CONFIGURACION_MEMORIA, SimuladorMemoria
from procesos import Proceso, clave_de_orden
from tema import color_de_proceso


def cuerpo_memoria(
    escenarios: Sequence[SimuladorMemoria],
    configuracion: dict | None = None,
    procesos: Sequence[Proceso] | None = None,
) -> str:
    """Construye la sección visible de la pestaña de memoria."""
    configuracion = configuracion or CONFIGURACION_MEMORIA
    total = configuracion["memoria_total"]
    so = configuracion["tamano_so"]
    fijos = configuracion.get("tamanos_fijos", [])
    cantidad = len(fijos)
    suma_fijos = sum(int(t) for t in fijos)

    return f"""
<section class="seccion">
  <h2 class="titulo-seccion"><span class="numero">M</span>Gestión de espacio de memoria</h2>
  <p class="descripcion" id="memoria-descripcion">
    Simulación del estado de la memoria en cada instante de tiempo. Combina la
    política de planificación (orden de ingreso), la política de ajuste
    (Primer, Mejor o Peor Ajuste) y el esquema de particionamiento
    (fijas o dinámicas).
  </p>

  <div class="memoria-config">
    <h3 class="subtitulo-memoria">Configuración de la memoria</h3>
    <div class="memoria-config-grid">
      <label>Memoria total (KB)
        <input id="memoria-total" type="number" min="1" step="1" value="{total}">
      </label>
      <label>Memoria del S.O. (KB)
        <input id="memoria-so" type="number" min="0" step="1" value="{so}">
      </label>
      <label>Cantidad de particiones fijas
        <input id="memoria-cantidad" type="number" min="1" max="30" step="1" value="{cantidad}">
      </label>
    </div>
    <p class="rotulo">Tamaño de cada partición fija (KB)</p>
    <div class="memoria-particiones" id="memoria-particiones"></div>
    <div class="memoria-config-pie">
      <button id="memoria-aplicar" class="boton boton-primario" type="button">Aplicar configuración</button>
      <span class="memoria-config-resumen" id="memoria-config-resumen">
        SO {so} KB · {cantidad} particiones ({suma_fijos} KB) · Total {total} KB
      </span>
    </div>
    <p class="nota-config">
      Los tamaños de las particiones solo se usan en el modo de particiones
      fijas. La memoria total y la del S.O. se usan en ambos modos.
    </p>
    <div class="aviso-memoria" id="memoria-config-error" style="display:none"></div>
  </div>

  <div class="memoria-selectores">
    <label>Particionamiento
      <select id="memoria-modo">
        <option value="fijo">Particiones fijas</option>
        <option value="dinamico" selected>Particiones dinámicas</option>
      </select>
    </label>
    <label>Política de ajuste
      <select id="memoria-ajuste">
        <option value="Primer Ajuste" selected>Primer Ajuste</option>
        <option value="Mejor Ajuste">Mejor Ajuste</option>
        <option value="Peor Ajuste">Peor Ajuste</option>
      </select>
    </label>
    <label>Planificación de procesos
      <select id="memoria-planificacion">
        <option value="FCFS" selected>FCFS</option>
        <option value="SJF">SJF</option>
        <option value="SRTF">SRTF</option>
        <option value="Prioridad">Prioridad</option>
      </select>
    </label>
  </div>

  <div class="controles-memoria">
    <button id="memoria-play" class="boton boton-primario" type="button">Reproducir</button>
    <button id="memoria-paso" class="boton" type="button">Paso a paso</button>
    <button id="memoria-reset" class="boton" type="button">Reiniciar</button>
    <div class="rango">
      <span class="tiempo-actual" id="memoria-tiempo">t = 0</span>
      <input id="memoria-slider" type="range" min="0" max="0" value="0">
    </div>
  </div>

  <div class="mapa-memoria" id="memoria-mapa"></div>

  <div class="leyenda-memoria">
    <span><i style="background:#55607a"></i>Sistema Operativo</span>
    <span><i style="background:#3ddc97"></i>Proceso activo</span>
    <span><i class="muestra-libre"></i>Hueco libre</span>
    <span><i class="muestra-frag-externa"></i>Fragmentación externa (2+ huecos)</span>
    <span><i style="background:#8a5a2b"></i>Fragmentación interna</span>
  </div>

  <div class="indicadores-memoria" id="memoria-indicadores"></div>
  <div class="barra-porcentajes" id="memoria-barra"></div>
  <div class="aviso-memoria" id="memoria-aviso" style="display:none"></div>

  <p class="rotulo">Fragmentación externa por instante</p>
  <p class="nota-config">
    En particiones dinámicas, la fragmentación externa es el espacio libre
    total que queda repartido cuando existen 2 o más huecos.
  </p>
  <div class="tabla-memoria-wrap" id="memoria-historial"></div>

  <p class="rotulo">Carga de procesos</p>
  <div class="tabla-memoria-wrap" id="memoria-carga"></div>

  <p class="rotulo">Métricas por proceso</p>
  <div class="tabla-memoria-wrap" id="memoria-procesos"></div>

  <p class="rotulo">Resumen de la simulación</p>
  <ul class="resumen-memoria" id="memoria-resumen"></ul>
</section>
"""


def datos_memoria(
    escenarios: Sequence[SimuladorMemoria],
    configuracion: dict | None = None,
    procesos: Sequence[Proceso] | None = None,
) -> dict:
    """Empaqueta la configuración y la carga que el JavaScript necesita."""
    configuracion = configuracion or CONFIGURACION_MEMORIA

    if procesos is None:
        procesos = escenarios[0].procesos if escenarios else []

    ids = sorted({p.id for p in procesos}, key=clave_de_orden)
    colores = {id_proceso: color_de_proceso(i) for i, id_proceso in enumerate(ids)}

    return {
        "config": configuracion,
        "colores": colores,
        "procesos": [
            {
                "id": p.id,
                "t_llegada": p.t_llegada,
                "duracion": p.duracion,
                "tamano": p.tamano,
                "prioridad": p.prioridad,
            }
            for p in procesos
        ],
    }
