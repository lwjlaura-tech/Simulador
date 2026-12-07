"""Motor de simulación de gestión de memoria combinado con planificación."""

from __future__ import annotations

import copy
from dataclasses import dataclass, field
from typing import List, Sequence

from procesos import Proceso, clave_de_orden

from .mapa import MODO_DINAMICO, MODO_FIJO, MapaMemoria
from .planificacion import PoliticaPlanificacion
from .politicas.base import PoliticaMemoria


@dataclass
class RegistroEnMemoria:
    proceso: Proceso
    inicio: int
    fin: int
    base: int
    tamano_particion: int
    fragmentacion_interna: int


@dataclass
class InstantaneaMemoria:
    t: int
    segmentos: List[dict]
    indicadores: dict
    en_memoria: List[str]
    esperando: List[str]
    terminados: List[str]

    def a_diccionario(self) -> dict:
        return {
            "t": self.t,
            "segmentos": self.segmentos,
            "indicadores": self.indicadores,
            "en_memoria": self.en_memoria,
            "esperando": self.esperando,
            "terminados": self.terminados,
        }


class SimuladorMemoria:
    """Asigna y libera memoria instante a instante según las políticas elegidas."""

    LIMITE_TIEMPO = 100_000

    def __init__(
        self,
        procesos: Sequence[Proceso],
        memoria_total: int,
        tamano_so: int,
        modo: str,
        tamanos_fijos: Sequence[int],
        politica_memoria: PoliticaMemoria,
        politica_planificacion: PoliticaPlanificacion,
    ):
        self.procesos: List[Proceso] = [copy.deepcopy(p) for p in procesos]
        self.mapa = MapaMemoria(
            memoria_total=memoria_total,
            tamano_so=tamano_so,
            modo=modo,
            tamanos_fijos=tamanos_fijos,
        )
        self.modo = modo
        self.politica_memoria = politica_memoria
        self.politica_planificacion = politica_planificacion

        self.instantaneas: List[InstantaneaMemoria] = []
        self.en_memoria: List[RegistroEnMemoria] = []
        self.esperando: List[Proceso] = []
        self.terminados: List[str] = []
        self.metricas: dict[str, dict] = {}
        self._preparar_metricas()

    def _preparar_metricas(self) -> None:
        for proceso in self.procesos:
            self.metricas[proceso.id] = {
                "id": proceso.id,
                "tamano": proceso.tamano,
                "t_llegada": proceso.t_llegada,
                "duracion": proceso.duracion,
                "prioridad": proceso.prioridad,
                "t_inicio": None,
                "tf": None,
                "tr": None,
                "te": None,
                "base": None,
                "tamano_particion": None,
                "frag_interna": 0,
            }

    # -- Bucle principal ---------------------------------------------------
    def ejecutar(self) -> None:
        por_llegar = sorted(
            self.procesos, key=lambda p: (p.t_llegada, clave_de_orden(p.id))
        )
        tiempo = 0

        while True:
            self._liberar_terminados(tiempo)
            self._recibir_llegadas(por_llegar, tiempo)
            self._admitir_en_memoria(tiempo)

            self.instantaneas.append(self._crear_instantanea(tiempo))

            if not self.en_memoria and not self.esperando and not por_llegar:
                break

            siguiente = self._siguiente_evento(por_llegar, tiempo)
            if siguiente is None:
                # Interbloqueo: hay procesos esperando que nunca cabrán.
                break
            tiempo = siguiente

            if tiempo > self.LIMITE_TIEMPO:
                break

        self._expandir_instantaneas()

    def _expandir_instantaneas(self) -> None:
        """
        Completa la línea de tiempo para que exista una instantánea por cada
        instante entero t, repitiendo el estado entre dos eventos.
        """
        if not self.instantaneas:
            return
        ultimo = self.instantaneas[-1].t
        if ultimo > 600:
            # Para simulaciones muy largas se conserva solo la vista por eventos.
            return

        expandidas: List[InstantaneaMemoria] = []
        for indice, instante in enumerate(self.instantaneas):
            expandidas.append(instante)
            if indice + 1 >= len(self.instantaneas):
                continue
            siguiente = self.instantaneas[indice + 1]
            for t in range(instante.t + 1, siguiente.t):
                expandidas.append(
                    InstantaneaMemoria(
                        t=t,
                        segmentos=copy.deepcopy(instante.segmentos),
                        indicadores=dict(instante.indicadores),
                        en_memoria=list(instante.en_memoria),
                        esperando=list(instante.esperando),
                        terminados=list(instante.terminados),
                    )
                )
        self.instantaneas = expandidas

    def _liberar_terminados(self, tiempo: int) -> None:
        for registro in list(self.en_memoria):
            if registro.fin != tiempo:
                continue
            self.mapa.liberar(registro.proceso.id)
            self.en_memoria.remove(registro)
            self.terminados.append(registro.proceso.id)

            metrica = self.metricas[registro.proceso.id]
            metrica["tf"] = tiempo
            metrica["tr"] = tiempo - registro.proceso.t_llegada
            metrica["te"] = metrica["tr"] - registro.proceso.duracion

    def _recibir_llegadas(self, por_llegar: List[Proceso], tiempo: int) -> None:
        while por_llegar and por_llegar[0].t_llegada <= tiempo:
            self.esperando.append(por_llegar.pop(0))

    def _admitir_en_memoria(self, tiempo: int) -> None:
        orden = self.politica_planificacion.ordenar(list(self.esperando), tiempo)
        for proceso in orden:
            if proceso not in self.esperando:
                continue

            asignacion = self.mapa.asignar(proceso, self.politica_memoria)
            if asignacion is None:
                continue

            registro = RegistroEnMemoria(
                proceso=proceso,
                inicio=tiempo,
                fin=tiempo + proceso.duracion,
                base=asignacion["base"],
                tamano_particion=asignacion["tamano_particion"],
                fragmentacion_interna=asignacion["fragmentacion_interna"],
            )
            self.en_memoria.append(registro)
            self.esperando.remove(proceso)

            metrica = self.metricas[proceso.id]
            metrica["t_inicio"] = tiempo
            metrica["base"] = asignacion["base"]
            metrica["tamano_particion"] = asignacion["tamano_particion"]
            metrica["frag_interna"] = asignacion["fragmentacion_interna"]

    def _siguiente_evento(
        self, por_llegar: Sequence[Proceso], tiempo: int
    ) -> int | None:
        proximos: List[int] = []
        if por_llegar:
            proximos.append(por_llegar[0].t_llegada)
        if self.en_memoria:
            proximos.append(min(registro.fin for registro in self.en_memoria))
        if not proximos:
            return None
        siguiente = min(proximos)
        return siguiente if siguiente > tiempo else tiempo + 1

    def _crear_instantanea(self, tiempo: int) -> InstantaneaMemoria:
        indicadores = self.mapa.calcular_indicadores(
            [p.tamano for p in self.esperando]
        )
        indicadores["en_memoria"] = len(self.en_memoria)
        indicadores["esperando"] = len(self.esperando)
        indicadores["terminados"] = len(self.terminados)

        return InstantaneaMemoria(
            t=tiempo,
            segmentos=self.mapa.instantanea(),
            indicadores=indicadores,
            en_memoria=[r.proceso.id for r in self.en_memoria],
            esperando=[p.id for p in self.esperando],
            terminados=list(self.terminados),
        )

    # -- Resumen -----------------------------------------------------------
    def resumen(self) -> dict:
        completados = [m for m in self.metricas.values() if m["tf"] is not None]
        cantidad = len(self.procesos)
        atendidos = len(completados)

        def promedio(clave: str) -> float:
            return (
                round(sum(m[clave] for m in completados) / atendidos, 2)
                if atendidos else 0.0
            )

        indicadores_finales = self.mapa.calcular_indicadores()
        return {
            "cantidad": cantidad,
            "completados": atendidos,
            "no_atendidos": cantidad - atendidos,
            "tr_prom": promedio("tr"),
            "te_prom": promedio("te"),
            "tf_prom": promedio("tf"),
            "frag_interna_final": indicadores_finales["frag_interna"],
            "frag_externa_final": indicadores_finales["frag_externa"],
            "modo": self.modo,
            "politica_memoria": self.politica_memoria.nombre,
            "politica_planificacion": self.politica_planificacion.nombre,
        }

    def a_diccionario(self) -> dict:
        return {
            "modo": self.modo,
            "politica_memoria": self.politica_memoria.nombre,
            "politica_planificacion": self.politica_planificacion.nombre,
            "instantaneas": [i.a_diccionario() for i in self.instantaneas],
            "procesos": list(self.metricas.values()),
            "resumen": self.resumen(),
        }
