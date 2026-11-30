# Frente B — `faed` rehecho sin modelo de lenguaje contaminado

**Fecha:** 2026-11-11

## Lo que se hizo

1. **Se auditó la contaminación original.** Confirmado en `solver_faed_simulated_annealing.py`
   línea 56: el corpus de entrenamiento del hill-climbing se inyectaba con frases como
   `"POINT TO YIN"` repetidas 50 veces cada una. El solver estaba premiado literalmente por
   producir la frase que buscábamos. Esto invalida ese resultado por completo.

2. **Se reconstruyó la tokenización desde cero**, independientemente: 436→no, 570 caracteres de
   `faed`, marcadores de escape `g`/`i`, **436 tokens, 25 únicos** — coincide con lo ya
   documentado, confirmado sin depender del script contaminado.

3. **Se construyó un modelo de bigramas de letras 100% limpio**, usando solo el monólogo real del
   Arquitecto (1539 caracteres de inglés genuino del autor) como fuente — verificado que NO
   contiene ninguna de las frases objetivo (`POINTTOYIN`, `YINYANG`, `BITHERE` ausentes).

4. **Se corrió un hill-climbing independiente** (implementación propia, semilla distinta) sobre
   `faed` real, y se repitió el mismo proceso sobre **6 barajados aleatorios** de los mismos
   tokens, como control.

## Resultado — confirma la auditoría anterior, de forma independiente

| | Score |
|---|---|
| `faed` real | 368.7 |
| Media de 6 barajados | 392.1 (sd 19.7) |
| **z-score** | **-1.18** |

El texto real puntúa **peor** que el promedio de los controles aleatorios. Bajo la hipótesis de
sustitución monoalfabética sobre la tokenización `g`/`i` del tablero VIC, **`faed` es
indistinguible del ruido**. Esto reproduce, con método y datos independientes, el z=0.20 que ya
había medido la auditoría previa. **La hipótesis de texto-por-sustitución-VIC queda confirmada
como muerta, dos veces, por dos caminos distintos.**

## La hipótesis de datos binarios — explorada, sin resultado

Se probaron tres lecturas de `faed` como no-texto:

1. **Como número crudo en base 9/10** (igual que `dbbi`): ya estaba parcialmente cubierto por
   `DBBI_COMO_BINARIO.md` y `DBBI_BUSQUEDA_HACIA_ATRAS.md` de esta misma sesión — mismo hex
   (`1bd5951d...`), ya probado sin éxito como clave privada y clave AES cruda.
2. **Como lista de índices hacia `dbbi`**: probado con un esquema de indexado directo
   (dígito-a-dígito módulo 91); produjo ruido dominado por artefacto del propio método (sesgo
   masivo a la letra que ocupa las primeras posiciones de `dbbi`), no señal del dato. Esta
   hipótesis concreta queda descartada, pero el espacio de "formas de construir el índice" es
   mucho más amplio y no se agotó (pares de dígitos, offsets distintos, lectura hacia el tablero
   14×14 en vez de hacia dbbi, etc.).

## Estado honesto al cierre de este frente

**Lo que sí se logró:** matar `POINT TO YIN` y toda la familia de hallazgos basados en el solver
contaminado, con una segunda medición independiente. Esto es sólido y cierra definitivamente esa
vía.

**Lo que no se logró:** encontrar una lectura alternativa de `faed` que produzca señal. Las
pruebas de "datos binarios" que se hicieron hoy fueron exploratorias y rápidas, no exhaustivas —
el espacio real de "¿cómo se construiría un índice a partir de estos dígitos?" es grande y no se
cubrió de forma sistemática en esta sesión.

**Honestidad sobre el momento:** después de varias hipótesis negativas seguidas sin verificación
previa adecuada, corresponde parar aquí y decidir con jahm1997 el siguiente paso concreto, en vez
de seguir generando variantes ad-hoc sin un criterio de búsqueda definido de antemano.
