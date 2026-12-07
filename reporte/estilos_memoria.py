"""Hoja de estilo de la vista de gestión de memoria."""

ESTILO_MEMORIA = """
.subtitulo-memoria {
    margin: 0 0 12px; font-size: 16px; color: var(--texto);
}
.memoria-config {
    background: var(--fondo-alterno); border: 1px solid var(--borde);
    border-radius: 13px; padding: 16px 18px; margin: 18px 0 6px;
}
.memoria-config-grid {
    display: grid; grid-template-columns: repeat(auto-fit, minmax(190px, 1fr));
    gap: 12px;
}
.memoria-config-grid label,
.memoria-particion {
    display: flex; flex-direction: column; gap: 6px;
    font-size: 12px; text-transform: uppercase; letter-spacing: 1px;
    color: var(--texto-suave);
}
.memoria-config input {
    font: inherit; font-size: 14px; text-transform: none; letter-spacing: normal;
    background: var(--fondo); color: var(--texto);
    border: 1px solid var(--borde); border-radius: 9px; padding: 8px 11px;
}
.memoria-config input:focus {
    outline: none; border-color: var(--acento);
}
.memoria-particiones {
    display: grid; grid-template-columns: repeat(auto-fit, minmax(120px, 1fr));
    gap: 10px; margin-top: 8px;
}
.memoria-particion span {
    font-size: 11px; text-transform: uppercase; letter-spacing: 1px;
    color: var(--texto-suave);
}
.memoria-config-pie {
    display: flex; flex-wrap: wrap; align-items: center; gap: 14px; margin-top: 16px;
}
.memoria-config-resumen { font-size: 13px; color: var(--texto-suave); }
.nota-config {
    margin: 10px 0 0; font-size: 12.5px; color: var(--texto-suave);
}
.muestra-libre,
.muestra-frag-externa {
    width: 14px; height: 14px; border-radius: 4px; display: inline-block;
    border: 1px solid var(--borde);
}
.muestra-libre {
    background: repeating-linear-gradient(45deg, #1b2130 0 4px, #2f3a4f 4px 7px);
}
.muestra-frag-externa {
    background: repeating-linear-gradient(45deg, #232b3a 0 4px, #ffb454 4px 7px);
}
.indicador .detalle {
    display: block; margin-top: 5px; font-size: 11.5px; color: var(--texto-suave);
}
.tabla-compacta { font-size: 12.5px; }
.tabla-compacta th, .tabla-compacta td { padding: 6px 9px; }
.tabla-compacta tr.fila-instante.activa td {
    background: rgba(91, 157, 255, 0.16); color: var(--texto);
}
.tabla-compacta tr.fila-instante.activa td:first-child { color: var(--acento); }
.memoria-selectores {
    display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
    gap: 12px; margin: 16px 0 4px;
}
.memoria-selectores label {
    display: flex; flex-direction: column; gap: 6px;
    font-size: 12px; text-transform: uppercase; letter-spacing: 1px;
    color: var(--texto-suave);
}
.memoria-selectores select {
    font: inherit; font-size: 14px; text-transform: none; letter-spacing: normal;
    background: var(--fondo-alterno); color: var(--texto);
    border: 1px solid var(--borde); border-radius: 9px; padding: 9px 12px;
}
.mapa-memoria {
    margin-top: 18px; overflow-x: auto; border-radius: 11px;
    background: var(--fondo-alterno); padding: 14px;
}
.mapa-memoria svg { display: block; }
.leyenda-memoria {
    display: flex; flex-wrap: wrap; gap: 16px; margin-top: 14px;
    font-size: 12.5px; color: var(--texto-suave);
}
.leyenda-memoria span { display: inline-flex; align-items: center; gap: 7px; }
.leyenda-memoria i {
    width: 14px; height: 14px; border-radius: 4px; display: inline-block;
    border: 1px solid var(--borde);
}
.indicadores-memoria {
    display: grid; grid-template-columns: repeat(auto-fit, minmax(160px, 1fr));
    gap: 12px; margin-top: 18px;
}
.indicador {
    background: var(--fondo-alterno); border: 1px solid var(--borde);
    border-radius: 11px; padding: 13px 15px;
}
.indicador .etiqueta {
    display: block; font-size: 11px; text-transform: uppercase;
    letter-spacing: 1px; color: var(--texto-suave); margin-bottom: 6px;
}
.indicador .valor { font-size: 20px; font-weight: 700; color: var(--texto); }
.indicador .porcentaje { font-size: 12.5px; color: var(--acento); margin-left: 6px; }
.indicador.alerta { border-color: var(--destacado); }
.indicador.alerta .porcentaje { color: var(--destacado); }
.barra-porcentajes {
    display: flex; height: 14px; border-radius: 8px; overflow: hidden;
    margin-top: 16px; border: 1px solid var(--borde); background: var(--fondo-alterno);
}
.barra-porcentajes div { height: 100%; }
.tabla-memoria-wrap { margin-top: 20px; overflow-x: auto; }
.controles-memoria {
    display: flex; flex-wrap: wrap; align-items: center; gap: 10px; margin-top: 18px;
}
.controles-memoria .rango {
    display: flex; align-items: center; gap: 10px; flex: 1 1 260px;
    color: var(--texto-suave); font-size: 13px;
}
.controles-memoria input[type="range"] { flex: 1; accent-color: var(--acento); }
.tiempo-actual {
    font-family: 'Cascadia Mono', Consolas, monospace;
    color: var(--destacado); font-size: 13px; white-space: nowrap;
}
.chips-memoria { display: flex; flex-wrap: wrap; gap: 6px; margin-top: 8px; }
.resumen-memoria {
    display: flex; flex-wrap: wrap; gap: 10px; margin-top: 18px; list-style: none; padding: 0;
}
.resumen-memoria li {
    background: var(--fondo-alterno); border: 1px solid var(--borde);
    border-radius: 9px; padding: 8px 14px; font-size: 13.5px; color: var(--texto-suave);
}
.resumen-memoria b { color: var(--texto); }
.aviso-memoria {
    border-left: 3px solid var(--destacado); background: var(--fondo-alterno);
    padding: 10px 15px; border-radius: 0 9px 9px 0; font-size: 13.5px;
    color: var(--texto-suave); margin-top: 16px;
}
.aviso-memoria b { color: var(--destacado); }
"""
