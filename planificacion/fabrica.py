"""Construcción y ejecución del conjunto de políticas de CPU."""

from __future__ import annotations

from typing import List, Sequence

from procesos import Proceso

from .base import PlanificadorBase
from .fcfs import PlanificadorFCFS
from .round_robin import PlanificadorRoundRobin
from .sjf import PlanificadorSJF
from .srtf import PlanificadorSRTF


def construir_politicas(
    procesos: Sequence[Proceso], quantum: int = 2
) -> List[PlanificadorBase]:
    return [
        PlanificadorFCFS(procesos),
        PlanificadorSJF(procesos),
        PlanificadorSRTF(procesos),
        PlanificadorRoundRobin(procesos, quantum=quantum),
    ]


def ejecutar_todas(
    planificadores: Sequence[PlanificadorBase],
) -> List[PlanificadorBase]:
    """Corre cada política y devuelve la misma lista, ya simulada."""
    for planificador in planificadores:
        planificador.ejecutar()
    return list(planificadores)
