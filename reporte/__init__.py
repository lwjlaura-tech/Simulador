"""Paquete de generación de reportes HTML."""

from .html_cpu import generar_reporte_html
from .unificado import generar_reporte_unificado

__all__ = ["generar_reporte_html", "generar_reporte_unificado"]
