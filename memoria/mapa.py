"""Mapa de memoria: particiones fijas o dinámicas, asignación y liberación."""

from __future__ import annotations

from typing import List, Sequence

from .politicas.base import PoliticaMemoria
from .segmento import (
    TIPO_LIBRE,
    TIPO_PROCESO,
    TIPO_SO,
    SegmentoMemoria,
)

MODO_FIJO = "fijo"
MODO_DINAMICO = "dinamico"


def porcentaje(parte: float, total: float) -> float:
    return round((parte / total) * 100, 2) if total else 0.0


class MapaMemoria:
    """
    Representa la memoria como una lista ordenada de segmentos contiguos.

    - En modo fijo cada partición conserva su tamaño y el proceso ocupa la
      partición completa (aparece la fragmentación interna).
    - En modo dinámico el proceso ocupa exactamente lo que pide y, al liberar,
      los huecos contiguos se fusionan (coalescencia).
    """

    def __init__(
        self,
        memoria_total: int,
        tamano_so: int = 0,
        modo: str = MODO_DINAMICO,
        tamanos_fijos: Sequence[int] | None = None,
    ):
        if int(memoria_total) <= 0:
            raise ValueError("La memoria total debe ser mayor que 0.")
        if int(tamano_so) < 0:
            raise ValueError("El tamaño del S.O. no puede ser negativo.")
        if int(tamano_so) >= int(memoria_total):
            raise ValueError("El S.O. debe ocupar menos que la memoria total.")

        self.memoria_total = int(memoria_total)
        self.tamano_so = int(tamano_so)
        self.modo = modo
        self.tamanos_fijos = [int(t) for t in (tamanos_fijos or [])]
        self.segmentos: List[SegmentoMemoria] = []
        self._construir()

    # -- Construcción inicial ---------------------------------------------
    def _construir(self) -> None:
        base = 0
        if self.tamano_so > 0:
            self.segmentos.append(SegmentoMemoria(0, self.tamano_so, TIPO_SO))
            base = self.tamano_so

        if self.modo == MODO_FIJO:
            for tamano in self.tamanos_fijos:
                if tamano <= 0:
                    raise ValueError("Cada partición fija debe ser mayor que 0.")
                if base + tamano > self.memoria_total:
                    raise ValueError(
                        "La suma del S.O. y las particiones fijas supera la memoria total."
                    )
                self.segmentos.append(SegmentoMemoria(base, tamano, TIPO_LIBRE))
                base += tamano
            # Si sobra memoria, queda como un hueco libre adicional.
            if base < self.memoria_total:
                self.segmentos.append(
                    SegmentoMemoria(base, self.memoria_total - base, TIPO_LIBRE)
                )
        else:
            self.segmentos.append(
                SegmentoMemoria(base, self.memoria_total - base, TIPO_LIBRE)
            )

    # -- Consultas ---------------------------------------------------------
    @property
    def espacio_disponible(self) -> int:
        return self.memoria_total - self.tamano_so

    def libres(self) -> List[SegmentoMemoria]:
        return [s for s in self.segmentos if s.tipo == TIPO_LIBRE]

    # -- Asignación --------------------------------------------------------
    def asignar(self, proceso, politica: PoliticaMemoria) -> dict | None:
        """
        Intenta ubicar el proceso con la política dada.
        Devuelve la información de la asignación o None si no cabe.
        """
        if proceso.tamano <= 0:
            raise ValueError(
                f"El proceso {proceso.id} necesita un tamaño mayor que 0 para entrar a memoria."
            )

        libres = self.libres()
        elegido = politica.elegir(libres, proceso.tamano)
        if elegido is None:
            return None

        if self.modo == MODO_FIJO:
            elegido.tipo = TIPO_PROCESO
            elegido.id_proceso = proceso.id
            elegido.tamano_proceso = proceso.tamano
            return {
                "base": elegido.base,
                "tamano_particion": elegido.tamano,
                "tamano_proceso": proceso.tamano,
                "fragmentacion_interna": elegido.fragmentacion_interna,
            }

        # Modo dinámico: se recorta el hueco al tamaño exacto del proceso.
        indice = self.segmentos.index(elegido)
        base, tamano = elegido.base, elegido.tamano
        if tamano == proceso.tamano:
            elegido.tipo = TIPO_PROCESO
            elegido.id_proceso = proceso.id
            elegido.tamano_proceso = proceso.tamano
        else:
            ocupado = SegmentoMemoria(
                base, proceso.tamano, TIPO_PROCESO, proceso.id, proceso.tamano
            )
            libre = SegmentoMemoria(
                base + proceso.tamano, tamano - proceso.tamano, TIPO_LIBRE
            )
            self.segmentos[indice:indice + 1] = [ocupado, libre]

        return {
            "base": base,
            "tamano_particion": proceso.tamano,
            "tamano_proceso": proceso.tamano,
            "fragmentacion_interna": 0,
        }

    # -- Liberación --------------------------------------------------------
    def liberar(self, id_proceso: str) -> bool:
        for segmento in self.segmentos:
            if segmento.tipo == TIPO_PROCESO and segmento.id_proceso == id_proceso:
                segmento.tipo = TIPO_LIBRE
                segmento.id_proceso = None
                segmento.tamano_proceso = 0
                if self.modo == MODO_DINAMICO:
                    self.fusionar()
                return True
        return False

    def fusionar(self) -> None:
        """Une huecos libres adyacentes (coalescencia) en particiones dinámicas."""
        fusionados: List[SegmentoMemoria] = []
        for segmento in self.segmentos:
            if (
                fusionados
                and fusionados[-1].tipo == TIPO_LIBRE
                and segmento.tipo == TIPO_LIBRE
            ):
                fusionados[-1].tamano += segmento.tamano
            else:
                fusionados.append(segmento)
        self.segmentos = fusionados

    # -- Instantáneas e indicadores ---------------------------------------
    def instantanea(self) -> List[dict]:
        return [segmento.a_diccionario() for segmento in self.segmentos]

    def calcular_indicadores(self, tamanos_esperando: Sequence[int] = ()) -> dict:
        ocupado_real = self.tamano_so + sum(
            s.tamano_proceso for s in self.segmentos if s.tipo == TIPO_PROCESO
        )
        libre_total = self.memoria_total - ocupado_real
        frag_interna = sum(
            s.fragmentacion_interna for s in self.segmentos if s.tipo == TIPO_PROCESO
        )

        libres = self.libres()
        total_huecos = sum(s.tamano for s in libres)
        hueco_maximo = max((s.tamano for s in libres), default=0)

        # Fragmentación externa: si hay 2 o más huecos libres en particiones
        # dinámicas, se considera externa toda la memoria libre repartida.
        frag_externa = 0
        if self.modo == MODO_DINAMICO and len(libres) >= 2:
            frag_externa = total_huecos

        return {
            "memoria_total": self.memoria_total,
            "tamano_so": self.tamano_so,
            "ocupado_real": ocupado_real,
            "ocupado_pct": porcentaje(ocupado_real, self.memoria_total),
            "libre_total": libre_total,
            "libre_pct": porcentaje(libre_total, self.memoria_total),
            "frag_interna": frag_interna,
            "frag_interna_pct": porcentaje(frag_interna, self.memoria_total),
            "frag_externa": frag_externa,
            "frag_externa_pct": porcentaje(frag_externa, self.memoria_total),
            "huecos": len(libres),
            "hueco_maximo": hueco_maximo,
        }
