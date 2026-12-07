"""Modelo de procesos (PCB) y carga de la carga de trabajo."""

from __future__ import annotations

import random
import re
from dataclasses import dataclass
from pathlib import Path
from typing import List


@dataclass
class BloqueGantt:
    """Una franja de ejecución de un proceso dentro del diagrama de Gantt."""

    id_proceso: str
    inicio: int
    fin: int

    @property
    def duracion(self) -> int:
        return self.fin - self.inicio

    def __repr__(self) -> str:
        return f"BloqueGantt({self.id_proceso}, {self.inicio}→{self.fin})"


class Proceso:
    """PCB (Process Control Block) con lo mínimo para simular planificación y memoria."""

    def __init__(
        self,
        id_proceso: str,
        t_llegada: int,
        duracion: int,
        tamano: int = 0,
        prioridad: int = 0,
    ):
        if int(duracion) <= 0:
            raise ValueError(f"La duración de {id_proceso} debe ser mayor que 0.")
        if int(t_llegada) < 0:
            raise ValueError(f"El tiempo de llegada de {id_proceso} no puede ser negativo.")
        if int(tamano) < 0:
            raise ValueError(f"El tamaño de {id_proceso} no puede ser negativo.")

        self.id = str(id_proceso)
        self.t_llegada = int(t_llegada)
        self.duracion = int(duracion)
        self.restante = int(duracion)
        self.tamano = int(tamano)
        self.prioridad = int(prioridad)

        self.tf: int | None = None
        self.tr: int | None = None
        self.te: int | None = None

    def calcular_metricas(self) -> None:
        """Deriva el tiempo de retorno y el de espera a partir del tiempo de fin."""
        if self.tf is not None:
            self.tr = self.tf - self.t_llegada
            self.te = self.tr - self.duracion

    def reiniciar(self) -> None:
        """Devuelve el proceso a su estado inicial, con la ráfaga completa."""
        self.restante = self.duracion
        self.tf = self.tr = self.te = None

    def __repr__(self) -> str:
        return (
            f"Proceso({self.id}, llegada={self.t_llegada}, "
            f"duración={self.duracion}, tamaño={self.tamano})"
        )


def clave_de_orden(id_proceso: str) -> tuple:
    """Ordena P2 antes que P10, y deja los nombres sin números al final."""
    numeros = re.search(r"(\d+)\s*$", id_proceso)
    if numeros:
        return (0, int(numeros.group(1)), id_proceso)
    return (1, 0, id_proceso)


class GestorProcesos:
    """Carga las listas de procesos desde un archivo o las genera al azar."""

    @staticmethod
    def leer_desde_txt(ruta_archivo: str | Path) -> List[Proceso]:
        """
        Lee los procesos de un archivo de texto, en el orden que aparezca.
        Cada línea tiene el formato:  ID  T_LLEGADA  DURACIÓN  [TAMAÑO]  [PRIORIDAD]
        Se aceptan espacios, tabuladores o comas como separadores, y se ignoran
        las líneas vacías y las que empiezan con '#'.
        """
        ruta = Path(ruta_archivo)
        if not ruta.exists():
            raise FileNotFoundError(f"No se encontró el archivo de carga: {ruta}")

        procesos: List[Proceso] = []
        with ruta.open("r", encoding="utf-8") as archivo:
            for numero_linea, linea in enumerate(archivo, start=1):
                texto = linea.strip()
                if not texto or texto.startswith("#"):
                    continue

                campos = texto.replace(",", " ").replace(";", " ").split()
                if len(campos) < 3:
                    raise ValueError(
                        f"{ruta.name}, línea {numero_linea}: se esperaban al menos 3 campos "
                        f"(ID, T_LLEGADA, DURACIÓN) y se leyeron {campos}"
                    )
                try:
                    tiempo_llegada = int(campos[1])
                    duracion = int(campos[2])
                    tamano = int(campos[3]) if len(campos) > 3 else 0
                    prioridad = int(campos[4]) if len(campos) > 4 else 0
                except ValueError as error:
                    raise ValueError(
                        f"{ruta.name}, línea {numero_linea}: hay valores que no son "
                        f"números enteros en {campos}"
                    ) from error

                procesos.append(
                    Proceso(campos[0], tiempo_llegada, duracion, tamano, prioridad)
                )

        if not procesos:
            raise ValueError(f"{ruta.name} no contiene ningún proceso válido.")
        return procesos

    @staticmethod
    def generar_aleatorios(
        cantidad: int = 10,
        llegada_maxima: int = 15,
        duracion_maxima: int = 10,
        semilla: int | None = None,
        ordenado: bool = False,
    ) -> List[Proceso]:
        """
        Genera N procesos al azar.

        Con `ordenado=True` se devuelven en orden de llegada y con los identificadores
        correlativos (P0, P1, ...), igual que en `procesos.txt`. Con `ordenado=False`
        (por defecto) la lista sale barajada, como si el archivo viniera desordenado.
        """
        if cantidad <= 0:
            raise ValueError("La cantidad de procesos debe ser mayor que 0.")

        azar = random.Random(semilla)

        def tamano_de(indice: int) -> int:
            """Tamaño de memoria asociado al proceso, para la columna de la tabla."""
            return (indice % 6 + 1) * 10

        if ordenado:
            parejas = [
                (azar.randint(0, llegada_maxima), azar.randint(1, duracion_maxima))
                for _ in range(cantidad)
            ]
            parejas.sort(key=lambda par: par[0])
            return [
                Proceso(f"P{i}", llegada, duracion, tamano=tamano_de(i))
                for i, (llegada, duracion) in enumerate(parejas)
            ]

        procesos = [
            Proceso(
                f"P{i}",
                azar.randint(0, llegada_maxima),
                azar.randint(1, duracion_maxima),
                tamano=tamano_de(i),
            )
            for i in range(cantidad)
        ]
        azar.shuffle(procesos)
        return procesos
