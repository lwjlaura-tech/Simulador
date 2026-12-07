"""Variantes con y sin cambio de contexto para las políticas de CPU.

El cambio de contexto se deriva del resultado ya simulado: cada vez que dos
franjas consecutivas pertenecen a procesos distintos hay una conmutación.
Se inserta una franja "CS" y se desplaza el resto del Gantt hacia la derecha,
con lo cual las métricas suben (Round Robin, que conmuta más, es la más
castigada). El orden de atención no cambia: solo se corre el tiempo.
"""

from __future__ import annotations

from typing import List, Sequence

from procesos import BloqueGantt
from tema import TIEMPO_CONTEXT_SWITCH

from .base import PlanificadorBase


def desplazar_bloques(
    bloques: Sequence[BloqueGantt], cs: int
) -> tuple[List[BloqueGantt], List[BloqueGantt]]:
    """Devuelve los bloques desplazados por el CS y las franjas de cambio de contexto."""
    if cs <= 0:
        return [BloqueGantt(b.id_proceso, b.inicio, b.fin) for b in bloques], []

    desplazamiento = 0
    salida: List[BloqueGantt] = []
    franjas_cs: List[BloqueGantt] = []
    anterior: str | None = None

    for bloque in bloques:
        if anterior is not None and bloque.id_proceso != anterior:
            inicio_cs = bloque.inicio + desplazamiento
            franjas_cs.append(BloqueGantt("CS", inicio_cs, inicio_cs + cs))
            desplazamiento += cs

        salida.append(
            BloqueGantt(
                bloque.id_proceso,
                bloque.inicio + desplazamiento,
                bloque.fin + desplazamiento,
            )
        )
        anterior = bloque.id_proceso

    return salida, franjas_cs


def construir_vista(planificador: PlanificadorBase, con_cs: bool) -> dict:
    """
    Construye la vista de una política para la variante pedida: bloques (ya
    desplazados si corresponde), franjas de CS, métricas por proceso y resumen.
    """
    cs = TIEMPO_CONTEXT_SWITCH if con_cs else 0
    bloques, franjas_cs = desplazar_bloques(planificador.bloques, cs)

    tf_por_id: dict[str, int] = {}
    for bloque in bloques:
        tf_por_id[bloque.id_proceso] = bloque.fin   # el último valor es el final real

    filas = []
    for proceso in planificador.procesos_ordenados:
        tf = tf_por_id[proceso.id]
        tr = tf - proceso.t_llegada
        te = tr - proceso.duracion
        filas.append({
            "id": proceso.id,
            "t_llegada": proceso.t_llegada,
            "duracion": proceso.duracion,
            "tf": tf,
            "tr": tr,
            "te": te,
        })

    cantidad = len(filas)
    resumen = {
        "cantidad": cantidad,
        "rafaga_total": sum(p.duracion for p in planificador.procesos) / cantidad,
        "tf_prom": sum(f["tf"] for f in filas) / cantidad,
        "tr_prom": sum(f["tr"] for f in filas) / cantidad,
        "te_prom": sum(f["te"] for f in filas) / cantidad,
        "tf_max": max(f["tf"] for f in filas),
        "te_max": max(f["te"] for f in filas),
    }

    return {
        "nombre": planificador.nombre,
        "descripcion": planificador.descripcion,
        "acento": planificador.acento,
        "expulsivo": planificador.expulsivo,
        "con_cs": con_cs,
        "ids": planificador.ids_en_orden,
        "bloques": bloques,
        "bloques_cs": franjas_cs,
        "tiempo_total": max((b.fin for b in bloques), default=0),
        "procesos": filas,
        "resumen": resumen,
    }


def construir_variantes(
    planificadores: Sequence[PlanificadorBase],
) -> tuple[list, list]:
    """Devuelve (vistas sin CS, vistas con CS) para cada política."""
    sin_cs = [construir_vista(p, False) for p in planificadores]
    con_cs = [construir_vista(p, True) for p in planificadores]
    return sin_cs, con_cs
