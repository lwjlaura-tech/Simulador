"""Segmentos (particiones y huecos) que componen el mapa de memoria."""

from __future__ import annotations

from dataclasses import dataclass

TIPO_SO = "so"
TIPO_PROCESO = "proceso"
TIPO_LIBRE = "libre"


@dataclass
class SegmentoMemoria:
    """Una franja contigua de memoria: del sistema, de un proceso o libre."""

    base: int
    tamano: int
    tipo: str
    id_proceso: str | None = None
    tamano_proceso: int = 0

    @property
    def fin(self) -> int:
        return self.base + self.tamano

    @property
    def fragmentacion_interna(self) -> int:
        """Espacio desperdiciado dentro de una partición fija ocupada."""
        if self.tipo == TIPO_PROCESO:
            return max(self.tamano - self.tamano_proceso, 0)
        return 0

    def a_diccionario(self) -> dict:
        return {
            "base": self.base,
            "tamano": self.tamano,
            "tipo": self.tipo,
            "id": self.id_proceso,
            "tamano_proceso": self.tamano_proceso,
            "frag_interna": self.fragmentacion_interna,
        }
