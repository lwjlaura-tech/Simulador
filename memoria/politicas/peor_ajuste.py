"""Peor Ajuste (Worst Fit)."""

from __future__ import annotations

from typing import Sequence

from memoria.segmento import SegmentoMemoria

from .base import PoliticaMemoria


class PeorAjuste(PoliticaMemoria):
    """Selecciona el hueco libre más grande disponible."""

    nombre = "Peor Ajuste"
    descripcion = (
        "Elige el hueco libre más grande de toda la memoria. Deja remanentes "
        "grandes, pero fragmenta rápido los bloques grandes."
    )

    def elegir(
        self, libres: Sequence[SegmentoMemoria], tamano: int
    ) -> SegmentoMemoria | None:
        candidatos = [s for s in libres if s.tamano >= tamano]
        if not candidatos:
            return None
        return max(candidatos, key=lambda s: (s.tamano, -s.base))
