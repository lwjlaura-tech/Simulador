# SIS 215: Sistemas Operativos — Gestión de Memoria y Simulador

**Institución:** Universidad Nacional del Altiplano (FIMEES – Escuela Profesional de Ingeniería de Sistemas)

**Sesión N° 05:** Algoritmos de Gestión de Memoria

**Docente:** Ing. Donia Alizandra Ruelas Acero

**Fecha de entrega de la tarea:** 2 de diciembre del 2026, 09:00 AM

## Parte 1: Explicación del Contenido del PDF

El material de clase aborda cómo el Sistema Operativo (S.O.) administra la **gestión del espacio libre** en la memoria principal para asignar y liberar espacio a los procesos de manera eficiente.

### 1. Estructuras de Datos para la Gestión de Memoria

Para saber qué zonas de memoria están ocupadas y cuáles están disponibles, el S.O. requiere estructuras de datos específicas:

* **Tabla de descripción de particiones:** Registra qué proceso ocupa cada partición, su dirección de inicio (*base*), su tamaño o dirección final y su estado (*asignado* o *libre*).

* **Lista de huecos libres:** Permite llevar el control del espacio disponible. Puede implementarse principalmente mediante:

  * **Mapa de bits (*Bitmap*):** La memoria se divide en unidades de asignación y cada unidad se representa con un bit (`0` libre, `1` ocupado).

  * **Lista enlazada:** Cada nodo representa un segmento (hueco libre o proceso), indicando su dirección de inicio, longitud y un puntero al siguiente segmento.

### 2. Objetivo de los Algoritmos de Asignación

Cuando un proceso solicita memoria, el S.O. debe elegir el hueco adecuado buscando atender la **mayor cantidad de peticiones posibles en condiciones reales sin necesidad de recurrir a la compactación** (mover procesos en memoria para unir huecos dispersos, lo cual consume mucho tiempo de CPU).

### 3. Políticas de Gestión de Memoria (Algoritmos de Ajuste)

| Algoritmo | Funcionamiento | Ventajas | Desventajas | 
| ----- | ----- | ----- | ----- | 
| **Primer Ajuste (*First Fit*)** | Selecciona el **primer hueco libre** que tenga tamaño suficiente para alojar el proceso. | Es el más simple de implementar y el más rápido en ejecución. | Puede generar desperdicio de memoria (fragmentos pequeños al inicio de la memoria) si el bloque elegido es mayor al requerido. | 
| **Mejor Ajuste (*Best Fit*)** | Recorre **toda la lista** de huecos libres y elige aquel cuyo tamaño se acerque más al solicitado por el proceso. | Deja el menor desperdicio posible en el bloque asignado (ajuste más exacto). | Más lento porque exige revisar toda la lista; tiende a producir huecos residuales muy pequeños e inutilizables. | 
| **Peor Ajuste (*Worst Fit*)** | Selecciona el **hueco libre más grande** disponible en toda la memoria. | Los bloques remanentes suelen quedar lo suficientemente grandes como para alojar futuros procesos (balanceo). Si se usa un montículo (*heap*), puede ser muy rápido. | Fragmenta rápidamente los bloques grandes, dificultando la entrada posterior de procesos de gran tamaño. | 


## Parte 2: Actividad Central a Realizar

### Objetivo General

**Implementar un simulador interactivo de gestión de espacio libre en memoria** que permita configurar, ejecutar y visualizar gráficamente cómo se asigna y libera la memoria a lo largo del tiempo, integrando políticas de planificación de procesos, esquemas de particionamiento y métricas de fragmentación.

> **Modalidad de evaluación:** Presentación en sesión de clase para retroalimentación (Entrega: **2 de diciembre del 2026, 09:00 AM**).

### Desglose de Requisitos Obligatorios

#### 1. Políticas de Planificación de Procesos

El simulador debe controlar el orden en que los procesos ingresan a memoria y se ejecutan en el tiempo. Se recomienda implementar al menos:

* **FCFS (*First-Come, First-Served*):** Orden estricto de llegada (como en el Taller 2).

* **SJF (*Shortest Job First*):** Prioriza procesos con menor tiempo de ráfaga/estancia.

* **Prioridades** o **Round Robin (RR):** Para enriquecer la comparación en la sustentación.

Cada proceso debe tener como mínimo: `ID`, `Tamaño (KB)`, `Tiempo de llegada`, `Tiempo de estancia/ráfaga`, y opcionalmente `Prioridad`.

