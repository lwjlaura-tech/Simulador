"""
Punto de entrada del simulador de Sistemas Operativos.

Genera un único reporte HTML (reporte.html) con DOS pestañas:

    1. Planificación de CPU (FCFS, SJF, SRTF y Round Robin)
    2. Gestión de memoria (Primer/Mejor/Peor Ajuste, particiones fijas y
       dinámicas, fragmentación e indicadores por instante)

Uso por defecto (no pide ningún dato):

    py main.py

Opciones, todas facultativas:

    py main.py --archivo otro.txt          carga otra lista de procesos de CPU
    py main.py --archivo-memoria otro.txt  carga otra lista de procesos de memoria
    py main.py --aleatorio 50              genera 50 procesos al azar
    py main.py --semilla 7                 semilla para repetir la misma carga
    py main.py --ordenado                  carga aleatoria en orden de llegada
    py main.py --quantum 4                 quantum del Round Robin
    py main.py --simulador memoria         abre el reporte en la pestaña de memoria
    py main.py --sin-abrir                 genera el reporte sin abrir el navegador
"""

from __future__ import annotations

import argparse
import webbrowser
from pathlib import Path

from memoria import (
    CONFIGURACION_MEMORIA,
    construir_escenarios,
    generar_procesos_memoria,
    leer_procesos_memoria,
)
from planificacion import construir_politicas
from procesos import GestorProcesos
from reporte.unificado import generar_reporte_unificado

ARCHIVO_CPU_POR_DEFECTO = "procesos.txt"
ARCHIVO_MEMORIA_POR_DEFECTO = "memoria.txt"
QUANTUM_POR_DEFECTO = 2
REPORTE_POR_DEFECTO = "reporte.html"


def obtener_argumentos() -> argparse.Namespace:
    """Lee los argumentos de la línea de comandos, todos con valor por defecto."""
    analizador = argparse.ArgumentParser(
        description="Simulador de planificación de CPU y de gestión de memoria.",
    )
    analizador.add_argument("--archivo", "-a", default=ARCHIVO_CPU_POR_DEFECTO,
                            help=f"archivo de procesos de CPU (por defecto: {ARCHIVO_CPU_POR_DEFECTO})")
    analizador.add_argument("--archivo-memoria", "-am", default=ARCHIVO_MEMORIA_POR_DEFECTO,
                            help=f"archivo de procesos de memoria (por defecto: {ARCHIVO_MEMORIA_POR_DEFECTO})")
    analizador.add_argument("--aleatorio", "-n", type=int, default=0, metavar="N",
                            help="genera N procesos al azar en vez de leer los archivos")
    analizador.add_argument("--semilla", type=int, default=None,
                            help="semilla, para que la carga aleatoria sea siempre la misma")
    analizador.add_argument("--ordenado", action="store_true",
                            help="genera la carga aleatoria en orden de llegada (IDs correlativos)")
    analizador.add_argument("--quantum", "-q", type=int, default=QUANTUM_POR_DEFECTO,
                            help=f"quantum del Round Robin (por defecto: {QUANTUM_POR_DEFECTO})")
    analizador.add_argument("--simulador", "-m", choices=["planificacion", "memoria"],
                            default="planificacion",
                            help="pestaña que se abre por defecto (por defecto: planificacion)")
    analizador.add_argument("--salida", "-s", default=REPORTE_POR_DEFECTO,
                            help=f"nombre del reporte (por defecto: {REPORTE_POR_DEFECTO})")
    analizador.add_argument("--sin-abrir", action="store_true",
                            help="no abre el navegador al terminar")
    return analizador.parse_args()


def cargar_procesos_cpu(opciones: argparse.Namespace) -> tuple[list, str]:
    """Devuelve la lista de procesos de CPU y una descripción de su origen."""
    if opciones.aleatorio > 0:
        procesos = GestorProcesos.generar_aleatorios(
            opciones.aleatorio, semilla=opciones.semilla, ordenado=opciones.ordenado
        )
        return procesos, f"{opciones.aleatorio} procesos generados al azar"

    ruta = Path(opciones.archivo)
    if not ruta.exists():
        print(f"[aviso] No existe '{ruta}', se generan 10 procesos al azar.")
        return GestorProcesos.generar_aleatorios(10), "10 procesos generados al azar"

    return GestorProcesos.leer_desde_txt(ruta), f"archivo {ruta.name}"


def cargar_procesos_memoria(opciones: argparse.Namespace) -> tuple[list, str]:
    """Devuelve la lista de procesos con tamaño para el simulador de memoria."""
    if opciones.aleatorio > 0:
        procesos = generar_procesos_memoria(
            opciones.aleatorio,
            semilla=opciones.semilla,
            ordenado=opciones.ordenado,
        )
        return procesos, f"{opciones.aleatorio} procesos generados al azar"

    ruta = Path(opciones.archivo_memoria)
    if not ruta.exists():
        print(f"[aviso] No existe '{ruta}', se generan 8 procesos al azar.")
        return generar_procesos_memoria(8), "8 procesos generados al azar"

    return leer_procesos_memoria(ruta), f"archivo {ruta.name}"


def main() -> None:
    opciones = obtener_argumentos()

    procesos_cpu, origen_cpu = cargar_procesos_cpu(opciones)
    procesos_memoria, origen_memoria = cargar_procesos_memoria(opciones)

    planificadores = construir_politicas(procesos_cpu, quantum=opciones.quantum)
    escenarios_memoria = construir_escenarios(procesos_memoria, CONFIGURACION_MEMORIA)

    carpeta = Path(__file__).parent
    ruta_reporte = generar_reporte_unificado(
        procesos_cpu,
        planificadores,
        escenarios_memoria,
        CONFIGURACION_MEMORIA,
        carpeta / opciones.salida,
        tab_inicial=opciones.simulador,
        procesos_memoria=procesos_memoria,
        quantum=opciones.quantum,
    )

    print(f"CPU   : {origen_cpu}  ({len(procesos_cpu)} procesos)")
    print(f"Memoria: {origen_memoria}  ({len(procesos_memoria)} procesos)")
    print(f"Quantum: {opciones.quantum}")
    print(f"Escenarios de memoria: {len(escenarios_memoria)}")
    print(f"Reporte: {ruta_reporte.name}")

    if not opciones.sin_abrir:
        webbrowser.open(ruta_reporte.resolve().as_uri())


if __name__ == "__main__":
    main()
