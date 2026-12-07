"""Hoja de estilo de la vista de planificación de CPU."""

ESTILO_CPU = """
*, *::before, *::after { box-sizing: border-box; }
body { margin: 0; padding: 0 20px 80px; }
.envoltorio { max-width: 1180px; margin: 0 auto; }
h1, h2, h3 { margin: 0; font-weight: 700; letter-spacing: -0.4px; }
p { margin: 0; }
.seccion {
    background: var(--carta);
    border: 1px solid var(--borde);
    border-radius: 16px;
    padding: 26px 28px 30px;
    margin: 22px 0;
}
.portada { text-align: center; padding: 46px 28px 34px; }
.portada h1 { font-size: 30px; }
.portada .subtitulo { color: var(--texto-suave); margin-top: 10px; font-size: 15px; }
.controles {
    position: sticky; top: 0; z-index: 50;
    display: flex; flex-wrap: wrap; align-items: center; gap: 10px;
    background: var(--carta); border: 1px solid var(--borde);
    border-radius: 13px; padding: 12px 16px; margin: 22px 0;
    box-shadow: 0 8px 24px rgba(0, 0, 0, 0.35);
}
.boton {
    font: inherit; font-size: 14px; cursor: pointer;
    background: var(--fondo-alterno); color: var(--texto);
    border: 1px solid var(--borde); border-radius: 9px; padding: 8px 15px;
}
.boton:hover { border-color: var(--acento); }
.boton-primario { background: var(--acento); color: #12161f; border-color: var(--acento); font-weight: 600; }
.boton[aria-pressed="true"] { border-color: var(--destacado); color: var(--destacado); }
.control-quantum {
    display: flex; align-items: center; gap: 8px;
    color: var(--texto-suave); font-size: 13px;
}
.control-quantum input {
    width: 68px; font: inherit; background: var(--fondo-alterno); color: var(--texto);
    border: 1px solid var(--borde); border-radius: 8px; padding: 6px 9px;
}
.control-quantum input:focus { outline: none; border-color: var(--acento); }
.control-velocidad {
    margin-left: auto; display: flex; align-items: center; gap: 8px;
    color: var(--texto-suave); font-size: 13px;
}
.control-velocidad select {
    font: inherit; background: var(--fondo-alterno); color: var(--texto);
    border: 1px solid var(--borde); border-radius: 8px; padding: 6px 10px;
}
.titulo-seccion {
    display: flex; align-items: baseline; gap: 12px;
    font-size: 22px; margin-bottom: 6px;
}
.numero {
    display: inline-flex; align-items: center; justify-content: center;
    width: 32px; height: 32px; border-radius: 9px; flex: 0 0 32px;
    font-size: 15px; color: #12161f; background: var(--acento-seccion);
}
.descripcion { color: var(--texto-suave); font-size: 14.5px; max-width: 78ch; margin-bottom: 20px; }
.rotulo { font-size: 12px; text-transform: uppercase; letter-spacing: 1.2px;
          color: var(--texto-suave); margin: 22px 0 9px; }
.tabla { width: 100%; border-collapse: collapse; font-size: 14px; }
.tabla th {
    text-align: right; padding: 10px 12px; color: var(--texto-suave);
    font-size: 11.5px; text-transform: uppercase; letter-spacing: 0.9px;
    border-bottom: 1px solid var(--borde); white-space: nowrap;
}
.tabla th:first-child, .tabla td:first-child { text-align: left; }
.tabla td { padding: 9px 12px; border-bottom: 1px solid var(--borde); text-align: right; }
.tabla tbody tr:nth-child(even) { background: var(--fondo-alterno); }
.tabla tfoot td {
    font-weight: 700; text-align: right; color: var(--acento);
    border-bottom: none; border-top: 2px solid var(--acento); padding-top: 11px;
}
.tabla tfoot td:first-child { text-align: left; }
.tabla td.mejor { color: var(--exito); font-weight: 700; }
.contiene-gantt { overflow-x: auto; border-radius: 11px; background: var(--fondo-alterno); }
.colas { display: grid; grid-template-columns: repeat(3, 1fr); gap: 12px; margin-top: 4px; }
.cola {
    background: var(--fondo-alterno); border: 1px solid var(--borde);
    border-radius: 11px; padding: 11px 13px; min-height: 74px;
}
.cola h4 {
    font-size: 11px; text-transform: uppercase; letter-spacing: 1px;
    color: var(--texto-suave); margin: 0 0 9px;
}
.cola .chips { display: flex; flex-wrap: wrap; gap: 6px; }
.chip {
    display: inline-flex; align-items: center; gap: 6px;
    background: var(--carta); border: 1px solid var(--borde); border-radius: 20px;
    padding: 3px 11px 3px 8px; font-size: 12.5px;
    font-family: 'Cascadia Mono', Consolas, monospace;
}
.chip i { width: 9px; height: 9px; border-radius: 50%; display: inline-block; }
.vacio { color: var(--texto-suave); font-size: 12.5px; }
.cursor { stroke: var(--destacado); stroke-width: 1.6; }
.resumen-linea {
    display: flex; flex-wrap: wrap; gap: 10px; margin-top: 18px; list-style: none; padding: 0;
}
.resumen-linea li {
    background: var(--fondo-alterno); border: 1px solid var(--borde);
    border-radius: 9px; padding: 8px 14px; font-size: 13.5px; color: var(--texto-suave);
}
.resumen-linea b { color: var(--texto); }
.aviso-expulsion {
    border-left: 3px solid var(--destacado); background: var(--fondo-alterno);
    padding: 10px 15px; border-radius: 0 9px 9px 0; font-size: 13.5px;
    color: var(--texto-suave); margin-bottom: 18px;
}
.aviso-expulsion b { color: var(--destacado); }
.pie { text-align: center; color: var(--texto-suave); font-size: 13px; margin-top: 34px; }
.pie code { background: var(--fondo-alterno); padding: 2px 7px; border-radius: 5px; }
.aviso-error {
    border-left: 3px solid var(--destacado); background: var(--fondo-alterno);
    padding: 16px 20px; border-radius: 0 9px 9px 0; margin: 26px 0; font-size: 14px;
}
"""
