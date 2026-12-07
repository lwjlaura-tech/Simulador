"""Colores, paletas y utilidades visuales compartidas por todo el simulador."""

from __future__ import annotations

TEMA = {
    "fondo": "#151a26",
    "fondo_alterno": "#1b2130",
    "carta": "#1e2534",
    "borde": "#2f3a4f",
    "texto": "#e6ebf5",
    "texto_suave": "#636160ff",
    "acento": "#5b9dff",
    "exito": "#ffffff",
    "destacado": "#ffb454",
}

PALETA_PROCESOS = [
    "#ffffff",
    "#3ddc97",
    "#ffb454",
    "#ff6b8b",
    "#b07cff",
    "#4dd0e1",
    "#f4a261",
    "#9ccc65",
    "#e06c9f",
    "#7f9cf5",
]

ACENTOS_POLITICA = {
    "FCFS": "#5b9dff",
    "SJF": "#3ddc97",
    "SRTF": "#ffb454",
    "Round Robin": "#ff6b8b",
}

TIEMPO_CONTEXT_SWITCH = 0.25

COLOR_SO = "#55607a"
COLOR_LIBRE = "#232b3a"
COLOR_FRAGMENTACION = "#8a5a2b"


def color_de_proceso(indice: int) -> str:
    """Devuelve el color del proceso número `indice`, reutilizando la paleta en ciclo."""
    return PALETA_PROCESOS[indice % len(PALETA_PROCESOS)]


def estilos_como_css() -> str:
    """Vuelca TEMA como variables CSS, para que la vista sea editable desde Python."""
    return "\n".join(
        f"    --{clave.replace('_', '-')}: {valor};" for clave, valor in TEMA.items()
    )
