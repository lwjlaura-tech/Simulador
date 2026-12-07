"""Primer Ajuste (First Fit)."""

from __future__ import annotations

from typing import Sequence

from memoria.segmento import SegmentoMemoria

from .base import PoliticaMemoria


class PrimerAjuste(PoliticaMemoria):
    """Selecciona el primer hueco libre que tenga tamaño suficiente."""

    nombre = "Primer Ajuste"
    descripcion = (
        "Elige el primer hueco libre con tamaño suficiente para el proceso. "
        "Es el más rápido, pero deja fragmentos pequeños al inicio de la memoria."
    )

    def elegir(
        self, libres: Sequence[SegmentoMemoria], tamano: int
    ) -> SegmentoMemoria | None:
        for segmento in libres:
            if segmento.tamano >= tamano:
                return segmento
        return None
