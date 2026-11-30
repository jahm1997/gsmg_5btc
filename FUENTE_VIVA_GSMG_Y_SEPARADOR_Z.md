# La fuente viva de gsmg.io, la verificación de la sopa y el separador `z`

**Fecha:** 2026-11-10 · Fui a la fuente original en vivo y comparé byte a byte contra tus archivos.

---

## 1. gsmg.io sigue en pie, y la sopa está ahí

`https://gsmg.io/89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32` responde. Es la página **SalPhaseIon / Cosmic Duality**: dos `<textarea>`, sin comentarios HTML, sin formularios, sin scripts.

*Corrección a lo que dije ayer:* el `theseedisplanted.html` de 856 bytes que tienes en local **no es la página de la sopa** — es otra página del puzzle. Por eso parecía que la sopa había entrado "transcrita de ninguna parte". La sopa vive en esa URL con hash.

---

## 2. Tu transcripción es PERFECTA — Frente C cerrado

| Dato | Local | En vivo | Resultado |
|---|---|---|---|
| Bloque 1 de la sopa (`dbbi`+`abba1`+`faed`) | 765 chars | 765 chars | **IDÉNTICOS** |
| `ct_cosmic.txt` | 1792 chars, sha `92f9dddf…04c5` | sha `92f9dddf…04c5` | **IDÉNTICOS** |
| `ct_salphaseion.txt` | 128 chars | 128 chars | **IDÉNTICOS** |

**No hay ningún carácter mal.** `salph_inner` es abrible en principio: el problema es la contraseña, no el dato. Esa duda queda eliminada para siempre.

Y de paso, los límites de bloque quedan confirmados por el propio autor: el primer bloque mide exactamente **765 = 91 + 104 + 570**, o sea `dbbi` + `abba1` + `faed`, tal como los tenías partidos.

> Aviso: ese **765 es simplemente la longitud del bloque 1**. La "factorización sagrada 765 = 45 × 17" de `formula_18` está celebrando el tamaño de un contenedor.

---

## 3. El separador del autor es la letra `z` (ya conocido — corregido)

> **Corrección 2026-11-10, tras triple validación.** En la primera versión de este informe presenté esto como hallazgo nuevo y afirmé que "nunca se probó `z` como separador". **Era falso.** Validado por tres vías:
> 1. El walkthrough público (`gsmg_repo/README.md`, clon limpio de `github.com/puzzlehunt/gsmgio-5btc-puzzle`, `git status` vacío) ya dice que `z` "seems to be a separator for various segments".
> 2. Tu **Exp 134** (`experimento_134_hash_sopa.py:39`) ya reconstruye la sopa como `dbbi+abba1+faed+"z"+SEG1+"z"+SEG2+"z"+FRASE`.
> 3. Tu **Exp 19** (`experimento_19_puente_64_fefefe_salph.py:8-19, 260-263`) ya identificó la `z` en la posición 64 que corta `salph_inner` en 64+64 e inserta `enter`, y hasta probó la hipótesis de que ese carácter fuera alterado.
>
> Lo que sí aporté es la **verificación contra la fuente viva**, no la estructura.

Partiendo por la letra **`z`** — la única fuera del alfabeto `a..i` + `o` del autor — salen dos segmentaciones, ambas aritméticamente correctas:

```
solo la línea de la sopa (895)  : [765: dbbi+abba1+faed] z [63: agda] z [29: cfob] z [35: frase]
sopa + base64 + sufijo (1075)   : [765] z [63] z [29] z [98 = 35 + H1 sin su z] z [116 = abba2 + H2 + sufijo]
```

El quinto bloque aparece solo al concatenar, porque la cuarta `z` es el último carácter de H1.

---

## 4. La anatomía exacta de `salph_inner`, tal como el autor la escribió

La parte final de la sopa, literal:

```
shabefourfirsthintisyourlastcommand
U2FsdGVkX186tYU0hVJBXXUnBUO7C0+X4KUWnWkCvoZSxbRD3wNsGWVHefvdrd9z   ← H1, 64 chars
abbaabababbabbbaabbbabaaabbaabababbbaaba                           ← abba2 = "enter"
QvX0t8v3jPB4okpspxebRi6sE1BMl5HI8Rku+KejUqTvdWOX6nQjSpepXwGuN/jJ   ← H2, 64 chars
shabefanstoo
```

