"""Plantilla común a todas las políticas de planificación de CPU."""

from __future__ import annotations

import copy
from abc import ABC, abstractmethod
from typing import List, Sequence

from procesos import BloqueGantt, Proceso, clave_de_orden
from tema import TEMA


class PlanificadorBase(ABC):
    """Plantilla común a todos los algoritmos de planificación."""

    descripcion = ""
    acento = TEMA["acento"]
    expulsivo = False

    def __init__(self, procesos: Sequence[Proceso], nombre: str):
        # Copia profunda: cada política trabaja sobre su propia copia y la
        # carga original queda intacta para las demás.
        self.procesos: List[Proceso] = copy.deepcopy(list(procesos))
        self.nombre = nombre
        self.bloques: List[BloqueGantt] = []

    # -- Kernel de la simulación ------------------------------------------
    def ejecutar(self) -> None:
        """
        Corre la simulación completa. Se puede llamar varias veces seguidas:
        cada vez parte de cero, así que no duplica los bloques del Gantt.
        """
        self.bloques.clear()
        for proceso in self.procesos:
            proceso.reiniciar()
        self._simular()
        self.calcular_metricas()

    @abstractmethod
    def _simular(self) -> None:
        """
        Lo que cada política hace de su propia cuenta: llenar self.bloques con
        la cronología de ejecución y fijar el TF de cada proceso.
        """
        raise NotImplementedError

    # -- Métricas -----------------------------------------------------------
    def calcular_metricas(self) -> None:
        for proceso in self.procesos:
            proceso.calcular_metricas()

    @property
    def cantidad(self) -> int:
        return len(self.procesos)

    @property
    def tiempo_total(self) -> int:
        """Instante en que termina el último proceso, es decir, el final del Gantt."""
        return max(bloque.fin for bloque in self.bloques) if self.bloques else 0

    @property
    def ids_en_orden(self) -> List[str]:
        """Identificadores ordenados: así se decide el color de cada proceso."""
        return sorted((p.id for p in self.procesos), key=clave_de_orden)

    @property
    def procesos_ordenados(self) -> List[Proceso]:
        """Los mismos procesos pero ordenados por identificador, para las tablas."""
        return sorted(self.procesos, key=lambda p: clave_de_orden(p.id))

    @property
    def resumen(self) -> dict:
        """Promedios y máximos del sistema, listos para mostrar."""
        if not self.cantidad:
            return {"tf_prom": 0.0, "tr_prom": 0.0, "te_prom": 0.0,
                    "tf_max": 0, "te_max": 0, "rafaga_total": 0.0, "cantidad": 0}
        return {
            "cantidad": self.cantidad,
            "rafaga_total": sum(p.duracion for p in self.procesos) / self.cantidad,
            "tf_prom": sum(p.tf for p in self.procesos) / self.cantidad,
            "tr_prom": sum(p.tr for p in self.procesos) / self.cantidad,
            "te_prom": sum(p.te for p in self.procesos) / self.cantidad,
            "tf_max": max(p.tf for p in self.procesos),
            "te_max": max(p.te for p in self.procesos),
        }
