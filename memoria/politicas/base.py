"""Plantilla común a las políticas de gestión de memoria."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Sequence

from memoria.segmento import SegmentoMemoria


class PoliticaMemoria(ABC):
    """Elige, entre los huecos/particiones libres, dónde ubicar un proceso."""

    nombre = ""
    descripcion = ""

    @abstractmethod
    def elegir(
        self, libres: Sequence[SegmentoMemoria], tamano: int
    ) -> SegmentoMemoria | None:
        """Devuelve el segmento libre elegido o None si el proceso no cabe."""
        raise NotImplementedError
