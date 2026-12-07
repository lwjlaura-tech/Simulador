"""Políticas de planificación que ordenan el ingreso de procesos a memoria."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import List, Sequence

from procesos import Proceso, clave_de_orden


class PoliticaPlanificacion(ABC):
    """Decide en qué orden los procesos en espera intentan entrar a memoria."""

    nombre = ""
    descripcion = ""

    @abstractmethod
    def ordenar(self, esperando: Sequence[Proceso], tiempo: int) -> List[Proceso]:
        raise NotImplementedError


class PlanificacionFCFS(PoliticaPlanificacion):
    nombre = "FCFS"
    descripcion = "Atiende primero al proceso que llegó antes."

    def ordenar(self, esperando: Sequence[Proceso], tiempo: int) -> List[Proceso]:
        return sorted(esperando, key=lambda p: (p.t_llegada, clave_de_orden(p.id)))


class PlanificacionSJF(PoliticaPlanificacion):
    nombre = "SJF"
    descripcion = "Atiende primero al proceso con menor tiempo de estancia."

    def ordenar(self, esperando: Sequence[Proceso], tiempo: int) -> List[Proceso]:
        return sorted(
            esperando, key=lambda p: (p.duracion, p.t_llegada, clave_de_orden(p.id))
        )


class PlanificacionSRTF(PoliticaPlanificacion):
    nombre = "SRTF"
    descripcion = "Atiende primero al proceso con menor tiempo restante."

    def ordenar(self, esperando: Sequence[Proceso], tiempo: int) -> List[Proceso]:
        return sorted(
            esperando, key=lambda p: (p.restante, p.t_llegada, clave_de_orden(p.id))
        )


class PlanificacionPrioridad(PoliticaPlanificacion):
    nombre = "Prioridad"
    descripcion = "Atiende primero al proceso con mayor prioridad (menor número)."

    def ordenar(self, esperando: Sequence[Proceso], tiempo: int) -> List[Proceso]:
        return sorted(
            esperando,
            key=lambda p: (p.prioridad, p.t_llegada, clave_de_orden(p.id)),
        )


def construir_planificaciones() -> List[PoliticaPlanificacion]:
    return [
        PlanificacionFCFS(),
        PlanificacionSJF(),
        PlanificacionSRTF(),
        PlanificacionPrioridad(),
    ]


__all__ = [
    "PoliticaPlanificacion",
    "PlanificacionFCFS",
    "PlanificacionSJF",
    "PlanificacionSRTF",
    "PlanificacionPrioridad",
    "construir_planificaciones",
]
