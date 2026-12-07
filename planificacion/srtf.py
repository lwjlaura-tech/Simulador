"""Política SRTF (Shortest Remaining Time First, expulsiva)."""

from __future__ import annotations

from typing import Sequence

from procesos import BloqueGantt, Proceso, clave_de_orden
from tema import ACENTOS_POLITICA

from .base import PlanificadorBase


class PlanificadorSRTF(PlanificadorBase):
    """Se parece a SJF pero de forma expulsiva."""

    descripcion = "Se parece a SJF pero de forma expulsiva."
    acento = ACENTOS_POLITICA["SRTF"]
    expulsivo = True

    def __init__(self, procesos: Sequence[Proceso]):
        super().__init__(procesos, "SRTF")

    def _simular(self) -> None:
        tiempo_actual = 0
        completados = 0
        proceso_en_cpu: Proceso | None = None
        inicio_bloque = 0

        def cerrar_bloque(hasta: int) -> None:
            """Cierra la franja abierta del proceso que venía en la CPU."""
            nonlocal proceso_en_cpu
            if proceso_en_cpu is not None and hasta > inicio_bloque:
                self.bloques.append(
                    BloqueGantt(proceso_en_cpu.id, inicio_bloque, hasta)
                )
            proceso_en_cpu = None

        while completados < self.cantidad:
            listos = [
                p for p in self.procesos
                if p.t_llegada <= tiempo_actual and p.restante > 0
            ]

            if not listos:
                # Cola vacía: cerrar la franja en curso y saltar a la próxima llegada
                cerrar_bloque(tiempo_actual)
                futuras = [p.t_llegada for p in self.procesos if p.restante > 0]
                if not futuras:
                    break
                tiempo_actual = min(futuras)
                continue

            # Menor tiempo restante; si empatan, el que llegó antes
            elegido = min(
                listos, key=lambda p: (p.restante, p.t_llegada, clave_de_orden(p.id))
            )

            # Conmutación: cerrar la franja anterior y abrir la del nuevo proceso
            if elegido.id != (proceso_en_cpu.id if proceso_en_cpu else None):
                cerrar_bloque(tiempo_actual)
                proceso_en_cpu = elegido
                inicio_bloque = tiempo_actual

            # Una unidad de tiempo de CPU
            elegido.restante -= 1
            tiempo_actual += 1

            if elegido.restante == 0:
                elegido.tf = tiempo_actual
                completados += 1
                cerrar_bloque(tiempo_actual)

        cerrar_bloque(tiempo_actual)
