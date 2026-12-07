"""Paquete del simulador de gestión de memoria."""

from .carga import generar_procesos_memoria, leer_procesos_memoria
from .fabrica import CONFIGURACION_MEMORIA, construir_escenarios
from .mapa import MODO_DINAMICO, MODO_FIJO, MapaMemoria
from .planificacion import (
    PlanificacionFCFS,
    PlanificacionPrioridad,
    PlanificacionSJF,
    PlanificacionSRTF,
    PoliticaPlanificacion,
    construir_planificaciones,
)
from .politicas import (
    MejorAjuste,
    PeorAjuste,
    PoliticaMemoria,
    PrimerAjuste,
    construir_politicas_memoria,
)
from .segmento import (
    TIPO_LIBRE,
    TIPO_PROCESO,
    TIPO_SO,
    SegmentoMemoria,
)
from .simulador import InstantaneaMemoria, SimuladorMemoria

__all__ = [
    "MapaMemoria",
    "MODO_FIJO",
    "MODO_DINAMICO",
    "SegmentoMemoria",
    "TIPO_SO",
    "TIPO_PROCESO",
    "TIPO_LIBRE",
    "PoliticaMemoria",
    "PrimerAjuste",
    "MejorAjuste",
    "PeorAjuste",
    "construir_politicas_memoria",
    "PoliticaPlanificacion",
    "PlanificacionFCFS",
    "PlanificacionSJF",
    "PlanificacionSRTF",
    "PlanificacionPrioridad",
    "construir_planificaciones",
    "SimuladorMemoria",
    "InstantaneaMemoria",
    "construir_escenarios",
    "CONFIGURACION_MEMORIA",
    "leer_procesos_memoria",
    "generar_procesos_memoria",
]
