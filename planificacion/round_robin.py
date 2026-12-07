"""Política Round Robin (quantum configurable)."""

from __future__ import annotations

from typing import List, Sequence

from procesos import BloqueGantt, Proceso, clave_de_orden
from tema import ACENTOS_POLITICA

from .base import PlanificadorBase


class PlanificadorRoundRobin(PlanificadorBase):
    """Turnos circulares de q unidades; al agotar el quantum vuelve al final de la cola."""

    descripcion = (
        "Cada proceso recibe la CPU durante q unidades y después pasa al final de la cola."
    )
    acento = ACENTOS_POLITICA["Round Robin"]

    def __init__(self, procesos: Sequence[Proceso], quantum: int = 2):
        if int(quantum) <= 0:
            raise ValueError("El quantum debe ser un entero mayor que 0.")
        super().__init__(procesos, f"Round Robin (q={int(quantum)})")
        self.quantum = int(quantum)

    def _simular(self) -> None:
        tiempo_actual = 0
        completados = 0
        cola_listos: List[Proceso] = []
        sin_llegar = sorted(
            self.procesos, key=lambda p: (p.t_llegada, clave_de_orden(p.id))
        )

        while completados < self.cantidad:
            # Los recién llegados entran al final de la cola
            while sin_llegar and sin_llegar[0].t_llegada <= tiempo_actual:
                cola_listos.append(sin_llegar.pop(0))

            # Cola vacía: la CPU espera hasta la próxima llegada
            if not cola_listos:
                if not sin_llegar:
                    break
                tiempo_actual = sin_llegar[0].t_llegada
                continue

            proceso = cola_listos.pop(0)
            inicio = tiempo_actual
            ejecucion = min(self.quantum, proceso.restante)
            fin = inicio + ejecucion

            self.bloques.append(BloqueGantt(proceso.id, inicio, fin))
            proceso.restante -= ejecucion
            tiempo_actual = fin

            # Los que llegaron durante este turno también entran al final
            while sin_llegar and sin_llegar[0].t_llegada <= tiempo_actual:
                cola_listos.append(sin_llegar.pop(0))

            if proceso.restante > 0:
                cola_listos.append(proceso)   # se agotó el quantum, vuelve al final
            else:
                proceso.tf = tiempo_actual
                completados += 1