#### 2. Políticas de Gestión de Memoria

El usuario debe poder seleccionar dinámicamente entre:

* **Primer Ajuste (*First Fit*)**

* **Mejor Ajuste (*Best Fit*)**

* **Peor Ajuste (*Worst Fit*)**

#### 3. Esquemas de Particionamiento

El simulador debe soportar ambos modelos:

* **Particiones Fijas:** La memoria se divide inicialmente en bloques de tamaño predefinido (iguales o distintos, configurables por el usuario). Un proceso ocupa una partición completa si su tamaño es menor o igual al de la partición.

* **Particiones Dinámicas:** Las particiones se crean dinámicamente con el tamaño exacto que solicita cada proceso. Al finalizar un proceso, su espacio se libera y **debe fusionarse (coalescencia)** con huecos libres adyacentes para evitar fragmentación artificial.

#### 4. Visualización Gráfica e Indicadores en Cada Instante de Tiempo ($t$)

En cada paso de la simulación (reloj discreto $t = 0, 1, 2, \dots$ o por eventos), el simulador debe graficar el mapa de memoria (barra horizontal/vertical proporcional a los tamaños) diferenciando por colores:

* Espacio del Sistema Operativo (si aplica).

* Procesos activos (mostrando ID y tamaño).

* Fragmentación interna (en particiones fijas).

* Huecos libres / Fragmentación externa (en particiones dinámicas).

Además, debe mostrar los **indicadores cuantitativos (KB/MB) y porcentuales (%)** en cada instante $t$:

* **Espacio Ocupado Real:**

  $$
  \text{Ocupado}_{\text{real}} = \sum \text{Tamaño de procesos activos} \quad (+ \text{S.O. si se incluye})
  $$

  $$
  \%\text{Ocupado} = \left( \frac{\text{Ocupado}_{\text{real}}}{\text{Memoria Total}} \right) \times 100
  $$

* **Espacio Libre Total:**

  $$
  \text{Libre}_{\text{total}} = \text{Memoria Total} - \text{Ocupado}_{\text{real}}
  $$

  $$
  \%\text{Libre} = \left( \frac{\text{Libre}_{\text{total}}}{\text{Memoria Total}} \right) \times 100
  $$

* **Fragmentación Interna** (aplica en particiones fijas):

  $$
  \text{Frag}_{\text{interna}} = \sum_{i \in \text{particiones ocupadas}} \left( \text{Tamaño}(\text{Partición}_i) - \text{Tamaño}(\text{Proceso}_i) \right)
  $$

  $$
  \%\text{Frag}_{\text{interna}} = \left( \frac{\text{Frag}_{\text{interna}}}{\text{Memoria Total}} \right) \times 100
  $$

* **Fragmentación Externa** (aplica en particiones dinámicas):

  Es el espacio libre que queda **disperso** cuando en la memoria existen **dos o más huecos** simultáneos. Si hay `0` o `1` hueco, el espacio libre es contiguo y no hay fragmentación externa (`0`).

  $$
  \text{Frag}_{\text{externa}} =
  \begin{cases}
  \displaystyle\sum_{j \in \text{huecos libres}} \text{Tamaño}(\text{Hueco}_j) & \text{si } \#\text{huecos} \ge 2 \\[6pt]
  0 & \text{si } \#\text{huecos} \le 1
  \end{cases}
  $$

  $$
  \%\text{Frag}_{\text{externa}} = \left( \frac{\text{Frag}_{\text{externa}}}{\text{Memoria Total}} \right) \times 100
  $$

  En particiones fijas siempre vale `0` (el desperdicio se contabiliza como fragmentación interna). El simulador muestra este valor **en cada instante `t`**: en el mapa, en las tarjetas de indicadores y en la tabla de historial por instante.

* **Indicadores adicionales recomendados (para validar el Taller 2):**

  * Tiempo de espera y **Tiempo de retorno medio** ($\overline{T_r} = \frac{1}{n}\sum (t_{\text{fin}} - t_{\text{llegada}})$).

### Arquitectura Sugerida para el Simulador

1. **Módulo de Configuración (Entrada):**

   * Tamaño total de memoria y tamaño reservado para el S.O.

   * Selector de modo: `Particiones Fijas` (definir lista de tamaños) o `Particiones Dinámicas`.

   * Selector de política de memoria: `First Fit`, `Best Fit`, `Worst Fit`.

   * Selector de política de planificación: `FCFS`, `SJF`, etc.

   * Tabla editable de procesos + botón para cargar **presets** (Taller 1 y Taller 2 del PDF).

