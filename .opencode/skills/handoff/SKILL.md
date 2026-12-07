---
name: handoff
description: Actualiza ESTADO.md con un resumen mínimo del proyecto antes de pausar el trabajo.
---

Cuando se invoque este skill:
1. Sobrescribe `ESTADO.md` en la raíz con un máximo de 15 líneas usando exactamente esta estructura:
   - **Último cambio validado:** 1 línea concreta.
   - **Paridad Python/JS:** indicar si `memoria/` y `reporte/motor_memoria.py` están sincronizados y si `python _verificar.py` pasó.
   - **Pendiente exacto:** 1 a 3 viñetas cortas con lo que sigue.
   - **Archivos para retomar:** máximo 3 rutas exactas a adjuntar con `@` en el próximo `/new`.
2. No leas archivos de la zona congelada ni `reporte.html`.
3. No incluyas fragmentos de código ni explicaciones largas en `ESTADO.md`.