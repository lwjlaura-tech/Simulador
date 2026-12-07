# Simulador de Gestión de Memoria (Python + HTML/JS)

## Reglas de ahorro de tokens
- Zona congelada (NO leer, NO buscar, NO modificar): `planificacion/`, `reporte/*_cpu.py`, `reporte.html`, `procesos.txt`, `proceso*.txt`, `gestion de memoria.md`.
- Abre únicamente los archivos pasados con `@` en el prompt. Si necesitas otro archivo, pregúntalo antes de leerlo.
- Responde directo y conciso; edita solo los bloques necesarios.

## Mapa de zona activa
- Raíz: `main.py` (CLI y flujo), `tema.py` (colores/CSS), `_verificar.py` (tests: `python _verificar.py`), `memoria.txt` (carga default).
- `memoria/`: `segmento.py` (franjas y frag. interna), `mapa.py` (fijo/dinámico, coalescencia, métricas), `planificacion.py` (admisión FCFS/SJF/SRTF/Prioridad), `simulador.py` (paso a paso), `carga.py` (lector/generador), `fabrica.py` (24 escenarios).
- `memoria/politicas/`: `base.py`, `primer_ajuste.py`, `mejor_ajuste.py`, `peor_ajuste.py`.
- `reporte/`: `estilos_memoria.py` (CSS), `motor_memoria.py` (espejo JS sin DOM), `script_memoria.py` (DOM y controles), `html_memoria.py` (HTML + JSON), `unificado.py` (integra CPU + Memoria).

## Paridad obligatoria
La lógica de `memoria/` está replicada en `reporte/motor_memoria.py`. Todo cambio de reglas de simulación debe aplicarse en ambos y validarse con `python _verificar.py`.