"""Política SJF (Shortest Job First, no expulsiva)."""

from __future__ import annotations

from typing import List, Sequence

from procesos import BloqueGantt, Proceso, clave_de_orden
from tema import ACENTOS_POLITICA

from .base import PlanificadorBase


class PlanificadorSJF(PlanificadorBase):
    """Entre los procesos que ya han llegado elige el de menor ráfaga."""

    descripcion = (
        "Entre los procesos que ya han llegado elige el de menor ráfaga y lo ejecuta."
    )
    acento = ACENTOS_POLITICA["SJF"]

    def __init__(self, procesos: Sequence[Proceso]):
        super().__init__(procesos, "SJF")

    def _simular(self) -> None:
        tiempo_actual = 0
        completados = 0
        pendientes: List[Proceso] = list(self.procesos)

        while completados < self.cantidad:
            listos = [p for p in pendientes if p.t_llegada <= tiempo_actual]

            if not listos:
                # Nadie esperando: se salta el tiempo hasta la próxima llegada
                tiempo_actual = min(p.t_llegada for p in pendientes)
                continue

            # Menor ráfaga; si empatan, el que llegó antes
            elegido = min(
                listos, key=lambda p: (p.duracion, p.t_llegada, clave_de_orden(p.id))
            )

            inicio = tiempo_actual
            fin = inicio + elegido.duracion
            self.bloques.append(BloqueGantt(elegido.id, inicio, fin))
            elegido.restante = 0
            elegido.tf = fin
            tiempo_actual = fin

            pendientes.remove(elegido)
            completados += 1
