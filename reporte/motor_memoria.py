"""Motor de simulación de memoria en JavaScript puro (sin DOM).

Se usa desde el reporte para recalcular los escenarios cuando el usuario cambia
la configuración visual (memoria total, tamaño del S.O., particiones fijas) o
las políticas. La lógica replica la del paquete `memoria` de Python.
"""

MOTOR_MEMORIA = r"""
const MotorMemoria = (function () {
    "use strict";

    const MODO_FIJO = "fijo";
    const MODO_DINAMICO = "dinamico";
    const LIMITE_TIEMPO = 100000;
    const MAX_INSTANTANEAS = 600;

    function claveDeOrden(id) {
        const texto = String(id);
        const coincidencia = texto.match(/(\d+)\s*$/);
        if (coincidencia) {
            return [0, parseInt(coincidencia[1], 10), texto];
        }
        return [1, 0, texto];
    }

    function compararClaves(a, b) {
        for (let i = 0; i < 3; i += 1) {
            if (a[i] < b[i]) { return -1; }
            if (a[i] > b[i]) { return 1; }
        }
        return 0;
    }

    function compararPorId(a, b) {
        return compararClaves(claveDeOrden(a.id), claveDeOrden(b.id));
    }

    function redondear(valor, decimales) {
        // Reproduce el redondeo de Python (mitad al par) para no desviarse
        // en los promedios mostrados por el reporte.
        const factor = Math.pow(10, decimales);
        const escalado = valor * factor;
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

    function porcentaje(parte, total) {
        if (!total) { return 0; }
        return redondear((parte / total) * 100, 2);
    }

    function clonarProceso(p) {
        return {
            id: String(p.id),
            t_llegada: Number(p.t_llegada),
            duracion: Number(p.duracion),
            tamano: Number(p.tamano),
            prioridad: Number(p.prioridad || 0),
            restante: Number(p.duracion)
        };
    }

    function segmento(base, tamano, tipo, id, tamanoProceso) {
        return {
            base: base,
            tamano: tamano,
            tipo: tipo,
            id: (id === undefined ? null : id),
            tamano_proceso: (tamanoProceso === undefined ? 0 : tamanoProceso)
        };
    }

    function fragmentacionInterna(segmentoMemoria) {
        if (segmentoMemoria.tipo !== "proceso") { return 0; }
        return Math.max(segmentoMemoria.tamano - segmentoMemoria.tamano_proceso, 0);
    }

    function crearSegmentos(configuracion, modo) {
        const total = Number(configuracion.memoria_total);
        const so = Number(configuracion.tamano_so);

        if (!(total > 0)) {
            throw new Error("La memoria total debe ser mayor que 0.");
        }
        if (so < 0) {
            throw new Error("El tamaño del S.O. no puede ser negativo.");
        }
        if (so >= total) {
            throw new Error("El S.O. debe ocupar menos que la memoria total.");
        }

        const segmentos = [];
        let base = 0;
        if (so > 0) {
            segmentos.push(segmento(0, so, "so"));
            base = so;
        }

        if (modo === MODO_FIJO) {
            const tamanos = (configuracion.tamanos_fijos || []).map(Number);
            for (let i = 0; i < tamanos.length; i += 1) {
                const tamano = tamanos[i];
                if (!(tamano > 0)) {
                    throw new Error("Cada partición fija debe ser mayor que 0.");
                }
                if (base + tamano > total) {
                    throw new Error("La suma del S.O. y las particiones fijas supera la memoria total.");
                }
                segmentos.push(segmento(base, tamano, "libre"));
                base += tamano;
            }
            if (base < total) {
                segmentos.push(segmento(base, total - base, "libre"));
            }
        } else {
            segmentos.push(segmento(base, total - base, "libre"));
        }

        return segmentos;
    }

    function huecos(segmentos) {
        return segmentos.filter(function (s) { return s.tipo === "libre"; });
    }

    function elegirHueco(politica, libres, tamano) {
        let elegido = null;
        let i;

        if (politica === "Mejor Ajuste") {
            for (i = 0; i < libres.length; i += 1) {
                const actual = libres[i];
                if (actual.tamano >= tamano &&
                    (elegido === null || actual.tamano < elegido.tamano)) {
                    elegido = actual;
                }
            }
            return elegido;
        }

        if (politica === "Peor Ajuste") {
            for (i = 0; i < libres.length; i += 1) {
                const actual = libres[i];
                if (actual.tamano >= tamano &&
                    (elegido === null || actual.tamano > elegido.tamano)) {
                    elegido = actual;
                }
            }
            return elegido;
        }

        for (i = 0; i < libres.length; i += 1) {
            if (libres[i].tamano >= tamano) { return libres[i]; }
        }
        return null;
    }

    function asignar(segmentos, proceso, politica, modo) {
        if (!(proceso.tamano > 0)) {
            throw new Error("El proceso " + proceso.id +
                " necesita un tamaño mayor que 0 para entrar a memoria.");
        }

        const elegido = elegirHueco(politica, huecos(segmentos), proceso.tamano);
        if (!elegido) { return null; }

        if (modo === MODO_FIJO) {
            elegido.tipo = "proceso";
            elegido.id = proceso.id;
            elegido.tamano_proceso = proceso.tamano;
            return {
                base: elegido.base,
                tamano_particion: elegido.tamano,
                tamano_proceso: proceso.tamano,
                fragmentacion_interna: Math.max(elegido.tamano - proceso.tamano, 0)
            };
        }

        const indice = segmentos.indexOf(elegido);
        const base = elegido.base;
        const tamano = elegido.tamano;

        if (tamano === proceso.tamano) {
            elegido.tipo = "proceso";
            elegido.id = proceso.id;
            elegido.tamano_proceso = proceso.tamano;
        } else {
            segmentos.splice(
                indice,
                1,
                segmento(base, proceso.tamano, "proceso", proceso.id, proceso.tamano),
                segmento(base + proceso.tamano, tamano - proceso.tamano, "libre")
            );
        }

        return {
            base: base,
            tamano_particion: proceso.tamano,
            tamano_proceso: proceso.tamano,
            fragmentacion_interna: 0
        };
    }

    function fusionar(segmentos) {
        const fusionados = [];
        for (let i = 0; i < segmentos.length; i += 1) {
            const actual = segmentos[i];
            const ultimo = fusionados.length ? fusionados[fusionados.length - 1] : null;
            if (ultimo && ultimo.tipo === "libre" && actual.tipo === "libre") {
                ultimo.tamano += actual.tamano;
            } else {
                fusionados.push(actual);
            }
        }
        return fusionados;
    }

    function liberar(segmentos, idProceso, modo) {
        for (let i = 0; i < segmentos.length; i += 1) {
            const actual = segmentos[i];
            if (actual.tipo === "proceso" && actual.id === idProceso) {
                actual.tipo = "libre";
                actual.id = null;
                actual.tamano_proceso = 0;
                if (modo === MODO_DINAMICO) {
                    return fusionar(segmentos);
                }
                return segmentos;
            }
        }
        return segmentos;
    }

    function calcularIndicadores(segmentos, configuracion, modo) {
        const total = Number(configuracion.memoria_total);
        const so = Number(configuracion.tamano_so);

        let ocupadoReal = so;
        let fragInterna = 0;
        for (let i = 0; i < segmentos.length; i += 1) {
            const actual = segmentos[i];
            if (actual.tipo === "proceso") {
                ocupadoReal += actual.tamano_proceso;
                fragInterna += fragmentacionInterna(actual);
            }
        }

        const libreTotal = total - ocupadoReal;
        const libres = huecos(segmentos);
        let totalHuecos = 0;
        let huecoMaximo = 0;
        for (let i = 0; i < libres.length; i += 1) {
            totalHuecos += libres[i].tamano;
            huecoMaximo = Math.max(huecoMaximo, libres[i].tamano);
        }

        // Fragmentación externa (según el enunciado): espacio libre total que
        // queda repartido cuando existen 2 o más huecos en particiones dinámicas.
        let fragExterna = 0;
        if (modo === MODO_DINAMICO && libres.length >= 2) {
            fragExterna = totalHuecos;
        }

        return {
            memoria_total: total,
            tamano_so: so,
            ocupado_real: ocupadoReal,
            ocupado_pct: porcentaje(ocupadoReal, total),
            libre_total: libreTotal,
            libre_pct: porcentaje(libreTotal, total),
            frag_interna: fragInterna,
            frag_interna_pct: porcentaje(fragInterna, total),
            frag_externa: fragExterna,
            frag_externa_pct: porcentaje(fragExterna, total),
            huecos: libres.length,
            hueco_maximo: huecoMaximo
        };
    }

    function ordenarEsperando(politica, esperando) {
        const copia = esperando.slice();
        function comparar(a, b) {
            return compararClaves(claveDeOrden(a.id), claveDeOrden(b.id));
        }

        if (politica === "SJF") {
            copia.sort(function (a, b) {
                return (a.duracion - b.duracion) ||
                       (a.t_llegada - b.t_llegada) || comparar(a, b);
            });
        } else if (politica === "SRTF") {
            copia.sort(function (a, b) {
                return (a.restante - b.restante) ||
                       (a.t_llegada - b.t_llegada) || comparar(a, b);
            });
        } else if (politica === "Prioridad") {
            copia.sort(function (a, b) {
                return (a.prioridad - b.prioridad) ||
                       (a.t_llegada - b.t_llegada) || comparar(a, b);
            });
        } else {
            copia.sort(function (a, b) {
                return (a.t_llegada - b.t_llegada) || comparar(a, b);
            });
        }
        return copia;
    }

    function instantanea(t, segmentos, indicadores, enMemoria, esperando, terminados) {
        return {
            t: t,
            segmentos: segmentos.map(function (s) {
                return {
                    base: s.base,
                    tamano: s.tamano,
                    tipo: s.tipo,
                    id: s.id,
                    tamano_proceso: s.tamano_proceso,
                    frag_interna: fragmentacionInterna(s)
                };
            }),
            indicadores: Object.assign({}, indicadores),
            en_memoria: enMemoria.slice(),
            esperando: esperando.map(function (p) { return p.id; }),
            terminados: terminados.slice()
        };
    }

    function expandir(instantaneas) {
        if (!instantaneas.length) { return instantaneas; }
        const ultimo = instantaneas[instantaneas.length - 1].t;
        if (ultimo > MAX_INSTANTANEAS) { return instantaneas; }

        const salida = [];
        for (let i = 0; i < instantaneas.length; i += 1) {
            salida.push(instantaneas[i]);
            if (i + 1 >= instantaneas.length) { continue; }
            const siguiente = instantaneas[i + 1];
            for (let t = instantaneas[i].t + 1; t < siguiente.t; t += 1) {
                salida.push({
                    t: t,
                    segmentos: instantaneas[i].segmentos.map(function (s) {
                        return Object.assign({}, s);
                    }),
                    indicadores: Object.assign({}, instantaneas[i].indicadores),
                    en_memoria: instantaneas[i].en_memoria.slice(),
                    esperando: instantaneas[i].esperando.slice(),
                    terminados: instantaneas[i].terminados.slice()
                });
            }
        }
        return salida;
    }

    function simular(procesos, configuracion, modo, ajuste, planificacion) {
        const copias = procesos.map(clonarProceso);
        let segmentos = crearSegmentos(configuracion, modo);

        const porLlegar = copias.slice().sort(function (a, b) {
            return (a.t_llegada - b.t_llegada) || compararPorId(a, b);
        });

        const enMemoria = [];
        let esperando = [];
        const terminados = [];
        const metricas = {};

        for (let i = 0; i < copias.length; i += 1) {
            const p = copias[i];
            metricas[p.id] = {
                id: p.id,
                tamano: p.tamano,
                t_llegada: p.t_llegada,
                duracion: p.duracion,
                prioridad: p.prioridad,
                t_inicio: null,
                tf: null,
                tr: null,
                te: null,
                base: null,
                tamano_particion: null,
                frag_interna: 0
            };
        }

        let instantaneas = [];
        let tiempo = 0;

        while (true) {
            // 1. Liberar los procesos que terminan en este instante.
            const terminanAhora = enMemoria.slice();
            for (let i = 0; i < terminanAhora.length; i += 1) {
                const registro = terminanAhora[i];
                if (registro.fin !== tiempo) { continue; }
                segmentos = liberar(segmentos, registro.proceso.id, modo);
                const posicion = enMemoria.indexOf(registro);
                if (posicion >= 0) { enMemoria.splice(posicion, 1); }
                terminados.push(registro.proceso.id);

                const metrica = metricas[registro.proceso.id];
                metrica.tf = tiempo;
                metrica.tr = tiempo - registro.proceso.t_llegada;
                metrica.te = metrica.tr - registro.proceso.duracion;
            }

            // 2. Recibir las llegadas.
            while (porLlegar.length && porLlegar[0].t_llegada <= tiempo) {
                esperando.push(porLlegar.shift());
            }

            // 3. Intentar admitir en memoria según la política de planificación.
            const orden = ordenarEsperando(planificacion, esperando);
            for (let i = 0; i < orden.length; i += 1) {
                const proceso = orden[i];
                let sigueEsperando = false;
                for (let j = 0; j < esperando.length; j += 1) {
                    if (esperando[j].id === proceso.id) { sigueEsperando = true; break; }
                }
                if (!sigueEsperando) { continue; }

                const asignacion = asignar(segmentos, proceso, ajuste, modo);
                if (!asignacion) { continue; }

                enMemoria.push({
                    proceso: proceso,
                    inicio: tiempo,
                    fin: tiempo + proceso.duracion,
                    base: asignacion.base,
                    tamano_particion: asignacion.tamano_particion,
                    fragmentacion_interna: asignacion.fragmentacion_interna
                });

                esperando = esperando.filter(function (p) { return p.id !== proceso.id; });

                const metrica = metricas[proceso.id];
                metrica.t_inicio = tiempo;
                metrica.base = asignacion.base;
                metrica.tamano_particion = asignacion.tamano_particion;
                metrica.frag_interna = asignacion.fragmentacion_interna;
            }

            // 4. Guardar la instantánea del instante.
            const indicadores = calcularIndicadores(segmentos, configuracion, modo);
            indicadores.en_memoria = enMemoria.length;
            indicadores.esperando = esperando.length;
            indicadores.terminados = terminados.length;
            instantaneas.push(instantanea(
                tiempo,
                segmentos,
                indicadores,
                enMemoria.map(function (r) { return r.proceso.id; }),
                esperando,
                terminados
            ));

            if (!enMemoria.length && !esperando.length && !porLlegar.length) {
                break;
            }

            // 5. Saltar al próximo evento (llegada o finalización).
            const proximos = [];
            if (porLlegar.length) { proximos.push(porLlegar[0].t_llegada); }
            if (enMemoria.length) {
                let minimoFin = Infinity;
                for (let i = 0; i < enMemoria.length; i += 1) {
                    minimoFin = Math.min(minimoFin, enMemoria[i].fin);
                }
                proximos.push(minimoFin);
            }
            if (!proximos.length) { break; }

            let siguiente = Math.min.apply(null, proximos);
            if (siguiente <= tiempo) { siguiente = tiempo + 1; }
            tiempo = siguiente;
            if (tiempo > LIMITE_TIEMPO) { break; }
        }

        instantaneas = expandir(instantaneas);

        const completados = [];
        const claves = Object.keys(metricas);
        for (let i = 0; i < claves.length; i += 1) {
            if (metricas[claves[i]].tf !== null) { completados.push(metricas[claves[i]]); }
        }
        const atendidos = completados.length;

        function promedio(clave) {
            if (!atendidos) { return 0; }
            let suma = 0;
            for (let i = 0; i < completados.length; i += 1) {
                suma += completados[i][clave];
            }
            return redondear(suma / atendidos, 2);
        }

        const indicadoresFinales = calcularIndicadores(segmentos, configuracion, modo);
        const resumen = {
            cantidad: copias.length,
            completados: atendidos,
            no_atendidos: copias.length - atendidos,
            tr_prom: promedio("tr"),
            te_prom: promedio("te"),
            tf_prom: promedio("tf"),
            frag_interna_final: indicadoresFinales.frag_interna,
            frag_externa_final: indicadoresFinales.frag_externa,
            modo: modo,
            politica_memoria: ajuste,
            politica_planificacion: planificacion
        };

        return {
            modo: modo,
            politica_memoria: ajuste,
            politica_planificacion: planificacion,
            instantaneas: instantaneas,
            procesos: Object.keys(metricas).map(function (clave) { return metricas[clave]; }),
            resumen: resumen
        };
    }

    return {
        simular: simular,
        calcularIndicadores: calcularIndicadores,
        crearSegmentos: crearSegmentos,
        claveDeOrden: claveDeOrden,
        MODO_FIJO: MODO_FIJO,
        MODO_DINAMICO: MODO_DINAMICO
    };
})();

if (typeof module !== "undefined") {
    module.exports = MotorMemoria;
}
"""