Tres cosas que esto fija con certeza (las tres ya estaban en tu Exp 19 y en el walkthrough público; aquí quedan **confirmadas contra la fuente viva**):

1. **El base64 son 128 caracteres partidos exactamente por la mitad: 64 | 64.** *Half and Better Half*, no como metáfora sino como estructura física del archivo.
2. **El carácter 64 es precisamente la `z`**: el autor colocó su separador de modo que fuera *al mismo tiempo* un carácter válido del base64. Por eso `H1 + H2` reconstruye el cifrado exacto (lo verifiqué: coincide con tu `ct_salphaseion.txt`).
3. **`enter` no es una etiqueta suelta: está físicamente insertado en el punto de corte.** El autor está diciendo que lo que se parte ahí se une con un salto de línea.

Y el envoltorio es una instrucción en dos mitades: `shabef` + *"our first hint is your last command"* … `shabef` + *"ans too"* (la respuesta también).

---

## 5. Qué probé con todo esto, y qué dio

Bajo la ley validada (`hex(sha256(x))` + `-md sha256`, más las variantes crudas y de doble hash), contra `salph_inner`, `p32_trailing`, `urlblob` y `cosmic`:

| Batería | Descifrados | Hits |
|---|---|---|
| Receta cósmica de 4 huecos (13 × 2 × 6 × 5 valores × separadores) | 37.456 | 0 |
| Capa del conejo 70×70 (110 candidatos) | 1.760 | 0 |
| `yellowblueprimes` derivado (72 composiciones) | 1.152 | 0 |
| "Nuestro primer hint" + separador `z` + `enter` como `\n` | 7.872 | 0 |

---

## 6. El problema real de la regla de composición — dicho sin rodeos

**No existe oráculo para `yellowblueprimes` solo.** El único candado que lo contiene es `ct_cosmic`, y ahí también va `yinyang`, que sigue dentro de `salph_inner`. Así que cualquier regla de composición que yo proponga **no se puede falsar hoy**: si falla, no sabes si falló la regla o el ingrediente que falta.

Lo honesto es decirte cuál es la regla **mejor fundada** y por qué, sin venderla como probada:

> **La gramática del autor es descriptiva y ordenada.** `matrixsumlist` = "la lista de sumas de la matriz", y su valor resultó ser las sumas de filas y luego las de columnas, **concatenadas sin separador** (verificado contra los píxeles). Por la misma gramática, `yellowblueprimes` = "los primos amarillos y los primos azules", **en ese orden, concatenados sin separador**:
>
> `11232947616773798923571317193137414353597183`
>
> (amarillos 11,23,29,47,61,67,73,79,89 ‖ azules 2,3,5,7,13,17,19,31,37,41,43,53,59,71,83)

Es la única candidata con apoyo estructural real — el precedente de `matrixsumlist`. Las demás (sumas `479484`, el bitstring, `2476`) no tienen precedente en el puzzle.

---

## 7. Lo próximo, ordenado por lo que de verdad desbloquea

1. **`salph_inner` es ahora el único cuello de botella, y está limpio.** Dato verificado contra la fuente, formato conocido, ley conocida. Falta la contraseña.
2. ~~El candidato con más peso para "our first hint" es `gsmg.io/theseedisplanted`.~~ **Superado** (ver `PRIMER_HINT_REAL_Y_DOS_CORRECCIONES.md`): el log del autor fija el primer hint en el **mensaje #225 del 2019-04-22**, el sha256 de la contraseña de Fase 1, con la orden #226 *"just try hit your options against that hash"*. Validado por tres vías (etiqueta "first hint ever" en el log, sha256 recalculado, contexto #226/#257). La frase del envoltorio describe el método, no un ingrediente. Barrido: 21.320 descifrados, 0 hits (el núcleo ya lo había probado el Exp 132).
3. **Recuperar de archive.org la página completa de `gsmg.io/puzzle`** — la "primera pieza" que según el poema tiene más de una puerta. Ruta en `RUTA_ARCHIVE_ORG.md`.
