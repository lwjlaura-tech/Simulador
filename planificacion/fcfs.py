"""Política FCFS (First-Come, First-Served)."""

from __future__ import annotations

from typing import Sequence

from procesos import BloqueGantt, Proceso, clave_de_orden
from tema import ACENTOS_POLITICA

from .base import PlanificadorBase


class PlanificadorFCFS(PlanificadorBase):
    """El proceso que llega primero entra primero."""

    descripcion = "El proceso que llega primero entra primero."
    acento = ACENTOS_POLITICA["FCFS"]

    def __init__(self, procesos: Sequence[Proceso]):
        super().__init__(procesos, "FCFS")

    def _simular(self) -> None:
        pendientes = sorted(
            self.procesos, key=lambda p: (p.t_llegada, clave_de_orden(p.id))
        )
        tiempo_actual = 0

        for proceso in pendientes:
            # La CPU queda ociosa hasta que llegue el proceso
            if tiempo_actual < proceso.t_llegada:
                tiempo_actual = proceso.t_llegada

            inicio = tiempo_actual
            fin = inicio + proceso.duracion
            self.bloques.append(BloqueGantt(proceso.id, inicio, fin))
            proceso.restante = 0
            proceso.tf = fin
            tiempo_actual = fin
