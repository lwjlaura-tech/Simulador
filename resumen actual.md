# Resumen Actual del Proyecto

Estado actual del simulador de Sistemas Operativos tras la reorganización modular, la eliminación del módulo de concurrencia y la implementación completa de la gestión de memoria.

## 1. Alcance actual

El proyecto se centra exclusivamente en dos simuladores integrados en un único reporte web interactivo (`reporte.html`) sin dependencias externas (solo biblioteca estándar de Python + HTML/CSS/JS autónomo):

1. **Planificación de CPU**
2. **Gestión de Espacio de Memoria**

*(El módulo anterior de concurrencia fue retirado por completo).*

## 2. Arquitectura modular

El código está dividido por responsabilidades y escrito con nombres en español:

* **`procesos.py` y `tema.py`**: Núcleo compartido (PCB `Proceso`, `BloqueGantt`, carga de archivos y tema visual).
* **`planificacion/`**: Políticas de CPU separadas en archivos individuales (`FCFS`, `SJF`, `SRTF`, `Round Robin`), fábrica de ejecución y cálculo de cambio de contexto.
* **`memoria/`**: Simulador completo de espacio libre con particionamiento fijo y dinámico, políticas de ajuste (`Primer Ajuste`, `Mejor Ajuste`, `Peor Ajuste`), políticas de planificación para el orden de admisión y motor de instantáneas por instante de tiempo.
* **`reporte/`**: Generadores separados de estilos, scripts y HTML para CPU, para Memoria y para el reporte unificado con pestañas.
* **`main.py`**: Orquestador por línea de comandos.

## 3. Funcionalidades implementadas

### A. Planificación de CPU
* Políticas **FCFS**, **SJF**, **SRTF** (expulsivo) y **Round Robin** (quantum configurable).
* Carga desde archivos `.txt` (`procesos.txt` por defecto) o generación aleatoria con semilla y orden opcional.
* Variantes **sin cambio de contexto** y **con cambio de contexto** (`0.25` unidades).
* **Quantum de Round Robin modificable desde el reporte**: al cambiarlo, el motor JavaScript recalcula en vivo su Gantt, su tabla de métricas y la comparativa final.
* La tabla de carga de trabajo muestra solo **id, tiempo de llegada, duración y tamaño**; la prioridad no aparece (solo la usa la política de Prioridad en memoria).
* Diagrama de Gantt interactivo y animado en SVG, colas en tiempo real (**CPU**, **Listos**, **Terminados**), tablas de métricas (`TF`, `TR`, `TE`) y tabla comparativa final.

### B. Gestión de Memoria
* **Panel visual de configuración** para definir, sin tocar código: **memoria total**, **memoria ocupada por el S.O.**, **cantidad de particiones fijas** y **tamaño de cada partición**. El panel valida que el S.O. sea menor que la memoria total y que las particiones quepan en el espacio restante.
* **Particiones fijas** con cálculo de **fragmentación interna**; **particiones dinámicas** con asignación exacta y **coalescencia** de huecos contiguos al liberar procesos.
* **Políticas de ajuste**: Primer Ajuste (*First Fit*), Mejor Ajuste (*Best Fit*) y Peor Ajuste (*Worst Fit*).
* **Políticas de planificación asociadas**: FCFS, SJF, SRTF y Prioridad para decidir el orden de entrada a memoria de los procesos en espera.
* El motor JavaScript recalcula la simulación cuando cambia el modo, la política de ajuste, la de planificación o la configuración visual. Los **24 escenarios** (2 modos × 3 ajustes × 4 planificaciones) siguen existiendo en el motor Python para la CLI y `_verificar.py`.
* **Fragmentación externa** (según el enunciado): en particiones dinámicas, es el **espacio libre total repartido cuando existen 2 o más huecos**; con 0 o 1 hueco vale `0`. Se muestra en el mapa, en las tarjetas de indicadores y en una **tabla de historial por cada instante `t`** (junto con ocupado, libre, huecos y fragmentación interna).
* **Visualización e indicadores por instante `t`**:
  * Mapa gráfico de memoria diferenciando S.O., procesos activos, huecos libres, fragmentación interna y externa.
  * Indicadores cuantitativos (`KB`) y porcentuales (`%`) de: **Espacio ocupado real**, **Espacio libre total**, **Fragmentación interna**, **Fragmentación externa**, además de conteos de procesos en memoria, esperando y terminados.
  * Controles de reproducción (`Reproducir`, `Paso a paso`, `Reiniciar`, barra deslizante por instante `t`), tablas de carga y métricas por proceso y resumen final.

## 4. Cómo ejecutar

* **Ejecución estándar** (usa `procesos.txt` y `memoria.txt` y abre el navegador):
  * `py main.py`
* **Abrir directamente en la pestaña de memoria**:
  * `py main.py --simulador memoria`
* **Generar sin abrir el navegador**:
  * `py main.py --sin-abrir`
* **Ejecutar con carga aleatoria y quantum personalizado**:
  * `py main.py --aleatorio 12 --semilla 3 --quantum 4`

## 5. Estado de verificación

* **`py _verificar.py`**: Superado con **0 fallos**.
  * Valida **11 escenarios × 4 políticas × 4 quantums** en CPU (299 procesos).
  * Valida los **24 escenarios** de memoria (alineación de segmentos, coalescencia en modo dinámico, consistencia de porcentajes, fragmentación interna y métricas).
  * Valida que el HTML unificado no tenga marcadores sin reemplazar y contenga los JSON de ambos simuladores.
* **Validación de JavaScript**: Todos los bloques `<script>` generados en `reporte.html` pasan la comprobación de sintaxis con `node --check`.
