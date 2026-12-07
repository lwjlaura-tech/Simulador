"""Motor de Round Robin en JavaScript puro (sin DOM).

Permite cambiar el quantum desde el propio reporte y recalcular el Gantt, las
métricas y la comparativa sin volver a ejecutar Python.
"""

MOTOR_CPU = r"""
const MotorCPU = (function () {
    "use strict";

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

    function simularRoundRobin(procesos, quantum) {
        const q = Math.max(1, Math.floor(Number(quantum) || 1));
        const copias = procesos.map(function (p) {
            return {
                id: String(p.id),
                t_llegada: Number(p.t_llegada),
                duracion: Number(p.duracion),
                tamano: Number(p.tamano || 0),
                prioridad: Number(p.prioridad || 0),
                restante: Number(p.duracion),
                tf: null
            };
        });

        const sinLlegar = copias.slice().sort(function (a, b) {
            return (a.t_llegada - b.t_llegada) || compararPorId(a, b);
        });

        const cola = [];
        const bloques = [];
        let tiempo = 0;
        let completados = 0;

        while (completados < copias.length) {
            while (sinLlegar.length && sinLlegar[0].t_llegada <= tiempo) {
                cola.push(sinLlegar.shift());
            }

            if (!cola.length) {
                if (!sinLlegar.length) { break; }
                tiempo = sinLlegar[0].t_llegada;
                continue;
            }

            const proceso = cola.shift();
            const inicio = tiempo;
            const ejecucion = Math.min(q, proceso.restante);
            const fin = inicio + ejecucion;

            bloques.push({ id: proceso.id, inicio: inicio, fin: fin });
            proceso.restante -= ejecucion;
            tiempo = fin;

            while (sinLlegar.length && sinLlegar[0].t_llegada <= tiempo) {
                cola.push(sinLlegar.shift());
            }

            if (proceso.restante > 0) {
                cola.push(proceso);
            } else {
                proceso.tf = tiempo;
                completados += 1;
            }
        }

        const filas = copias.slice().sort(compararPorId).map(function (p) {
            const tf = p.tf;
            const tr = tf - p.t_llegada;
            const te = tr - p.duracion;
            return {
                id: p.id,
                t_llegada: p.t_llegada,
                duracion: p.duracion,
                tf: tf,
                tr: tr,
                te: te
            };
        });

        return {
            nombre: "Round Robin (q=" + q + ")",
            quantum: q,
            bloques: bloques,
            filas: filas,
            resumen: resumenDesdeFilas(filas, copias),
            tiempo_total: tiempoTotal(bloques)
        };
    }

    function desplazar(bloques, cs) {
        if (!(cs > 0)) {
            return {
                bloques: bloques.map(function (b) {
                    return { id: b.id, inicio: b.inicio, fin: b.fin };
                }),
                franjas: []
            };
        }

        let desplazamiento = 0;
        let anterior = null;
        const salida = [];
        const franjas = [];

        for (let i = 0; i < bloques.length; i += 1) {
            const bloque = bloques[i];
            if (anterior !== null && bloque.id !== anterior) {
                const inicioCs = bloque.inicio + desplazamiento;
                franjas.push({ inicio: inicioCs, fin: inicioCs + cs });
                desplazamiento += cs;
            }
            salida.push({
                id: bloque.id,
                inicio: bloque.inicio + desplazamiento,
                fin: bloque.fin + desplazamiento
            });
            anterior = bloque.id;
        }

        return { bloques: salida, franjas: franjas };
    }

    function tiempoTotal(bloques) {
        let total = 0;
        for (let i = 0; i < bloques.length; i += 1) {
            total = Math.max(total, bloques[i].fin);
        }
        return total;
    }

    function filasDesdeBloques(bloques, procesos) {
        const tfPorId = {};
        for (let i = 0; i < bloques.length; i += 1) {
            tfPorId[bloques[i].id] = bloques[i].fin;
        }

        return procesos.slice().sort(compararPorId).map(function (p) {
            const tf = tfPorId[p.id];
            const tr = tf - p.t_llegada;
            const te = tr - p.duracion;
            return {
                id: String(p.id),
                t_llegada: p.t_llegada,
                duracion: p.duracion,
                tf: tf,
                tr: tr,
                te: te
            };
        });
    }

    function resumenDesdeFilas(filas, procesos) {
        const cantidad = filas.length || 1;
        let sumaRafaga = 0;
        for (let i = 0; i < procesos.length; i += 1) {
            sumaRafaga += procesos[i].duracion;
        }

        let sumaTf = 0;
        let sumaTr = 0;
        let sumaTe = 0;
        let maxTf = 0;
        let maxTe = 0;
        for (let i = 0; i < filas.length; i += 1) {
            const fila = filas[i];
            sumaTf += fila.tf;
            sumaTr += fila.tr;
            sumaTe += fila.te;
            maxTf = Math.max(maxTf, fila.tf);
            maxTe = Math.max(maxTe, fila.te);
        }

        return {
            cantidad: filas.length,
            rafaga_total: sumaRafaga / cantidad,
            tf_prom: sumaTf / cantidad,
            tr_prom: sumaTr / cantidad,
            te_prom: sumaTe / cantidad,
            tf_max: maxTf,
            te_max: maxTe
        };
    }

    return {
        simularRoundRobin: simularRoundRobin,
        desplazar: desplazar,
        tiempoTotal: tiempoTotal,
        filasDesdeBloques: filasDesdeBloques,
        resumenDesdeFilas: resumenDesdeFilas,
        claveDeOrden: claveDeOrden,
        compararClaves: compararClaves
    };
})();

if (typeof module !== "undefined") {
    module.exports = MotorCPU;
}
"""
