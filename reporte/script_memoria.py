"""JavaScript del mapa de memoria, indicadores y controles de reproducción."""

from reporte.motor_memoria import MOTOR_MEMORIA

UI_MEMORIA = r"""
(function () {
    const DATOS_MEMORIA = __DATOS_MEMORIA__;
    const ANCHO = 1140;
    const ALTO = 72;
    const COLOR_SO = "#55607a";
    const COLOR_FRAG = "#8a5a2b";
    const VELOCIDAD_MS = 750;

    const estado = {
        indice: 0,
        corriendo: false,
        timer: null,
        escenario: null,
        config: null
    };

    function elemento(id) {
        return document.getElementById(id);
    }

    function escapar(texto) {
        return String(texto)
            .replace(/&/g, "&amp;")
            .replace(/</g, "&lt;")
            .replace(/>/g, "&gt;");
    }

    // ------------------------------------------------------------------
    //  Configuración visual de la memoria
    // ------------------------------------------------------------------
    function reconstruirParticiones(cantidad, valores) {
        const contenedor = elemento('memoria-particiones');
        const previos = valores || Array.from(contenedor.querySelectorAll('input'))
            .map(function (entrada) { return entrada.value; });
        const base = DATOS_MEMORIA.config.tamanos_fijos || [];
        const total = Math.max(0, Math.min(30, Math.floor(Number(cantidad) || 0)));

        contenedor.innerHTML = '';
        for (let i = 0; i < total; i += 1) {
            let valor;
            if (previos[i] !== undefined && previos[i] !== '') {
                valor = previos[i];
            } else if (base[i] !== undefined) {
                valor = base[i];
            } else {
                valor = 20;
            }

            const etiqueta = document.createElement('label');
            etiqueta.className = 'memoria-particion';
            etiqueta.innerHTML = '<span>Part. ' + (i + 1) + '</span>' +
                '<input type="number" min="1" step="1" value="' + valor + '">';
            contenedor.appendChild(etiqueta);
        }
    }

    function leerConfiguracion() {
        const entradas = document.querySelectorAll('#memoria-particiones input');
        const tamanos = [];
        for (let i = 0; i < entradas.length; i += 1) {
            tamanos.push(Number(entradas[i].value));
        }
        return {
            memoria_total: Number(elemento('memoria-total').value),
            tamano_so: Number(elemento('memoria-so').value),
            tamanos_fijos: tamanos,
            cantidad: tamanos.length
        };
    }

    function mostrarError(mensaje) {
        const aviso = elemento('memoria-config-error');
        aviso.style.display = '';
        aviso.innerHTML = '<b>Configuración no válida:</b> ' + escapar(mensaje);
    }

    function ocultarError() {
        const aviso = elemento('memoria-config-error');
        aviso.style.display = 'none';
        aviso.innerHTML = '';
    }

    function actualizarResumenConfig(config) {
        const tamanos = config.tamanos_fijos || [];
        let suma = 0;
        for (let i = 0; i < tamanos.length; i += 1) {
            suma += Number(tamanos[i]) || 0;
        }
        const resto = Number(config.memoria_total) - Number(config.tamano_so) - suma;
        elemento('memoria-config-resumen').innerHTML =
            'SO <b>' + config.tamano_so + ' KB</b> · ' +
            tamanos.length + ' particiones (<b>' + suma + ' KB</b>) · ' +
            'Total <b>' + config.memoria_total + ' KB</b> · ' +
            'Resto <b>' + resto + ' KB</b>';
    }

    function actualizarDescripcion(config) {
        const tamanos = config.tamanos_fijos || [];
        let suma = 0;
        for (let i = 0; i < tamanos.length; i += 1) {
            suma += Number(tamanos[i]) || 0;
        }
        elemento('memoria-descripcion').innerHTML =
            'Simulación del estado de la memoria en cada instante de tiempo. ' +
            'Memoria total: <b>' + config.memoria_total + ' KB</b>; ' +
            'S.O.: <b>' + config.tamano_so + ' KB</b>; ' +
            tamanos.length + ' partición(es) fija(s) que suman <b>' + suma + ' KB</b>. ' +
            'La fragmentación externa se calcula cuando hay 2 o más huecos en ' +
            'particiones dinámicas.';
    }

    function configuracionActual() {
        return estado.config || DATOS_MEMORIA.config;
    }

    function aplicarConfiguracion() {
        const cantidad = Math.max(0, Math.min(30,
            Math.floor(Number(elemento('memoria-cantidad').value) || 0)));
        const entradas = document.querySelectorAll('#memoria-particiones input');
        if (entradas.length !== cantidad) {
            reconstruirParticiones(cantidad);
        }

        const config = leerConfiguracion();
        try {
            if (elemento('memoria-modo').value === MotorMemoria.MODO_FIJO) {
                MotorMemoria.crearSegmentos(config, MotorMemoria.MODO_FIJO);
            }
            MotorMemoria.crearSegmentos(config, MotorMemoria.MODO_DINAMICO);
        } catch (error) {
            mostrarError(error.message);
            return;
        }

        estado.config = config;
        ocultarError();
        actualizarResumenConfig(config);
        actualizarDescripcion(config);
        recalcular();
    }

    // ------------------------------------------------------------------
    //  Simulación y render
    // ------------------------------------------------------------------
    function recalcular() {
        const modo = elemento('memoria-modo').value;
        const ajuste = elemento('memoria-ajuste').value;
        const planificacion = elemento('memoria-planificacion').value;
        const config = configuracionActual();

        try {
            estado.escenario = MotorMemoria.simular(
                DATOS_MEMORIA.procesos, config, modo, ajuste, planificacion
            );
            estado.indice = 0;
            ocultarError();
            actualizarDescripcion(config);
            render();
        } catch (error) {
            mostrarError(error.message);
        }
    }

    function rect(x, y, ancho, alto, relleno, extra) {
        return '<rect x="' + x + '" y="' + y + '" width="' + ancho + '" height="' + alto +
               '" rx="3" fill="' + relleno + '" ' + (extra || '') + '/>';
    }

    function colorProceso(id) {
        return DATOS_MEMORIA.colores[id] || "#ffffff";
    }

    function dibujarMapa(instancia) {
        const contenedor = elemento('memoria-mapa');
        const ind = instancia.indicadores;
        const total = ind.memoria_total || 1;
        const escala = ANCHO / total;
        const externa = ind.frag_externa > 0;
        const partes = [];

        partes.push('<svg viewBox="0 0 ' + ANCHO + ' ' + ALTO + '" width="100%" ' +
                    'height="' + ALTO + '" role="img" aria-label="Mapa de memoria">');
        partes.push('<defs>' +
            '<pattern id="rayas-libre" width="8" height="8" patternUnits="userSpaceOnUse" ' +
            'patternTransform="rotate(45)">' +
            '<rect width="8" height="8" fill="#1b2130"/>' +
            '<line x1="0" y1="0" x2="0" y2="8" stroke="#2f3a4f" stroke-width="3"/>' +
            '</pattern>' +
            '<pattern id="rayas-frag" width="6" height="6" patternUnits="userSpaceOnUse" ' +
            'patternTransform="rotate(45)">' +
            '<rect width="6" height="6" fill="#232b3a"/>' +
            '<line x1="0" y1="0" x2="0" y2="6" stroke="' + COLOR_FRAG + '" stroke-width="3"/>' +
            '</pattern>' +
            '</defs>');

        instancia.segmentos.forEach(function (segmento) {
            const x = segmento.base * escala;
            const ancho = Math.max(1, segmento.tamano * escala);
            const etiqueta = segmento.id || '';
            let titulo;

            if (segmento.tipo === 'libre') {
                titulo = 'Hueco libre: ' + segmento.tamano + ' KB' +
                    (externa ? ' (fragmentación externa)' : '');
            } else if (segmento.tipo === 'so') {
                titulo = 'Sistema Operativo: ' + segmento.tamano + ' KB';
            } else {
                titulo = etiqueta + ': ' + segmento.tamano_proceso + ' KB' +
                    (segmento.frag_interna
                        ? ' (+' + segmento.frag_interna + ' KB frag. interna)'
                        : '');
            }

            if (segmento.tipo === 'so') {
                partes.push(rect(x, 0, ancho, ALTO, COLOR_SO,
                    'stroke="#2f3a4f" stroke-width="1"'));
                if (ancho > 44) {
                    partes.push('<text x="' + (x + ancho / 2) + '" y="' + (ALTO / 2 + 5) +
                        '" fill="#e6ebf5" font-size="13" text-anchor="middle" ' +
                        'font-family="monospace">SO</text>');
                }
            } else if (segmento.tipo === 'libre') {
                partes.push(rect(x, 0, ancho, ALTO,
                    externa ? 'url(#rayas-frag)' : 'url(#rayas-libre)',
                    'stroke="#2f3a4f" stroke-width="1"'));
                if (ancho > 70) {
                    partes.push('<text x="' + (x + ancho / 2) + '" y="' + (ALTO / 2 + 5) +
                        '" fill="' + (externa ? '#ffb454' : '#8a94a8') + '" font-size="12" ' +
                        'text-anchor="middle" font-family="monospace">Libre ' +
                        segmento.tamano + ' KB</text>');
                }
            } else {
                const anchoProceso = Math.max(1, segmento.tamano_proceso * escala);
                partes.push(rect(x, 0, anchoProceso, ALTO, colorProceso(segmento.id),
                    'stroke="#12161f" stroke-width="1"'));
                if (anchoProceso > 34) {
                    partes.push('<text x="' + (x + anchoProceso / 2) + '" y="' + (ALTO / 2 + 5) +
                        '" fill="#12161f" font-size="13" font-weight="700" ' +
                        'text-anchor="middle" font-family="monospace">' + etiqueta + '</text>');
                }
                if (segmento.frag_interna > 0) {
                    const anchoFrag = Math.max(1, segmento.frag_interna * escala);
                    partes.push(rect(x + anchoProceso, 0, anchoFrag, ALTO, 'url(#rayas-frag)',
                        'stroke="#2f3a4f" stroke-width="1"'));
                    if (anchoFrag > 30) {
                        partes.push('<text x="' + (x + anchoProceso + anchoFrag / 2) + '" y="' +
                            (ALTO / 2 + 4) + '" fill="#ffb454" font-size="10" ' +
                            'text-anchor="middle" font-family="monospace">FI</text>');
                    }
                }
            }

            partes.push('<rect x="' + x + '" y="0" width="' + ancho + '" height="' + ALTO +
                        '" fill="transparent"><title>' + escapar(titulo) + '</title></rect>');
        });

        partes.push('</svg>');
        if (externa) {
            partes.push('<div class="frag-externa-caption">Fragmentación externa: <b>' +
                ind.frag_externa + ' KB</b> repartidos en <b>' + ind.huecos +
                '</b> huecos libres.</div>');
        }
        contenedor.innerHTML = partes.join('');
    }

    function tarjeta(etiqueta, valor, porcentaje, alerta, unidad, detalle) {
        const sufijo = unidad === false ? '' : ' KB';
        const clase = 'indicador' + (alerta ? ' alerta' : '');
        const pct = (porcentaje === null || porcentaje === undefined)
            ? ''
            : '<span class="porcentaje">' + Number(porcentaje).toFixed(1) + '%</span>';
        const extra = detalle ? '<span class="detalle">' + escapar(detalle) + '</span>' : '';
        return '<div class="' + clase + '">' +
               '<span class="etiqueta">' + etiqueta + '</span>' +
               '<span class="valor">' + valor + sufijo + pct + '</span>' +
               extra +
               '</div>';
    }

    function dibujarIndicadores(instancia) {
        const ind = instancia.indicadores;
        elemento('memoria-indicadores').innerHTML = [
            tarjeta('Ocupado real', ind.ocupado_real, ind.ocupado_pct, false),
            tarjeta('Libre total', ind.libre_total, ind.libre_pct, false),
            tarjeta('Frag. interna', ind.frag_interna, ind.frag_interna_pct,
                ind.frag_interna > 0),
            tarjeta('Frag. externa', ind.frag_externa, ind.frag_externa_pct,
                ind.frag_externa > 0, true, ind.huecos + ' hueco(s)'),
            tarjeta('Huecos libres', ind.huecos, null, ind.huecos >= 2, false),
            tarjeta('En memoria', ind.en_memoria, null, false, false),
            tarjeta('Esperando', ind.esperando, null, ind.esperando > 0, false),
            tarjeta('Terminados', ind.terminados, null, false, false)
        ].join('');

        const reservado = ind.ocupado_real + ind.frag_interna;
        const libreVisual = Math.max(0, ind.memoria_total - reservado);
        const total = ind.memoria_total || 1;
        elemento('memoria-barra').innerHTML =
            '<div style="width:' + (ind.ocupado_real / total * 100) +
            '%;background:var(--acento)"></div>' +
            '<div style="width:' + (ind.frag_interna / total * 100) +
            '%;background:var(--destacado)"></div>' +
            '<div style="width:' + (libreVisual / total * 100) +
            '%;background:var(--borde)"></div>';
    }

    function dibujarHistorial(escenario) {
        const filas = escenario.instantaneas.map(function (instante, indice) {
            const ind = instante.indicadores;
            const activa = indice === estado.indice
                ? ' class="fila-instante activa"'
                : ' class="fila-instante"';
            return '<tr' + activa + ' data-indice="' + indice + '">' +
                '<td>' + instante.t + '</td>' +
                '<td>' + ind.ocupado_real + ' KB</td>' +
                '<td>' + ind.libre_total + ' KB</td>' +
                '<td>' + ind.huecos + '</td>' +
                '<td>' + ind.frag_interna + ' KB</td>' +
                '<td>' + ind.frag_externa + ' KB</td>' +
                '</tr>';
        }).join('');

        elemento('memoria-historial').innerHTML =
            '<table class="tabla tabla-compacta"><thead><tr>' +
            '<th>t</th><th>Ocupado</th><th>Libre</th><th>Huecos</th>' +
            '<th>Frag. interna</th><th>Frag. externa</th>' +
            '</tr></thead><tbody>' + filas + '</tbody></table>';

        Array.from(document.querySelectorAll('#memoria-historial tr.fila-instante'))
            .forEach(function (fila) {
                fila.addEventListener('click', function () {
                    pausar();
                    estado.indice = Number(fila.getAttribute('data-indice'));
                    render();
                });
            });
    }

    function dibujarCarga(planificacion) {
        const conPrioridad = planificacion === 'Prioridad';
        let encabezados = '<th>Proceso</th><th>T. Llegada</th><th>Duración</th><th>Tamaño</th>';
        if (conPrioridad) { encabezados += '<th>Prioridad</th>'; }

        const filas = DATOS_MEMORIA.procesos.map(function (p) {
            let celdas = '<td>' + escapar(p.id) + '</td>' +
                '<td>' + p.t_llegada + '</td>' +
                '<td>' + p.duracion + '</td>' +
                '<td>' + p.tamano + ' KB</td>';
            if (conPrioridad) { celdas += '<td>' + p.prioridad + '</td>'; }
            return '<tr>' + celdas + '</tr>';
        }).join('');

        elemento('memoria-carga').innerHTML =
            '<table class="tabla"><thead><tr>' + encabezados +
            '</tr></thead><tbody>' + filas + '</tbody></table>';
    }

    function dibujarProcesos(escenario, planificacion) {
        const conPrioridad = planificacion === 'Prioridad';
        const filas = escenario.procesos.map(function (p) {
            const inicio = p.t_inicio === null ? '—' : p.t_inicio;
            const tf = p.tf === null ? '—' : p.tf;
            const tr = p.tr === null ? '—' : p.tr;
            const te = p.te === null ? '—' : p.te;
            const base = p.base === null ? '—' : p.base;

            let celdas = '<td>' + escapar(p.id) + '</td>' +
                '<td>' + p.tamano + '</td>' +
                '<td>' + p.t_llegada + '</td>' +
                '<td>' + p.duracion + '</td>';
            if (conPrioridad) { celdas += '<td>' + p.prioridad + '</td>'; }
            celdas += '<td>' + inicio + '</td>' +
                '<td>' + tf + '</td>' +
                '<td>' + tr + '</td>' +
                '<td>' + te + '</td>' +
                '<td>' + base + '</td>' +
                '<td>' + p.frag_interna + '</td>';
            return '<tr>' + celdas + '</tr>';
        }).join('');

        let encabezados = '<th>Proceso</th><th>Tamaño</th><th>Llegada</th><th>Duración</th>';
        if (conPrioridad) { encabezados += '<th>Prioridad</th>'; }
        encabezados += '<th>Inicio</th><th>Fin (TF)</th><th>Retorno (TR)</th>' +
            '<th>Espera (TE)</th><th>Base</th><th>Frag. int.</th>';

        elemento('memoria-procesos').innerHTML =
            '<table class="tabla"><thead><tr>' + encabezados +
            '</tr></thead><tbody>' + filas + '</tbody></table>';
    }

    function dibujarResumen(escenario) {
        const r = escenario.resumen;
        elemento('memoria-resumen').innerHTML =
            '<li>Completados: <b>' + r.completados + '/' + r.cantidad + '</b></li>' +
            '<li>No atendidos: <b>' + r.no_atendidos + '</b></li>' +
            '<li>Retorno promedio: <b>' + r.tr_prom + '</b></li>' +
            '<li>Espera promedio: <b>' + r.te_prom + '</b></li>' +
            '<li>Frag. interna final: <b>' + r.frag_interna_final + ' KB</b></li>' +
            '<li>Frag. externa final: <b>' + r.frag_externa_final + ' KB</b></li>';

        const aviso = elemento('memoria-aviso');
        if (r.no_atendidos > 0) {
            aviso.style.display = '';
            aviso.innerHTML = '<b>Atención:</b> ' + r.no_atendidos +
                ' proceso(s) no pudieron entrar a memoria con esta configuración.';
        } else {
            aviso.style.display = 'none';
        }
    }

    function render() {
        const escenario = estado.escenario;
        if (!escenario) { return; }

        const total = escenario.instantaneas.length;
        if (estado.indice >= total) { estado.indice = total - 1; }
        if (estado.indice < 0) { estado.indice = 0; }

        const instancia = escenario.instantaneas[estado.indice];
        dibujarMapa(instancia);
        dibujarIndicadores(instancia);
        dibujarHistorial(escenario);
        dibujarCarga(escenario.politica_planificacion);
        dibujarProcesos(escenario, escenario.politica_planificacion);
        dibujarResumen(escenario);

        elemento('memoria-tiempo').textContent = 't = ' + instancia.t;
        const slider = elemento('memoria-slider');
        slider.max = total - 1;
        slider.value = estado.indice;
    }

    // ------------------------------------------------------------------
    //  Controles de reproducción
    // ------------------------------------------------------------------
    function pausar() {
        estado.corriendo = false;
        elemento('memoria-play').textContent = 'Reproducir';
        clearInterval(estado.timer);
        estado.timer = null;
    }

    function reproducir() {
        const escenario = estado.escenario;
        if (!escenario) { return; }
        if (estado.indice >= escenario.instantaneas.length - 1) {
            estado.indice = 0;
            render();
        }
        estado.corriendo = true;
        elemento('memoria-play').textContent = 'Pausa';
        clearInterval(estado.timer);
        estado.timer = setInterval(function () {
            if (!estado.escenario) { pausar(); return; }
            if (estado.indice >= estado.escenario.instantaneas.length - 1) {
                pausar();
                return;
            }
            estado.indice += 1;
            render();
        }, VELOCIDAD_MS);
    }

    function paso() {
        pausar();
        if (!estado.escenario) { return; }
        if (estado.indice < estado.escenario.instantaneas.length - 1) {
            estado.indice += 1;
            render();
        }
    }

    function reiniciar() {
        pausar();
        estado.indice = 0;
        render();
    }

    function cambiarEscenario() {
        pausar();
        recalcular();
    }

    // ------------------------------------------------------------------
    //  Eventos
    // ------------------------------------------------------------------
    elemento('memoria-play').addEventListener('click', function () {
        if (estado.corriendo) { pausar(); } else { reproducir(); }
    });
    elemento('memoria-paso').addEventListener('click', paso);
    elemento('memoria-reset').addEventListener('click', reiniciar);
    elemento('memoria-slider').addEventListener('input', function (evento) {
        pausar();
        estado.indice = Number(evento.target.value);
        render();
    });

    ['memoria-modo', 'memoria-ajuste', 'memoria-planificacion']
        .forEach(function (id) {
            elemento(id).addEventListener('change', cambiarEscenario);
        });

    elemento('memoria-cantidad').addEventListener('change', function () {
        reconstruirParticiones(Number(elemento('memoria-cantidad').value));
    });

    elemento('memoria-aplicar').addEventListener('click', aplicarConfiguracion);
    ['memoria-total', 'memoria-so'].forEach(function (id) {
        elemento(id).addEventListener('change', aplicarConfiguracion);
        elemento(id).addEventListener('keydown', function (evento) {
            if (evento.key === 'Enter') { aplicarConfiguracion(); }
        });
    });
    elemento('memoria-cantidad').addEventListener('keydown', function (evento) {
        if (evento.key === 'Enter') { aplicarConfiguracion(); }
    });
    elemento('memoria-particiones').addEventListener('change', aplicarConfiguracion);
    elemento('memoria-particiones').addEventListener('keydown', function (evento) {
        if (evento.key === 'Enter') { aplicarConfiguracion(); }
    });

    // ------------------------------------------------------------------
    //  Arranque
    // ------------------------------------------------------------------
    const configInicial = DATOS_MEMORIA.config;
    reconstruirParticiones(
        (configInicial.tamanos_fijos || []).length,
        configInicial.tamanos_fijos || []
    );
    estado.config = configInicial;
    actualizarResumenConfig(configInicial);
    actualizarDescripcion(configInicial);
    recalcular();
})();
"""

SCRIPT_MEMORIA = MOTOR_MEMORIA + "\n" + UI_MEMORIA
