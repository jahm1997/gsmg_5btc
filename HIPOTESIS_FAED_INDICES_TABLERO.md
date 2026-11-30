# `faed` como índices hacia el tablero 14×14 — probado con rigor, sin señal

**Fecha:** 2026-11-11

## El criterio, definido ANTES de correr nada

Siguiendo la decisión de jahm1997 (faed apunta al tablero, no a dbbi; se lee el bit de color
negro=1/blanco=0, igual que la decodificación ya verificada de la URL), se definieron **tres
formas concretas** de convertir los 570 dígitos de faed (alfabeto 1-9) en índices de celda
(1-196), cada una con justificación propia:

- **Variante A:** agrupar de a 3 dígitos → número de 3 cifras → módulo 196. Natural porque 3
  dígitos cubren el rango 1-196 sin desperdicio.
- **Variante B:** escalado lineal directo del dígito (1-9) al rango completo 1-196.
- **Variante C:** suma acumulativa módulo 196 — cada dígito desplaza la posición anterior.

Para cada variante: convertir los índices resultantes en bits de color, agrupar de 8 en 8,
decodificar como ASCII, y medir el % de caracteres imprimibles.

## Control: 30 barajados aleatorios de los mismos dígitos de faed, por variante

| Variante | faed real | media barajados | sd | z-score |
|---|---|---|---|---|
| A (grupos de 3) | 30.4% | 39.1% | 7.7% | **-1.14** |
| B (escalado directo) | 40.8% | 38.5% | 5.9% | **0.40** |
| C (offset acumulado) | 35.2% | 39.2% | 4.6% | **-0.86** |

## Veredicto

**Ninguna de las tres variantes produce señal.** Los tres z-scores están dentro del rango normal
de ruido (|z| < 1.5). La variante A incluso puntúa peor que sus propios controles aleatorios —el
mismo patrón que ya vimos con la hipótesis de texto-VIC.

**Esto no cierra "faed como índices" en general** — solo estas tres formas concretas de
construirlos. El espacio de posibles esquemas de indexado sigue siendo técnicamente infinito, pero
estas tres eran las más simples y mejor justificadas, y las tres fallan de la misma manera.
