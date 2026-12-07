"""Políticas de gestión de memoria (ajuste)."""

from .base import PoliticaMemoria
from .mejor_ajuste import MejorAjuste
from .peor_ajuste import PeorAjuste
from .primer_ajuste import PrimerAjuste


def construir_politicas_memoria():
    """Devuelve una instancia nueva de cada política de ajuste."""
    return [PrimerAjuste(), MejorAjuste(), PeorAjuste()]


__all__ = [
    "PoliticaMemoria",
    "PrimerAjuste",
    "MejorAjuste",
    "PeorAjuste",
    "construir_politicas_memoria",
]
