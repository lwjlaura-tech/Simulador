"""Construcción de los escenarios de memoria (modo × ajuste × planificación)."""

from __future__ import annotations

from typing import List, Sequence

from procesos import Proceso

from .mapa import MODO_DINAMICO, MODO_FIJO
from .planificacion import construir_planificaciones
from .politicas import construir_politicas_memoria
from .simulador import SimuladorMemoria

CONFIGURACION_MEMORIA = {
    "memoria_total": 150,
    "tamano_so": 90,
    "tamanos_fijos": [20, 30,10]
}


def construir_escenarios(
    procesos: Sequence[Proceso],
    configuracion: dict | None = None,
) -> List[SimuladorMemoria]:
    """Genera y ejecuta todas las combinaciones de políticas y modos."""
    configuracion = configuracion or CONFIGURACION_MEMORIA
    escenarios: List[SimuladorMemoria] = []

    for modo in (MODO_FIJO, MODO_DINAMICO):
        for politica_memoria in construir_politicas_memoria():
            for politica_planificacion in construir_planificaciones():
                simulador = SimuladorMemoria(
                    procesos=procesos,
                    memoria_total=configuracion["memoria_total"],
                    tamano_so=configuracion["tamano_so"],
                    modo=modo,
                    tamanos_fijos=configuracion["tamanos_fijos"],
                    politica_memoria=politica_memoria,
                    politica_planificacion=politica_planificacion,
                )
                simulador.ejecutar()
                escenarios.append(simulador)

    return escenarios
