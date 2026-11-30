# Volcado exacto del texto plano de `ct_phase32.txt`

Descifrado con `pw = hex(sha256("jacquefresco...uncertaintyprinciple"))`, `-md sha256`.
Cifrado 2.432 B (152 bloques) -> **texto plano 2.422 B**, padding PKCS#7 = 10.

## Las 3 macro-zonas

| Offset | Long | Clase | Que es |
|---|---|---|---|
| `0..447` | 447 B | 100%% imprimible | charla del Arquitecto + "One for one, four for one" |
| `447..1986` | 1539 B | 974 B no imprimibles + 565 imprimibles intercalados | bloque Beaufort (el monologo cifrado) |
| `1986..2422` | 436 B | 100%% imprimible | 149 digitos + acertijo + `ct_p32_trailing` |

> AVISO: la zona B **no** es un tramo continuo de bytes altos. Lleva 9 simbolos
> imprimibles repartidos dentro, asi que cortar por clase de byte la fragmenta en
> tramos cortos y produce una tabla enganosa. Las fronteras 447 y 1986 son las exactas.

## ZONA A - antes del bloque Beaufort - bytes `0..447` (447 B)

### Texto tal cual

```
I've been waiting for you. You have many questions, and although the process has altered your consciousness, you remain irrevocably human. Ergo, some of my answers you will understand, and some of them you will not. Concordantly, while your first question may be the most pertinent, you may or may not realize it is also irrelevant.

... am I here? Wake up, you... I've designed you a beautiful strategic position. One for one, four for one.


```

### `repr()` exacto - aqui se ven los `\r\n`, los dobles saltos y los espacios finales

```
   0  b"I've been waiting for you. You have many questions, and although"
  64  b' the process has altered your consciousness, you remain irrevoca'
 128  b'bly human. Ergo, some of my answers you will understand, and som'
 192  b'e of them you will not. Concordantly, while your first question '
 256  b'may be the most pertinent, you may or may not realize it is also'
 320  b" irrelevant.\r\n\r\n... am I here? Wake up, you... I've designed you"
 384  b' a beautiful strategic position. One for one, four for one.\r\n\r\n'
```

## ZONA B - el bloque Beaufort - bytes `447..1986` (1539 B)

- **1539 bytes, 26 simbolos distintos.**
- 17 bytes altos: `c0 c1 c2 c3 c5 c7 c8 c9 ca cb cc cd ce cf d1 f6 f8`
- 9 imprimibles intercalados: `%` `,` `/` `:` `>` `?` `[` `_` ```
- Es el monologo del Arquitecto cifrado. `architect_full_monologue.txt` mide 1539 chars
  con 26 simbolos: es la decodificacion de esta zona.
- **Primeros 16 bytes:** `b'\xce\xc8,\xce\xf8%_\xc1\xf8\xf8\xc7%\xcd\xcf/\xc7'`
- **Ultimos 16 bytes:** `b'\xc1/\xcf\xc1%,\xcb%\xc7\xc9%\xcf\xd1\xc5\xd1\xf6'`

## ZONA C - entre el Beaufort y el ct_p32_trailing - bytes `1986..2422` (436 B)

### Texto tal cual

```


15165943121972409169171213758951813141543131412428154191312181219433121171617137149110916631213131281491109166131412199114371612126021664313711154112

Raising the stakes without extra chances of winning. A fubcd-king & oracle-queen, thingky mvps, on a sad board but as wide as the first one seen.

U2FsdGVkX1+0Wl49gnWTyiimluu7V3+vl7st0gUt9sWDzNLxDmlPMsDSiuW2a46z
gKlIi8aaqY5gpJPPEzW1n9n3/26qs4zstWtPKF8Zs/BTNN4IiEh4qu18mdC0NAv4
```

### `repr()` exacto - aqui se ven los `\r\n`, los dobles saltos y los espacios finales

```
1986  b'\r\n\r\n151659431219724091691712137589518131415431314124281541913121'
2050  b'8121943312117161713714911091663121313128149110916613141219911437'
2114  b'1612126021664313711154112\r\n\r\nRaising the stakes without extra ch'
2178  b'ances of winning. A fubcd-king & oracle-queen, thingky mvps, on '
2242  b'a sad board but as wide as the first one seen.\r\n\r\nU2FsdGVkX1+0Wl'
2306  b'49gnWTyiimluu7V3+vl7st0gUt9sWDzNLxDmlPMsDSiuW2a46z\r\ngKlIi8aaqY5g'
2370  b'pJPPEzW1n9n3/26qs4zstWtPKF8Zs/BTNN4IiEh4qu18mdC0NAv4'
```

## Desglose de la ZONA C, elemento por elemento

| Offset absoluto | Long | Contenido |
|---|---|---|
| `1986..1990` | 4 B | saltos de linea iniciales: `'\r\n\r\n'` |
| `1990..2139` | 149 B | **los 149 digitos** (`VIC_DIGITS`) |
| `2139..2143` | 4 B | separador: `'\r\n\r\n'` |
| `2143..2288` | 145 B | **el acertijo**: `'Raising the stakes without extra chances of winning. A fubcd-king & oracle-queen, thingky mvps, on a sad board but as wide as the first one seen.'` |
| `2288..2292` | 4 B | separador: `'\r\n\r\n'` |
| `2292..2422` | 130 B | **ct_p32_trailing completo** (130 chars con sus saltos) |

### Verificaciones

- `ct_p32_trailing` embebido == el fichero del repo: **True** (96/96 bytes iguales)
- Digitos extraidos: **149**. Su decode por el tablero del autor da **91 letras** (`M91`).
- Final de linea dentro del payload: **CRLF** (`\r\n`), no LF.
- Suma de las 3 macro-zonas: 447 + 1539 + 436 = **2422** = el plano completo.
