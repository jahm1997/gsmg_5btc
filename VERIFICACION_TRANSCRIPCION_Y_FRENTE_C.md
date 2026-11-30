# Verificación de transcripción byte a byte — Frente C cerrado

**Fecha:** 2026-11-10

## Lo que se hizo

Siguiendo el Frente C de `AUDITORIA_SALPH_INNER_2026-11-10.md`, se re-derivó el blob de
`salph_inner` directamente desde el servidor en vivo (`gsmg.io/89727c598b9cd1...`), leyendo el
textarea HTML sin pasar por ninguna transcripción manual, y se comparó byte a byte contra
`ct_salphaseion.txt` local.

## Resultado

**IDÉNTICOS.** El blob base64 reconstruido desde la fuente en vivo (línea 1 + línea 2, uniendo
el punto donde se inserta la palabra binaria `enter`) es carácter por carácter igual al archivo
local:

```
U2FsdGVkX186tYU0hVJBXXUnBUO7C0+X4KUWnWkCvoZSxbRD3wNsGWVHefvdrd9zQvX0t8v3jPB4okpspxebRi6sE1BMl5HI8Rku+KejUqTvdWOX6nQjSpepXwGuN/jJ
```

Salt `3ab585348552415d`, 80 bytes de ciphertext tras `Salted__`+salt. Confirmado también que la
palabra binaria entre las dos líneas (`abbaabababbabbbaabbbabaaabbaabababbbaaba`, 40 bits con
a=0/b=1) decodifica exactamente a `enter`.

**Conclusión: la hipótesis de error de transcripción queda falsada.** El problema no es un
carácter mal copiado — la transcripción es perfecta.

## El reensamblaje por color de los 8 nombres de archivo

También se probó la otra mitad del Frente C: leer los fragmentos de texto de los 8 nombres de
imagen de `theseedisplanted.html` agrupados por color (azul / rojo), en vez de por el
emparejamiento de candados que ya conocíamos.

- **Azul:** ca, dig_i, lock_lo
- **Rojo:** crypto_gic, n_you, open_lock_n_ing, t

Resultado: produce las mismas piezas que ya forman WARNING/LOGIC/CAN YOU/DIG IT. No aparece una
frase nueva. Se confirmó también que el HTML servido en vivo hoy es byte-idéntico al que ya
teníamos documentado (mismo comentario, mismas 8 imágenes, mismo formulario oculto).

**El Frente C, tal como estaba planteado en la auditoría, queda agotado — sin resultado nuevo.**

## Lo que de verdad sigue sin tocar, según la propia auditoría

Del documento `AUDITORIA_SALPH_INNER_2026-11-10.md`, Frente B, queda pendiente de ejecutar
(no solo de mencionar):

> "rehacer `faed` **sin** modelo de lenguaje, solo con restricciones duras (prefijo libre del
> straddling board, frecuencias, longitudes). Y probar explícitamente la hipótesis contraria:
> que `faed` **no** sea texto, sino datos (una máscara, una lista de índices, un flujo de bytes)."

Esto no se ha ejecutado todavía en esta sesión.