2. **Motor de Simulación (Lógica):**

   * Reloj de simulación con controles: `Iniciar`, `Pausar`, `Paso a paso (t+1)`, `Reiniciar`.

   * Cola de procesos listos/esperando memoria.

   * Lógica de asignación, liberación y fusión de huecos adyacentes (coalescencia).

3. **Módulo de Visualización y Reportes (Salida):**

   * Gráfico visual de la memoria en el instante actual $t$.

   * Panel de métricas en tiempo real (valores absolutos y porcentajes).

   * Historial / línea de tiempo de estados y tabla resumen final (tiempos de retorno y evolución de la fragmentación).

### Checklist para la Presentación en Clase

* [ ] ¿Se pueden cargar y demostrar fácilmente los **Talleres 1 y 2** del PDF?

* [ ] ¿Se evidencia visualmente la diferencia entre **fragmentación interna** (fijas) y **fragmentación externa** (dinámicas)?

* [ ] ¿Se fusionan correctamente los huecos libres contiguos al terminar procesos en particiones dinámicas?

* [ ] ¿Los porcentajes de espacio ocupado, libre y fragmentación suman coherentemente el $100\%$ de la memoria?

* [ ] ¿El simulador permite avanzar paso a paso para explicar el comportamiento de *First Fit*, *Best Fit* y *Worst Fit* frente al docente?

---

## Parte 3: Posibles Implementaciones Futuras (Hoja de Ruta del Simulador de S.O.)

Con miras a escalar este proyecto hacia un **Simulador Integral de Sistema Operativo** (alineado con las unidades posteriores del curso y la presentación final en plenaria), la arquitectura modular propuesta permitirá incorporar las siguientes extensiones futuras:

### 1. Módulo de Sistemas de Archivos
* **Objetivo:** Comprender e implementar la gestión de almacenamiento secundario.
* **Posibles funcionalidades:**
  * Simulación de **archivos y sus atributos** (nombre, tamaño, tipo, permisos, marcas de tiempo) y **operaciones básicas** (crear, leer, escribir, eliminar, truncar).
  * Árbol jerárquico de **directorios** y estructura interna del sistema de archivos (inodos, tablas FAT, bloques de datos).
  * Visualización de **métodos de asignación en disco** (contigua, enlazada e indexada) y mecanismos básicos de protección de archivos.

### 2. Módulo de Sistemas de Entrada y Salida (E/S)
* **Objetivo:** Analizar el comportamiento de dispositivos de E/S y la planificación de disco a través de problemas prácticos.
* **Posibles funcionalidades:**
  * Simulación de colas de peticiones de E/S, *buffering*, *spooling* e interrupciones.
  * Algoritmos de **planificación de disco** (FCFS, SSTF, SCAN, C-SCAN, LOOK) con gráficos de movimiento del cabezal y cálculo de desplazamiento total.

### 3. Módulo de Protección y Seguridad
* **Objetivo:** Analizar y simular escenarios de seguridad y control de acceso dentro del S.O.
* **Posibles funcionalidades:**
  * **Dominios de protección** y matrices de control de acceso (ACL / listas de capacidades).
  * Simulación de flujos de **autenticación y autorización** de usuarios y procesos.
  * Casos interactivos de **amenazas y mecanismos de protección** (aislamiento de memoria, prevención de accesos no autorizados, detección de anomalías).

### 4. Módulo de Virtualización y Sistemas Distribuidos
* **Objetivo:** Comprender entornos virtualizados y distribuidos mediante simulación visual.
* **Posibles funcionalidades:**
  * Simulación de un **hipervisor** asignando recursos (CPU y memoria) a múltiples máquinas virtuales (VM).
  * Escenarios básicos de **sistemas distribuidos** (nodos en red, balanceo de carga, comunicación entre procesos remotos y tolerancia a fallos).

### 5. Integración Final: Simulador Unificado de S.O. para Plenaria
* **Objetivo:** Consolidar la gestión de procesos, memoria, archivos, E/S y seguridad en una única plataforma interactiva para su **presentación en plenaria y retroalimentación**.
* **Enfoque arquitectónico recomendado:** Diseñar desde ahora el simulador de memoria con **componentes desacoplados** (por ejemplo, separando el motor lógico de la interfaz gráfica), de modo que cada unidad futura del curso pueda acoplarse como una nueva pestaña o módulo sin reescribir el núcleo del sistema.