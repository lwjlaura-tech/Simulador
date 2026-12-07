"""Carga de procesos con tamaño (KB) para el simulador de memoria."""

from __future__ import annotations

import random
from pathlib import Path
from typing import List

from procesos import Proceso


def leer_procesos_memoria(ruta_archivo: str | Path) -> List[Proceso]:
    """
    Lee procesos con el formato:  ID  T_LLEGADA  DURACIÓN  TAMAÑO  [PRIORIDAD]
    Se aceptan espacios, tabuladores, comas o punto y coma como separadores.
    """
    ruta = Path(ruta_archivo)
    if not ruta.exists():
        raise FileNotFoundError(f"No se encontró el archivo de memoria: {ruta}")

    procesos: List[Proceso] = []
    with ruta.open("r", encoding="utf-8") as archivo:
        for numero_linea, linea in enumerate(archivo, start=1):
            texto = linea.strip()
            if not texto or texto.startswith("#"):
                continue

            campos = texto.replace(",", " ").replace(";", " ").split()
            if len(campos) < 4:
                raise ValueError(
                    f"{ruta.name}, línea {numero_linea}: se esperaban al menos 4 campos "
                    f"(ID, T_LLEGADA, DURACIÓN, TAMAÑO) y se leyeron {campos}"
                )
            try:
                t_llegada = int(campos[1])
                duracion = int(campos[2])
                tamano = int(campos[3])
                prioridad = int(campos[4]) if len(campos) > 4 else 0
            except ValueError as error:
                raise ValueError(
                    f"{ruta.name}, línea {numero_linea}: hay valores que no son "
                    f"números enteros en {campos}"
                ) from error

            procesos.append(Proceso(campos[0], t_llegada, duracion, tamano, prioridad))

    if not procesos:
        raise ValueError(f"{ruta.name} no contiene ningún proceso válido.")
    return procesos


def generar_procesos_memoria(
    cantidad: int =8,
    llegada_maxima: int = 10,
    duracion_maxima: int = 6,
    tamano_minimo: int = 5,
    tamano_maximo: int = 60,
    semilla: int | None = None,
    ordenado: bool = True,
) -> List[Proceso]:
    """Genera procesos al azar con tamaño y prioridad."""
    if cantidad <= 0:
        raise ValueError("La cantidad de procesos debe ser mayor que 0.")

    azar = random.Random(semilla)
    parejas = [
        (
            azar.randint(0, llegada_maxima),
            azar.randint(1, duracion_maxima),
            azar.randint(tamano_minimo, tamano_maximo),
            azar.randint(1, 4),
        )
        for _ in range(cantidad)
    ]
    if ordenado:
        parejas.sort(key=lambda par: par[0])

    return [
        Proceso(f"P{i}", llegada, duracion, tamano, prioridad)
        for i, (llegada, duracion, tamano, prioridad) in enumerate(parejas)
    ]
