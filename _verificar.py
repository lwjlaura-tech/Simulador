"""
Verificación del simulador de CPU y del simulador de memoria.

Comprueba las invariantes de la planificación, las del mapa de memoria y que el
reporte HTML unificado quede bien formado.

    py _verificar.py

Este archivo es opcional: no es parte de la entrega, se puede borrar.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

from memoria import (
    CONFIGURACION_MEMORIA,
    construir_escenarios,
    leer_procesos_memoria,
)
from memoria.mapa import MODO_DINAMICO
from planificacion import (
    PlanificadorFCFS,
    PlanificadorRoundRobin,
    construir_politicas,
    construir_variantes,
    ejecutar_todas,
)
from procesos import GestorProcesos, Proceso
from reporte.html_cpu import datos_graficos, generar_reporte_html
from tema import TIEMPO_CONTEXT_SWITCH

fallos: list[str] = []


def comprobar(condicion: bool, mensaje: str) -> None:
    if not condicion:
        fallos.append(mensaje)


# ==========================================================================
#  Invariantes de la planificación de CPU
# ==========================================================================

def validar_planificacion(planificador, etiqueta: str) -> None:
    comprobar(all(p.tf is not None for p in planificador.procesos),
              f"{etiqueta}: hay procesos sin tiempo de finalización")

    anterior = 0
    for bloque in planificador.bloques:
        comprobar(bloque.inicio >= anterior,
                  f"{etiqueta}: hueco o solape en t={bloque.inicio} (anterior={anterior})")
        comprobar(bloque.fin > bloque.inicio,
                  f"{etiqueta}: bloque de duración 0 en t={bloque.inicio}")
        anterior = bloque.fin

    trabajo = sum(b.duracion for b in planificador.bloques)
    esperado = sum(p.duracion for p in planificador.procesos)
    comprobar(trabajo == esperado,
              f"{etiqueta}: trabajo de CPU {trabajo} distinto de la suma de ráfagas {esperado}")

    for proceso in planificador.procesos:
        comprobar(proceso.tr == proceso.tf - proceso.t_llegada,
                  f"{etiqueta}/{proceso.id}: TR mal calculado")
        comprobar(proceso.te == proceso.tr - proceso.duracion,
                  f"{etiqueta}/{proceso.id}: TE mal calculado")
        comprobar(proceso.te >= 0,
                  f"{etiqueta}/{proceso.id}: tiempo de espera negativo ({proceso.te})")
        ejecutado = sum(b.duracion for b in planificador.bloques
                        if b.id_proceso == proceso.id)
        comprobar(ejecutado == proceso.duracion,
                  f"{etiqueta}/{proceso.id}: ejecutó {ejecutado} de {proceso.duracion} unidades")


def validar_cambio_contexto(planificador, etiqueta: str) -> None:
    vista_sin, vista_con = construir_variantes([planificador])
    v0, v1 = vista_sin[0], vista_con[0]

    anterior = None
    cambios = 0
    for bloque in v0["bloques"]:
        if anterior is not None and bloque.id_proceso != anterior:
            cambios += 1
        anterior = bloque.id_proceso

    comprobar(len(v1["bloques_cs"]) == cambios,
              f"{etiqueta}: hay {len(v1['bloques_cs'])} franjas CS y {cambios} cambios")
    comprobar(all(b.duracion == TIEMPO_CONTEXT_SWITCH for b in v1["bloques_cs"]),
              f"{etiqueta}: alguna franja CS no mide {TIEMPO_CONTEXT_SWITCH}")
    comprobar(v1["tiempo_total"] == v0["tiempo_total"] + cambios * TIEMPO_CONTEXT_SWITCH,
              f"{etiqueta}: el makespan con CS no es el de sin CS más los cambios")


escenarios_cpu = [
    ("procesos.txt", GestorProcesos.leer_desde_txt("procesos.txt")),
    ("un solo proceso", [Proceso("P0", 5, 1)]),
    ("todos en t=0", [Proceso(f"P{i}", 0, i % 5 + 1) for i in range(6)]),
    ("llegadas separadas", [Proceso("P0", 0, 5), Proceso("P1", 20, 2), Proceso("P2", 40, 3)]),
    ("ráfaga mínima", [Proceso("P0", 0, 1), Proceso("P1", 0, 1)]),
    ("sin nombres numéricos", [Proceso("uno", 0, 3), Proceso("dos", 1, 4),
                               Proceso("tres", 2, 2)]),
    ("ids con varios dígitos", [Proceso(f"P{i}", i, i + 1) for i in range(12)]),
]
for cantidad in (4, 10, 50, 200):
    escenarios_cpu.append((f"aleatorio N={cantidad}",
                           GestorProcesos.generar_aleatorios(cantidad, semilla=7)))

for etiqueta, procesos in escenarios_cpu:
    for quantum in (1, 2, 4, 100):
        for planificador in construir_politicas(procesos, quantum=quantum):
            planificador.ejecutar()
            validar_planificacion(planificador, f"{etiqueta} q={quantum}")
            validar_cambio_contexto(planificador, f"{etiqueta} q={quantum}")

# Comportamiento propio de cada política
procesos_cpu = GestorProcesos.leer_desde_txt("procesos.txt")

fcfs = PlanificadorFCFS(procesos_cpu)
fcfs.ejecutar()
comprobar([b.id_proceso for b in fcfs.bloques] == [p.id for p in procesos_cpu],
          "FCFS no respeta el orden de llegada")

for quantum in (1, 2, 4):
    rr = PlanificadorRoundRobin(procesos_cpu, quantum=quantum)
    rr.ejecutar()
    comprobar(all(b.duracion <= quantum for b in rr.bloques),
              f"RR con q={quantum}: hay bloques más largos que el quantum")

comprobar(all(p.restante == p.duracion and p.tf is None for p in procesos_cpu),
          "Las políticas mutaron la carga de trabajo original")

# ==========================================================================
#  Invariantes de la gestión de memoria
# ==========================================================================

procesos_memoria = leer_procesos_memoria("memoria.txt")
escenarios_memoria = construir_escenarios(procesos_memoria, CONFIGURACION_MEMORIA)
total_memoria = CONFIGURACION_MEMORIA["memoria_total"]

comprobar(len(escenarios_memoria) == 2 * 3 * 4,
          f"Se esperaban 24 escenarios de memoria y hay {len(escenarios_memoria)}")

for escenario in escenarios_memoria:
    etiqueta = (f"{escenario.modo}/{escenario.politica_memoria.nombre}/"
                f"{escenario.politica_planificacion.nombre}")

    comprobar(bool(escenario.instantaneas), f"{etiqueta}: no generó instantáneas")

    for instante in escenario.instantaneas:
        base = 0
        for segmento in instante.segmentos:
            comprobar(segmento["base"] == base,
                      f"{etiqueta}/t={instante.t}: segmento desalineado "
                      f"(base={segmento['base']}, esperado={base})")
            comprobar(segmento["tamano"] > 0,
                      f"{etiqueta}/t={instante.t}: segmento de tamaño 0")
            base += segmento["tamano"]
        comprobar(base == total_memoria,
                  f"{etiqueta}/t={instante.t}: los segmentos suman {base} y no {total_memoria}")

        if escenario.modo == MODO_DINAMICO:
            tipos = [s["tipo"] for s in instante.segmentos]
            comprobar(
                not any(tipos[i] == "libre" and tipos[i + 1] == "libre"
                        for i in range(len(tipos) - 1)),
                f"{etiqueta}/t={instante.t}: hay dos huecos libres adyacentes sin fusionar",
            )

        for segmento in instante.segmentos:
            if segmento["tipo"] == "proceso":
                comprobar(
                    segmento["frag_interna"] == segmento["tamano"] - segmento["tamano_proceso"],
                    f"{etiqueta}/t={instante.t}/{segmento['id']}: frag. interna mal calculada",
                )

        ind = instante.indicadores
        comprobar(ind["ocupado_real"] + ind["libre_total"] == total_memoria,
                  f"{etiqueta}/t={instante.t}: ocupado + libre no suma la memoria total")
        comprobar(abs(ind["ocupado_pct"] + ind["libre_pct"] - 100) < 0.02,
                  f"{etiqueta}/t={instante.t}: los porcentajes no suman 100")

    for metrica in escenario.metricas.values():
        if metrica["tf"] is not None:
            comprobar(metrica["tr"] == metrica["tf"] - metrica["t_llegada"],
                      f"{etiqueta}/{metrica['id']}: TR mal calculado")
            comprobar(metrica["te"] == metrica["tr"] - metrica["duracion"],
                      f"{etiqueta}/{metrica['id']}: TE mal calculado")
            comprobar(metrica["te"] >= 0,
                      f"{etiqueta}/{metrica['id']}: tiempo de espera negativo")
            comprobar(metrica["tf"] - metrica["t_inicio"] == metrica["duracion"],
                      f"{etiqueta}/{metrica['id']}: no permaneció en memoria su duración")

# ==========================================================================
#  El reporte HTML unificado
# ==========================================================================

ruta = generar_reporte_html(procesos_cpu, construir_politicas(procesos_cpu, quantum=2),
                            origen="procesos.txt", quantum=2)
html = ruta.read_text(encoding="utf-8")

comprobar(not re.search(r"__[A-Z_]+__", html),
          f"El HTML tiene marcadores sin reemplazar: {re.findall(r'__[A-Z_]+__', html)}")
for etiqueta_obligatoria in ("<!DOCTYPE html>", "<svg", "Carga de trabajo", "Comparativa",
                             "Round Robin", "PROMEDIO", 'class="barra"', ".globo",
                             'id="vista-sin-cs"', 'id="vista-con-cs"',
                             'id="boton-cs"', 'id="boton-play"', 'id="boton-reset"',
                             'id="velocidad"', 'id="quantum"', "Quantum RR",
                             'data-cola="cpu"',
                             'data-cola="listos"', 'data-cola="terminados"',
                             'class="cursor"', 'class="barra-cs"', "barra-cs",
                             "Tamaño (KB)"):
    comprobar(etiqueta_obligatoria in html,
              f"El HTML no contiene {etiqueta_obligatoria!r}")

coincidencia = re.search(r"const DATOS = (\{.*?\});\n", html, re.DOTALL)
comprobar(coincidencia is not None, "No se encontró el bloque de datos JSON de CPU en el HTML")
if coincidencia:
    datos = json.loads(coincidencia.group(1))
    for clave in ("sin_cs", "con_cs"):
        comprobar(clave in datos, f"Falta la variante {clave!r} en los datos de CPU")
        comprobar(len(datos[clave]["graficos"]) == 4,
                  f"La variante {clave} lleva {len(datos[clave]['graficos'])} gráficos")

# El reporte unificado con memoria
from reporte.unificado import generar_reporte_unificado

ruta_unificada = generar_reporte_unificado(
    procesos_cpu,
    construir_politicas(procesos_cpu, quantum=2),
    escenarios_memoria,
    CONFIGURACION_MEMORIA,
    "reporte_prueba.html",
    procesos_memoria=procesos_memoria,
    quantum=2,
)
html_unificado = ruta_unificada.read_text(encoding="utf-8")
comprobar(not re.search(r"__[A-Z_]+__", html_unificado),
          "El HTML unificado tiene marcadores sin reemplazar")
for etiqueta_memoria in ('id="memoria-mapa"', 'id="memoria-indicadores"',
                         'id="memoria-slider"', 'id="memoria-modo"',
                         'id="memoria-ajuste"', 'id="memoria-planificacion"',
                         'id="memoria-total"', 'id="memoria-so"',
                         'id="memoria-cantidad"', 'id="memoria-particiones"',
                         'id="memoria-aplicar"', 'id="memoria-config-resumen"',
                         'id="memoria-historial"', 'id="memoria-carga"',
                         'id="memoria-procesos"', "Fragmentación externa",
                         "Gestión de espacio de memoria"):
    comprobar(etiqueta_memoria in html_unificado,
              f"El HTML unificado no contiene {etiqueta_memoria!r}")

coincidencia_mem = re.search(r"const DATOS_MEMORIA = (\{.*?\});\n", html_unificado, re.DOTALL)
comprobar(coincidencia_mem is not None, "No se encontró el JSON de memoria en el HTML")
if coincidencia_mem:
    datos_mem = json.loads(coincidencia_mem.group(1))
    comprobar("colores" in datos_mem and "config" in datos_mem,
              "El JSON de memoria no incluye colores o configuración")
    comprobar("procesos" in datos_mem and len(datos_mem["procesos"]) == len(procesos_memoria),
              "El JSON de memoria no incluye la carga de procesos")
    if "config" in datos_mem:
        cfg = datos_mem["config"]
        comprobar({"memoria_total", "tamano_so", "tamanos_fijos"} <= set(cfg),
                  "La configuración de memoria no trae memoria total, S.O. ni particiones")
        comprobar(0 <= cfg["tamano_so"] < cfg["memoria_total"],
                  "La configuración de memoria tiene un S.O. inválido")
        comprobar(cfg["tamano_so"] + sum(cfg["tamanos_fijos"]) <= cfg["memoria_total"],
                  "La configuración de memoria no deja espacio para las particiones")
    if "procesos" in datos_mem:
        for proceso in datos_mem["procesos"]:
            comprobar({"id", "t_llegada", "duracion", "tamano", "prioridad"} <= set(proceso),
                      "Un proceso de memoria no trae id, llegada, duración, tamaño o prioridad")

ruta_unificada.unlink(missing_ok=True)

# ==========================================================================
#  Regresiones: lo que se decidió quitar
# ==========================================================================

comprobar(not Path("simulador_concurrencia.py").exists(),
          "Todavía existe simulador_concurrencia.py")
comprobar(not list(Path(".").glob("reporte_concurrencia_*.html")),
          "Todavía existen reportes de concurrencia")
comprobar(not Path("resultados.txt").exists(), "Todavía existe resultados.txt")

# ==========================================================================

if fallos:
    print(f"FALLOS: {len(fallos)}")
    for fallo in fallos[:30]:
        print("  -", fallo)
else:
    total_cpu = sum(len(c[1]) for c in escenarios_cpu)
    total_mem = len(escenarios_memoria)
    print(f"OK - CPU: {len(escenarios_cpu)} escenarios x 4 políticas x 4 quantum "
          f"({total_cpu} procesos)")
    print(f"     Memoria: {total_mem} escenarios, mapa e indicadores consistentes")
    print("     HTML de CPU y HTML unificado correctos, 0 fallos")
