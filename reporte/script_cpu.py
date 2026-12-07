"""JavaScript del diagrama de Gantt y de las colas de planificación."""

from reporte.motor_cpu import MOTOR_CPU

UI_CPU = """
(function () {
    const DATOS = __DATOS__;
    const ANCHO = 1140;
    const ALTO = 26;
    const MARGEN = { arriba: 16, derecha: 18, abajo: 32, izquierda: 74 };
    const COLOR_CS = "#55607a";

    const estado = { variante: "sin_cs", t: 0, corriendo: false, timer: null };
    const REGISTRO = {};

    function escalaTiempo(datos) {
        const util = ANCHO - MARGEN.izquierda - MARGEN.derecha;
        const total = Math.max(datos.tiempo_total, 1);
        return (instante) => MARGEN.izquierda + (instante / total) * util;
    }

    function dibujarMarco(datos) {
        const contenedor = document.getElementById(datos.contenedor);
        if (!datos.bloques.length) {
            contenedor.innerHTML = '<p class="descripcion">Sin bloques de ejecucion.</p>';
            return;
        }

        const est = DATOS.estilos;
        const posicionX = escalaTiempo(datos);
        const filas = datos.procesos.length + (datos.con_cs ? 1 : 0);
        const alto = MARGEN.arriba + filas * ALTO + MARGEN.abajo;
        const partes = [];

        partes.push('<svg viewBox="0 0 ' + ANCHO + ' ' + alto + '" width="100%" ' +
                    'height="' + alto + '" role="img" aria-label="Diagrama de Gantt">');

        const paso = Math.max(1, Math.ceil(datos.tiempo_total / 16));
        for (let t = 0; t <= datos.tiempo_total; t += paso) {
            const x = posicionX(t);
            partes.push('<line x1="' + x + '" y1="' + MARGEN.arriba + '" x2="' + x +
                        '" y2="' + (alto - MARGEN.abajo) + '" stroke="' + est.borde +
                        '" stroke-width="1" stroke-dasharray="3 4"/>');
            partes.push('<text x="' + x + '" y="' + (alto - MARGEN.abajo + 17) +
                        '" fill="' + est.textoSuave + '" font-size="11" ' +
                        'text-anchor="middle" font-family="monospace">' + t + '</text>');
        }
        partes.push('<line x1="' + MARGEN.izquierda + '" y1="' + (alto - MARGEN.abajo) +
                    '" x2="' + (ANCHO - MARGEN.derecha) + '" y2="' + (alto - MARGEN.abajo) +
                    '" stroke="' + est.borde + '" stroke-width="1.5"/>');
        partes.push('<text x="' + (ANCHO - MARGEN.derecha) + '" y="' + (alto - 4) +
                    '" fill="' + est.textoSuave + '" font-size="11" text-anchor="end">tiempo (t)</text>');

        datos.procesos.forEach(function (id, fila) {
            const y = MARGEN.arriba + fila * ALTO + ALTO / 2;
            partes.push('<text x="' + (MARGEN.izquierda - 12) + '" y="' + (y + 4) +
                        '" fill="' + est.texto + '" font-size="12" text-anchor="end" ' +
                        'font-family="monospace">' + id + '</text>');
            partes.push('<line x1="' + MARGEN.izquierda + '" y1="' + y + '" x2="' +
                        (ANCHO - MARGEN.derecha) + '" y2="' + y + '" stroke="' + est.fondo +
                        '" stroke-width="' + (ALTO - 6) + '"/>');
        });

        if (datos.con_cs) {
            const fila = datos.procesos.length;
            const y = MARGEN.arriba + fila * ALTO + ALTO / 2;
            partes.push('<text x="' + (MARGEN.izquierda - 12) + '" y="' + (y + 4) +
                        '" fill="' + est.textoSuave + '" font-size="12" text-anchor="end" ' +
                        'font-family="monospace">CS</text>');
            partes.push('<line x1="' + MARGEN.izquierda + '" y1="' + y + '" x2="' +
                        (ANCHO - MARGEN.derecha) + '" y2="' + y + '" stroke="' + est.fondo +
                        '" stroke-width="' + (ALTO - 6) + '"/>');
        }

        datos.bloques.forEach(function (bloque) {
            const x = posicionX(bloque.inicio);
            const ancho = Math.max(2, posicionX(bloque.fin) - x);
            const y = MARGEN.arriba + datos.procesos.indexOf(bloque.id) * ALTO + 3;
            partes.push('<rect class="barra" data-id="' + bloque.id + '" data-inicio="' +
                        bloque.inicio + '" data-fin="' + bloque.fin + '" x="' + x +
                        '" y="' + y + '" width="' + ancho + '" height="' + (ALTO - 6) +
                        '" rx="3" fill="' + datos.colores[bloque.id] + '" stroke="' +
                        est.borde + '" stroke-width="1" style="opacity:0;pointer-events:none"/>');
        });

        if (datos.con_cs) {
            const fila = datos.procesos.length;
            const y = MARGEN.arriba + fila * ALTO + 3;
            datos.bloques_cs.forEach(function (bloque) {
                const x = posicionX(bloque.inicio);
                const ancho = Math.max(2, posicionX(bloque.fin) - x);
                partes.push('<rect class="barra-cs" data-inicio="' + bloque.inicio +
                            '" data-fin="' + bloque.fin + '" x="' + x + '" y="' + y +
                            '" width="' + ancho + '" height="' + (ALTO - 6) + '" rx="3" fill="' +
                            COLOR_CS + '" stroke="' + est.borde +
                            '" stroke-width="1" style="opacity:0;pointer-events:none"/>');
            });
        }

        partes.push('<line class="cursor" x1="0" y1="' + MARGEN.arriba + '" x2="0" y2="' +
                    (alto - MARGEN.abajo) + '" style="opacity:0"/>');
        partes.push('</svg>');
        contenedor.innerHTML = partes.join('');

        REGISTRO[datos.contenedor] = {
            posicionX: posicionX,
            cursor: contenedor.querySelector('line.cursor'),
            barras: Array.from(contenedor.querySelectorAll('rect.barra')),
            barrasCs: Array.from(contenedor.querySelectorAll('rect.barra-cs')),
        };
    }

    function chip(id, datos) {
        return '<span class="chip"><i style="background:' + datos.colores[id] + '"></i>' +
               id + '</span>';
    }

    function actualizarColas(datos) {
        const cont = document.getElementById(datos.colas);
        if (!cont) return;

        let cpu = null;
        datos.bloques.forEach(function (b) {
            if (b.inicio <= estado.t && estado.t < b.fin && cpu === null) cpu = b.id;
        });

        const terminados = datos.info
            .filter(function (p) { return p.tf <= estado.t; })
            .sort(function (a, b) { return a.tf - b.tf; })
            .map(function (p) { return p.id; });
        const setTerminados = new Set(terminados);

        const proximoInicio = {};
        datos.bloques.forEach(function (b) {
            if (b.inicio >= estado.t) {
                if (proximoInicio[b.id] === undefined || b.inicio < proximoInicio[b.id]) {
                    proximoInicio[b.id] = b.inicio;
                }
            }
        });
        const listos = datos.info
            .filter(function (p) {
                return p.llegada <= estado.t && !setTerminados.has(p.id) && p.id !== cpu;
            })
            .map(function (p) { return p.id; })
            .sort(function (a, b) {
                return (proximoInicio[a] ?? 1e9) - (proximoInicio[b] ?? 1e9);
            });

        const escribir = function (clave, ids) {
            const caja = cont.querySelector('[data-cola="' + clave + '"] .chips');
            caja.innerHTML = ids.length
                ? ids.map(function (id) { return chip(id, datos); }).join('')
                : '<span class="vacio">—</span>';
        };
        escribir('cpu', cpu ? [cpu] : []);
        escribir('listos', listos);
        escribir('terminados', terminados);
    }

    function actualizar() {
        DATOS[estado.variante].graficos.forEach(function (datos) {
            const reg = REGISTRO[datos.contenedor];
            if (!reg) return;
            const pintar = function (lista) {
                lista.forEach(function (el) {
                    const inicio = +el.getAttribute('data-inicio');
                    const fin = +el.getAttribute('data-fin');
                    if (estado.t < inicio) {
                        el.style.opacity = '0';
                        el.style.pointerEvents = 'none';
                        return;
                    }
                    el.style.opacity = '1';
                    el.style.pointerEvents = 'auto';
                    const x = reg.posicionX(inicio);
                    el.setAttribute('x', x);
                    el.setAttribute('width',
                        Math.max(0, reg.posicionX(Math.min(fin, estado.t)) - x));
                });
            };
            pintar(reg.barras);
            pintar(reg.barrasCs);

            const xc = reg.posicionX(estado.t);
            reg.cursor.setAttribute('x1', xc);
            reg.cursor.setAttribute('x2', xc);
            reg.cursor.style.opacity = estado.t > 0 ? '1' : '0';

            actualizarColas(datos);
        });
    }

    function maxTiempo() {
        return Math.max.apply(null, DATOS[estado.variante].graficos
            .map(function (c) { return c.tiempo_total; }).concat([1]));
    }

    function pasoActual() {
        return Math.max(1, Math.ceil(maxTiempo() / 200));
    }

    function intervaloMs() {
        const valores = { lenta: 140, normal: 65, rapida: 28 };
        const actual = document.getElementById('velocidad').value;
        return valores[actual] || 65;
    }

    function tick() {
        estado.t += pasoActual();
        if (estado.t >= maxTiempo()) {
            estado.t = maxTiempo();
            actualizar();
            pausar();
            return;
        }
        actualizar();
    }

    function reproducir() {
        if (estado.t >= maxTiempo()) reiniciar();
        estado.corriendo = true;
        document.getElementById('boton-play').textContent = 'Pausa';
        clearInterval(estado.timer);
        estado.timer = setInterval(tick, intervaloMs());
    }

    function pausar() {
        estado.corriendo = false;
        document.getElementById('boton-play').textContent = 'Reproducir';
        clearInterval(estado.timer);
        estado.timer = null;
    }

    function reiniciar() {
        pausar();
        estado.t = 0;
        actualizar();
    }

    function actualizarBotonCs() {
        const boton = document.getElementById('boton-cs');
        boton.textContent = 'Cambio de contexto: ' +
            (estado.variante === 'con_cs' ? 'ON' : 'OFF');
        boton.setAttribute('aria-pressed', estado.variante === 'con_cs' ? 'true' : 'false');
    }

    function cambiarVariante(clave) {
        estado.variante = clave;
        document.getElementById('vista-sin-cs').style.display =
            clave === 'sin_cs' ? '' : 'none';
        document.getElementById('vista-con-cs').style.display =
            clave === 'con_cs' ? '' : 'none';
        actualizarBotonCs();
        reiniciar();
    }

    // ------------------------------------------------------------------
    //  Round Robin con quantum modificable
    // ------------------------------------------------------------------
    function escaparHtml(texto) {
        return String(texto)
            .replace(/&/g, '&amp;')
            .replace(/</g, '&lt;')
            .replace(/>/g, '&gt;');
    }

    function redondearNumero(numero, decimales) {
        // Reproduce el redondeo de Python (mitad al par) para no desviarse
        // en los promedios mostrados por el reporte.
        const factor = Math.pow(10, decimales);
        const escalado = Number(numero) * factor;
        const piso = Math.floor(escalado);
        const diferencia = escalado - piso;
        let resultado;
        if (Math.abs(diferencia - 0.5) < 1e-9) {
            resultado = (piso % 2 === 0) ? piso : piso + 1;
        } else {
            resultado = Math.round(escalado);
        }
        return resultado / factor;
    }

    function redondear(numero) {
        return String(redondearNumero(numero, 2));
    }

    function tablaMetricasHtml(filas, resumen) {
        let cuerpo = '';
        filas.forEach(function (f) {
            cuerpo += '<tr>' +
                '<td>' + escaparHtml(f.id) + '</td>' +
                '<td>' + f.t_llegada + '</td>' +
                '<td>' + f.duracion + '</td>' +
                '<td>' + f.tf + '</td>' +
                '<td>' + f.tr + '</td>' +
                '<td>' + f.te + '</td>' +
                '</tr>';
        });
        const pie = '<tfoot><tr>' +
            '<td>PROMEDIO</td><td></td>' +
            '<td>' + redondear(resumen.rafaga_total) + '</td>' +
            '<td>' + redondear(resumen.tf_prom) + '</td>' +
            '<td>' + redondear(resumen.tr_prom) + '</td>' +
            '<td>' + redondear(resumen.te_prom) + '</td>' +
            '</tr></tfoot>';
        return '<table class="tabla"><thead><tr>' +
            '<th>Proceso</th><th>T. Llegada</th><th>Ráfaga</th>' +
            '<th>T. Fin (TF)</th><th>Retorno (TR)</th><th>Espera (TE)</th>' +
            '</tr></thead><tbody>' + cuerpo + '</tbody>' + pie + '</table>';
    }

    function tablaComparativaHtml(metas, conCs) {
        let mejorTe = Infinity;
        metas.forEach(function (m) { mejorTe = Math.min(mejorTe, m.te_prom); });
        let indiceMejor = -1;
        metas.forEach(function (m, i) {
            if (indiceMejor === -1 && m.te_prom === mejorTe) { indiceMejor = i; }
        });

        const encabezados = ['Política', 'Espera prom.', 'Retorno prom.', 'TF prom.',
                             'Peor espera', 'Franjas'];
        if (conCs) { encabezados.push('Cambios'); }
        encabezados.push('Duración total');

        let cuerpo = '';
        metas.forEach(function (m, i) {
            const celdas = [
                m.nombre,
                redondearNumero(m.te_prom, 2).toFixed(2),
                redondearNumero(m.tr_prom, 2).toFixed(2),
                redondearNumero(m.tf_prom, 2).toFixed(2),
                m.te_max,
                m.franjas,
            ];
            if (conCs) { celdas.push(m.cambios); }
            celdas.push(m.tiempo_total);

            cuerpo += '<tr>';
            celdas.forEach(function (celda, posicion) {
                const clase = (i === indiceMejor && posicion === 1) ? ' class="mejor"' : '';
                cuerpo += '<td' + clase + '>' + escaparHtml(String(celda)) + '</td>';
            });
            cuerpo += '</tr>';
        });

        return '<table class="tabla"><thead><tr>' +
            encabezados.map(function (h) {
                return '<th>' + escaparHtml(h) + '</th>';
            }).join('') +
            '</tr></thead><tbody>' + cuerpo + '</tbody></table>';
    }

    function recalcularRoundRobin(quantum) {
        if (!DATOS.procesos || !DATOS.procesos.length) { return; }

        const q = Math.max(1, Math.floor(Number(quantum) || 1));
        const cs = Number(DATOS.tiempo_contexto) || 0;
        const indiceRR = 3;

        const resultado = MotorCPU.simularRoundRobin(DATOS.procesos, q);
        const desplazado = MotorCPU.desplazar(resultado.bloques, cs);
        const filasSin = resultado.filas;
        const filasCon = MotorCPU.filasDesdeBloques(desplazado.bloques, DATOS.procesos);
        const resumenSin = MotorCPU.resumenDesdeFilas(filasSin, DATOS.procesos);
        const resumenCon = MotorCPU.resumenDesdeFilas(filasCon, DATOS.procesos);

        const sin = DATOS.sin_cs.graficos[indiceRR];
        sin.bloques = resultado.bloques.map(function (b) {
            return { id: b.id, inicio: b.inicio, fin: b.fin };
        });
        sin.bloques_cs = [];
        sin.tiempo_total = resultado.tiempo_total;
        sin.info = resultado.filas.map(function (f) {
            return { id: f.id, llegada: f.t_llegada, tf: f.tf };
        });

        const con = DATOS.con_cs.graficos[indiceRR];
        con.bloques = desplazado.bloques.map(function (b) {
            return { id: b.id, inicio: b.inicio, fin: b.fin };
        });
        con.bloques_cs = desplazado.franjas.map(function (b) {
            return { inicio: b.inicio, fin: b.fin };
        });
        con.tiempo_total = MotorCPU.tiempoTotal(desplazado.bloques);
        con.info = filasCon.map(function (f) {
            return { id: f.id, llegada: f.t_llegada, tf: f.tf };
        });

        Object.assign(DATOS.meta.sin_cs[indiceRR], {
            nombre: resultado.nombre,
            te_prom: resumenSin.te_prom,
            tr_prom: resumenSin.tr_prom,
            tf_prom: resumenSin.tf_prom,
            te_max: resumenSin.te_max,
            rafaga_total: resumenSin.rafaga_total,
            franjas: resultado.bloques.length,
            cambios: 0,
            tiempo_total: resultado.tiempo_total,
            filas: filasSin,
        });
        Object.assign(DATOS.meta.con_cs[indiceRR], {
            nombre: resultado.nombre,
            te_prom: resumenCon.te_prom,
            tr_prom: resumenCon.tr_prom,
            tf_prom: resumenCon.tf_prom,
            te_max: resumenCon.te_max,
            rafaga_total: resumenCon.rafaga_total,
            franjas: desplazado.bloques.length,
            cambios: desplazado.franjas.length,
            tiempo_total: con.tiempo_total,
            filas: filasCon,
        });

        ['sin-cs', 'con-cs'].forEach(function (clave) {
            const titulo = document.getElementById('nombre-' + clave + '-' + indiceRR);
            if (titulo) { titulo.textContent = resultado.nombre; }
        });

        const tablaSin = document.getElementById('tabla-sin-cs-' + indiceRR);
        const tablaCon = document.getElementById('tabla-con-cs-' + indiceRR);
        if (tablaSin) { tablaSin.innerHTML = tablaMetricasHtml(filasSin, resumenSin); }
        if (tablaCon) { tablaCon.innerHTML = tablaMetricasHtml(filasCon, resumenCon); }

        const compSin = document.getElementById('comparativa-sin-cs');
        const compCon = document.getElementById('comparativa-con-cs');
        if (compSin) { compSin.innerHTML = tablaComparativaHtml(DATOS.meta.sin_cs, false); }
        if (compCon) { compCon.innerHTML = tablaComparativaHtml(DATOS.meta.con_cs, true); }

        dibujarMarco(sin);
        dibujarMarco(con);

        if (estado.t > maxTiempo()) { estado.t = maxTiempo(); }
        actualizar();
    }

    function aplicarQuantum() {
        const entrada = document.getElementById('quantum');
        if (!entrada) { return; }
        const q = Math.max(1, Math.floor(Number(entrada.value) || 1));
        entrada.value = q;
        recalcularRoundRobin(q);
    }

    const globo = document.createElement('div');
    globo.className = 'globo';
    document.body.appendChild(globo);

    document.addEventListener('mousemove', function (evento) {
        const barra = evento.target.closest('rect.barra, rect.barra-cs');
        if (!barra || barra.style.opacity === '0') { globo.style.opacity = '0'; return; }
        const inicio = barra.getAttribute('data-inicio');
        const fin = barra.getAttribute('data-fin');
        if (barra.classList.contains('barra-cs')) {
            globo.innerHTML = '<b>Cambio de contexto</b> &nbsp;t ' + inicio + ' → ' + fin +
                              ' &nbsp;(' + (fin - inicio) + ' u)';
        } else {
            globo.innerHTML = '<b>' + barra.getAttribute('data-id') + '</b> &nbsp;t ' +
                              inicio + ' → ' + fin + ' &nbsp;(' + (fin - inicio) + ' u)';
        }
        globo.style.opacity = '1';
        globo.style.left = Math.min(evento.clientX + 14, window.innerWidth - 260) + 'px';
        globo.style.top = (evento.clientY + 16) + 'px';
    });

    document.getElementById('boton-cs').addEventListener('click', function () {
        cambiarVariante(estado.variante === 'sin_cs' ? 'con_cs' : 'sin_cs');
    });
    document.getElementById('boton-play').addEventListener('click', function () {
        if (estado.corriendo) { pausar(); } else { reproducir(); }
    });
    document.getElementById('boton-reset').addEventListener('click', reiniciar);
    document.getElementById('velocidad').addEventListener('change', function () {
        if (estado.corriendo) {
            clearInterval(estado.timer);
            estado.timer = setInterval(tick, intervaloMs());
        }
    });

    const entradaQuantum = document.getElementById('quantum');
    if (entradaQuantum) {
        entradaQuantum.addEventListener('change', aplicarQuantum);
        entradaQuantum.addEventListener('keydown', function (evento) {
            if (evento.key === 'Enter') { aplicarQuantum(); }
        });
    }

    DATOS.sin_cs.graficos.forEach(dibujarMarco);
    DATOS.con_cs.graficos.forEach(dibujarMarco);
    document.getElementById('vista-con-cs').style.display = 'none';
    estado.variante = 'sin_cs';
    actualizarBotonCs();
    reiniciar();
})();
"""

SCRIPT_CPU = MOTOR_CPU + "\n" + UI_CPU
