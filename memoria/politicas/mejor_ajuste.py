"""Mejor Ajuste (Best Fit)."""

from __future__ import annotations

from typing import Sequence

from memoria.segmento import SegmentoMemoria

from .base import PoliticaMemoria


class MejorAjuste(PoliticaMemoria):
    """Selecciona el hueco libre más pequeño que todavía aloje al proceso."""

    nombre = "Mejor Ajuste"
    descripcion = (
        "Recorre toda la lista y elige el hueco cuyo tamaño se acerca más al "
        "solicitado. Deja poco desperdicio, pero produce huecos residuales mínimos."
    )

    def elegir(
        self, libres: Sequence[SegmentoMemoria], tamano: int
    ) -> SegmentoMemoria | None:
        candidatos = [s for s in libres if s.tamano >= tamano]
        if not candidatos:
            return None
        return min(candidatos, key=lambda s: (s.tamano, s.base))
