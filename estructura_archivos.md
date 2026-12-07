# Estructura de archivos del proyecto

Descripción breve de la función de cada archivo en el repositorio (sin código).

## Archivos en la raíz

* **`main.py`**: Punto de entrada del programa. Lee los argumentos de la línea de comandos (archivo de CPU, archivo de memoria, carga aleatoria, semilla, orden, `--quantum` y `--sin-abrir`), ejecuta las simulaciones, genera el reporte HTML unificado y lo abre en el navegador.
* **`procesos.py`**: Define el modelo de proceso (PCB) y las franjas de ejecución para el Gantt, además del gestor que lee archivos de texto o genera cargas aleatorias para CPU.
* **`tema.py`**: Centraliza la paleta de colores, el tema oscuro visual, el tiempo de cambio de contexto y la conversión del tema a variables CSS.
* **`_verificar.py`**: Script de pruebas automáticas que valida las invariantes de planificación de CPU, las invariantes del mapa de memoria y la estructura del HTML generado.
* **`procesos.txt`**: Archivo de entrada por defecto con la lista de procesos para la planificación de CPU (8 procesos). El formato es `ID  Llegada  Duración  [Tamaño(KB)]  [Prioridad]`; la cuarta columna alimenta la columna «Tamaño» de la tabla de carga.
* **`proceso20.txt`, `proceso40.txt`, `proceso60.txt`, `proceso100.txt`, `proceso150.txt`, `proceso200.txt`**: Cargas de prueba con distintas cantidades de procesos (20 a 200) para probar el simulador de CPU.
* **`memoria.txt`**: Archivo de entrada por defecto con los procesos para el simulador de memoria (incluye llegada, duración, tamaño en KB y prioridad).
* **`reporte.html`**: Archivo HTML generado por el simulador que reúne de forma interactiva la pestaña de Planificación de CPU y la de Gestión de Memoria.
* **`gestion de memoria.md`**: Documento de referencia con la teoría de clase, el enunciado oficial de la tarea de gestión de memoria y la definición de fragmentación interna/externa que aplica el simulador.
* **`resumen actual.md`**: Resumen del estado actual del proyecto: alcance, arquitectura modular, funcionalidades de CPU y memoria, y validaciones.
* **`estructura_archivos.md`**: Este documento; describe la función de cada archivo y carpeta del repositorio.

## Carpeta `planificacion/` (Planificación de CPU)

* **`planificacion/__init__.py`**: Expone las clases y funciones principales del paquete de planificación.
* **`planificacion/base.py`**: Clase base abstracta común a todas las políticas de CPU; gestiona la ejecución, las métricas por proceso y el resumen estadístico.
* **`planificacion/fcfs.py`**: Implementación de la política FCFS (*First-Come, First-Served*).
* **`planificacion/sjf.py`**: Implementación de la política SJF (*Shortest Job First*, no expulsiva).
* **`planificacion/srtf.py`**: Implementación de la política SRTF (*Shortest Remaining Time First*, expulsiva).
* **`planificacion/round_robin.py`**: Implementación de la política Round Robin con quantum configurable.
* **`planificacion/fabrica.py`**: Construye la lista de las cuatro políticas y las ejecuta en bloque.
* **`planificacion/vistas.py`**: Calcula las variantes con y sin cambio de contexto a partir de los resultados simulados.

## Carpeta `memoria/` (Gestión de memoria)

* **`memoria/__init__.py`**: Expone las clases, constantes y utilidades del paquete de memoria.
* **`memoria/segmento.py`**: Representa cada franja contigua de memoria (Sistema Operativo, proceso o hueco libre) y calcula su fragmentación interna.
* **`memoria/mapa.py`**: Administra el mapa de memoria en modo fijo o dinámico, realiza asignaciones, liberaciones, fusión de huecos adyacentes (coalescencia) y cálculo de indicadores cuantitativos y porcentuales.
* **`memoria/planificacion.py`**: Define las políticas de planificación que ordenan qué procesos en espera intentan entrar primero a memoria (FCFS, SJF, SRTF y Prioridad).
* **`memoria/simulador.py`**: Motor de simulación de memoria paso a paso; registra las instantáneas en cada instante de tiempo y las métricas finales de cada proceso.
* **`memoria/carga.py`**: Lee archivos de procesos con tamaño y prioridad o genera cargas aleatorias para memoria.
* **`memoria/fabrica.py`**: Define la configuración base de memoria (`memoria_total`, `tamano_so`, `tamanos_fijos`) y construye los 24 escenarios (modos × políticas de ajuste × políticas de planificación).

### Subcarpeta `memoria/politicas/` (Algoritmos de ajuste)

* **`memoria/politicas/__init__.py`**: Expone las políticas de ajuste y la función que las instancia.
* **`memoria/politicas/base.py`**: Clase base abstracta para las políticas de asignación de memoria.
* **`memoria/politicas/primer_ajuste.py`**: Política de Primer Ajuste (*First Fit*).
* **`memoria/politicas/mejor_ajuste.py`**: Política de Mejor Ajuste (*Best Fit*).
* **`memoria/politicas/peor_ajuste.py`**: Política de Peor Ajuste (*Worst Fit*).

## Carpeta `reporte/` (Generación de la interfaz HTML/CSS/JS)

* **`reporte/__init__.py`**: Expone las funciones para generar tanto el reporte de CPU como el reporte unificado.
* **`reporte/estilos_cpu.py`**: Hojas de estilo CSS para la vista de planificación de CPU.
* **`reporte/motor_cpu.py`**: Motor de Round Robin en JavaScript puro (sin DOM) que permite recalcular el Gantt, las métricas y la comparativa al cambiar el quantum desde el propio reporte.
* **`reporte/script_cpu.py`**: Código JavaScript que dibuja y anima el diagrama de Gantt, las colas (CPU, Listos, Terminados), el cambio de contexto y el control de quantum de Round Robin.
* **`reporte/html_cpu.py`**: Construye las tablas, secciones, datos JSON y el HTML completo de la parte de CPU; la carga de trabajo muestra id, llegada, duración y tamaño (sin prioridad).
* **`reporte/estilos_memoria.py`**: Hojas de estilo CSS para la vista de gestión de memoria (panel de configuración, mapa, tarjetas de indicadores y controles).
* **`reporte/motor_memoria.py`**: Motor de simulación de memoria en JavaScript puro (sin DOM): particiones fijas y dinámicas, coalescencia, Primer/Mejor/Peor Ajuste, planificación de admisión, instantáneas por instante e indicadores de fragmentación.
* **`reporte/script_memoria.py`**: Código JavaScript que lee la configuración visual de la memoria, redibuja el mapa por instante, actualiza indicadores, historial de fragmentación externa, tablas y reproducción paso a paso.
* **`reporte/html_memoria.py`**: Construye la estructura HTML de la pestaña de memoria (panel de configuración, mapa, tablas) y empaqueta la carga y la configuración que consume el motor JavaScript.
* **`reporte/unificado.py`**: Combina ambas vistas (Planificación de CPU y Gestión de Memoria) en un único archivo `reporte.html` con navegación por pestañas.
