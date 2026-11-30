# Radiografia comparativa: la gramatica "enunciado -> contrasena" del autor

> Generado por `volcar_fases_resueltas.py` descifrando los candados en vivo.
> Etiquetas: **[MEDIDO]** comprobado por codigo &middot; **[LECTURA]** interpretacion que
> encaja pero no es medicion &middot; **[SIN RESOLVER]** no derivado, y se dice.

## 1. `ct_phase2.txt` &mdash; 648 B de texto plano

Se abrio con `pw = hex(sha256("causality"))`. Su texto es el enunciado que pide las
**5 piezas de `PHASE31_ANS`**.

### Texto integro

```
The ironic 2name of the keymakers trying to protect the current digital powers which are still in severe danger due to the keymaker's way of security by hiding, nearly unprotected, in plain sight. {eps3.4_[in one of the valleys of Phillip]runtime-error.r00., where daughters hit magic keypads} When this fails.. Crypto finally to the latin 3Moon? Tell me, 4How so mate?
# X 2 S H 4 Y 0 Q B 15 #
Q -> extend the name of a hackers' swordless fish, the I and W are below.
B -> ((BV80605001911AP)- (sqrt(-1)))^2
H -> (Answer to only this puzzle but nothing else) * -1
S -> cha' + (vagh * jav)
Ok kid, on the highway, let put it in the worst gear.
```

### `repr()` byte a byte

```
   0  b'The ironic 2name of the keymakers trying to protect the current '
  64  b'digital powers which are still in severe danger due to the keyma'
 128  b"ker's way of security by hiding, nearly unprotected, in plain si"
 192  b'ght. {eps3.4_[in one of the valleys of Phillip]runtime-error.r00'
 256  b'., where daughters hit magic keypads} When this fails.. Crypto f'
 320  b'inally to the latin 3Moon? Tell me, 4How so mate?\r\n# X 2 S H 4 Y'
 384  b" 0 Q B 15 #\r\nQ -> extend the name of a hackers' swordless fish, "
 448  b'the I and W are below.\r\nB -> ((BV80605001911AP)- (sqrt(-1)))^2\r\n'
 512  b'H -> (Answer to only this puzzle but nothing else) * -1\r\nS -> ch'
 576  b"a' + (vagh * jav)\r\nOk kid, on the highway, let put it in the wor"
 640  b'st gear.'
```

### El hallazgo duro sobre este texto

**[MEDIDO] Ninguna de las piezas de `PHASE31_ANS` aparece literalmente en estos 648 B.**
Buscadas y ausentes: `causality`, `Safenet`, `Luna`, `HSM`, `11110`, `0x736B`, `736B6E6162`, `B5KR`, `b - - 0 1`.

Lo que el texto si contiene es el **mecanismo**: una linea-plantilla y cuatro ecuaciones
con letra. Ninguna se resuelve dentro del texto.

- **[MEDIDO] Linea-plantilla** en el offset 371: `# X 2 S H 4 Y 0 Q B 15 #`
  &mdash; digitos sueltos que contiene: `2`, `4`, `0`, `15`
- **[MEDIDO] Ecuaciones con letra:**
  - `Q -> extend the name of a hackers' swordless fish, the I and W are below.`
  - `B -> ((BV80605001911AP)- (sqrt(-1)))^2`
  - `H -> (Answer to only this puzzle but nothing else) * -1`
  - `S -> cha' + (vagh * jav)`

- **[MEDIDO] Marcadores numerados** (un digito pegado a una palabra, la forma en que el
  autor numera sus pistas dentro de la prosa):
  - offset `11`: `2name of the keyma`
  - offset `340`: `3Moon? Tell me`
  - offset `356`: `4How so mate?`

### Correspondencia pieza por pieza

| # | Pieza de `PHASE31_ANS` | De donde sale | Evidencia |
|---|---|---|---|
| 1 | `causality` | Es la respuesta **de la propia Fase 2**, reutilizada como prefijo. El autor acumula: la llave de la fase N+1 empieza por la respuesta de la fase N. | **[MEDIDO]** no esta en el texto; **[LECTURA]** el patron de acumulacion |
| 2 | `Safenet` | Marcador `2name` (offset 11): "the ironic **name of the keymakers** trying to protect the current digital powers&hellip; security by hiding, nearly unprotected, in plain sight". El nombre es de una empresa real de seguridad. | **[MEDIDO]** el marcador `2` existe; **[LECTURA]** el nombre es externo |
| 3 | `Luna` | Marcador `3Moon` (offset 340): "Crypto finally to the latin **3Moon**?". *Luna* es *moon* en latin. | **[MEDIDO]** el marcador `3` existe; **[LECTURA]** la traduccion |
| 4 | `HSM` | Marcador `4How so mate?` (offset 356): las iniciales de la pregunta. | **[MEDIDO]** el marcador `4` existe; **[LECTURA]** las siglas |
| &mdash; | `SafenetLunaHSM` junto | **Los marcadores 2, 3 y 4 salen en la prosa en ese mismo orden** (offsets 11, 340, 356) y los tres juntos nombran un modulo de seguridad hardware que existe de verdad. | **[MEDIDO]** el orden de los tres marcadores |
| &mdash; | *(las ecuaciones `Q,B,H,S`)* | **CORRECCION 2026-11-17: no producen `11110`.** Dan `S=32, H=42, Q=82, B=25`; metidos en la plantilla `# X 2 S H 4 Y 0 Q B 15 #` y **leidos en reversa** ("let put it in the worst gear" = marcha atras) salen las coordenadas `# 51 52 28 0 Y 4 24 23 2 X #` = `51&deg;52'28.0"N 4&deg;24'23.2"E`, **las oficinas de SafeNet**. `B=25` es la rama buena porque la otra da 61 minutos, imposible. Su funcion es **confirmar** la pieza `Safenet`, no aportar digitos. | **[DOCUMENTADO]** `hj_docs_WALKTHROUGH.md` lineas 853&ndash;874 |
| &mdash; | `S -> cha' + (vagh * jav)` | `cha'`=2, `vagh`=5, `jav`=6 son **numerales klingon**: `S = 32`. Otra referencia cultural externa. | **[MEDIDO]** la aritmetica |
| 5 | `11110` | **Orden Ejecutiva 11110**. Es una de las siete piezas del acertijo, **independiente** de las ecuaciones. | **[DOCUMENTADO]** el walkthrough la enumera en su lista de siete partes (linea 614) y habla de "the eight EO candidates" |
| 6 | `0x736B&hellip;656854` | El titular de las Times del bloque genesis **al reves**. Viene con su propio marcador de formato `/(aBa, connected enf)` = *mixed case, keep as-is, sin espacios*, que es exactamente por que el `0x` va en minuscula y el hex en MAYUSCULAS. | **[DOCUMENTADO]** leyenda de formato, walkthrough &sect;2.8 |
| 7 | `B5KR/&hellip;/3N1N2 b - - 0 1` | El FEN, con marcador `/(aBa, connected **not** enf)` = *keep as-is y **conservar los espacios***. Y el autor lo escribio a mano con `0 1`: el `1 1` correcto de motor da otro hash y **falla**. | **[DOCUMENTADO]** walkthrough &sect;2.8 y nota del FEN |

**Trampas de formato de `PHASE31_ANS`, abonadas:** quitar el `0x`, pasar el hex a
minusculas, quitar el sufijo ` b - - 0 1` del FEN, aplanar el CamelCase de
`SafenetLunaHSM` o quitar el `11110` **rompe el hash en los cinco casos**. [MEDIDO]

## 2. `ct_phase3.txt` &mdash; los primeros 726 B (antes del blob embebido)

Su texto plano completo mide 4090 B: estos 726 B de enunciado **mas el base64 del `ct_phase32.txt` completo** (reensamblado = identico al fichero). Estos 726 B piden las **3 piezas de `PHASE32_ANS`**.

### Texto integro

```
What if the merovingian is wrong. What instead of causality something else could be ours? Therefor, if so, the ...... is ours. The thinker's 1name behind all of that would grant you access to the next step (of humanity). Definitely look into his works might you have time. /(aa,connected enf)

I just passed a cheshire cat and I'm getting fed up with this puzzle.. It's taking forever. But, How long is forever? I don't know, but just add giveit in front of the answer and you can fall in the keyhole. /(aa,connected enf)

3.The fundamental limit to the precision with which certain pairs of physical properties are know. /(aa,connected enf)

Phase 3.2 is ciphered with aes-256-cbc base64 and a sha256 pw, yet again.


```

### `repr()` byte a byte

```
   0  b'What if the merovingian is wrong. What instead of causality some'
  64  b'thing else could be ours? Therefor, if so, the ...... is ours. T'
 128  b"he thinker's 1name behind all of that would grant you access to "
 192  b'the next step (of humanity). Definitely look into his works migh'
 256  b't you have time. /(aa,connected enf)\r\n\r\nI just passed a cheshire'
 320  b" cat and I'm getting fed up with this puzzle.. It's taking forev"
 384  b"er. But, How long is forever? I don't know, but just add giveit "
 448  b'in front of the answer and you can fall in the keyhole. /(aa,con'
 512  b'nected enf)\r\n\r\n3.The fundamental limit to the precision with whi'
 576  b'ch certain pairs of physical properties are know. /(aa,connected'
 640  b' enf)\r\n\r\nPhase 3.2 is ciphered with aes-256-cbc base64 and a sha'
 704  b'256 pw, yet again.\r\n\r\n'
```

### Que tokens de `PHASE32_ANS` estan literales aqui

| Token | En el texto |
|---|---|
| `jacquefresco` | no aparece |
| `jacque` | no aparece |
| `fresco` | no aparece |
| `giveit` | **LITERAL** en offset `441` |
| `justonesecond` | no aparece |
| `second` | no aparece |
| `heisenberg` | no aparece |
| `uncertainty` | no aparece |
| `principle` | no aparece |
| `forever` | **LITERAL** en offset `379` |
| `thinker` | **LITERAL** en offset `131` |
| `precision` | **LITERAL** en offset `558` |

**[MEDIDO] El patron exacto:** de los tokens de la contrasena, el unico literal es **`giveit`** (offset 441). Las tres *respuestas* (`jacquefresco`, `justonesecond`, `heisenbergsuncertaintyprinciple`) **no estan**. Lo que si esta literal son las palabras del *enunciado*: `thinker`, `forever`, `precision`.

> Esto afina la ley del metodo: el autor te da **literalmente el token de pegamento o de
> formato** (`giveit`, "add it in front") y deja **fuera las respuestas**. No es que el
> texto no contenga nada util: contiene las instrucciones de montaje, no las piezas.

### Correspondencia pieza por pieza

| # | Pieza de `PHASE32_ANS` | Frase que la ordena | Evidencia |
|---|---|---|---|
| 1 | `jacquefresco` | Marcador `1name` (offset 141): "The thinker's **1name** behind all of that would grant you access to the next step (of humanity). Definitely look into his works". El texto pregunta por el nombre de una persona real; no lo escribe. | **[MEDIDO]** el marcador `1` existe y el nombre esta ausente |
| 2 | `giveitjustonesecond` | "I just passed a cheshire cat&hellip; How long is forever? I don't know, but just add **giveit** in front of the answer and you can fall in the keyhole." El `giveit` es literal; la respuesta a "how long is forever" es una cita externa. | **[MEDIDO]** `giveit` literal en offset 441, `justonesecond` ausente |
| 3 | `heisenbergsuncertaintyprinciple` | Pista numerada `3.`: "**3.**The fundamental limit to the precision with which certain pairs of physical properties are know." Es la **definicion** del principio; su nombre no aparece. | **[MEDIDO]** la definicion esta, el nombre no |

**[MEDIDO] Lo que NO entro en la contrasena:** el parrafo del merovingio, la coletilla
`/(aa,connected enf)` (repetida 3 veces) y la ultima linea, que solo anuncia el formato
del candado siguiente (`aes-256-cbc base64 y sha256 pw, yet again`). Es narrativa y
metadatos, no piezas.

**[MEDIDO] Y una asimetria importante:** `PHASE32_ANS` **no** lleva `PHASE31_ANS` ni
`causality` pegados delante. La acumulacion que si se ve en la Fase 3 (que empieza por
`causality`) **se rompe** en la 3.2.

## 3. Comparativa de estructura: F2 vs F3 vs F3.2

| Elemento | `ct_phase2.txt` (648 B) | `ct_phase3.txt` (726 B de texto) | `ct_phase32.txt` (2422 B) |
|---|---|---|---|
| piezas que pide | 5 (`PHASE31_ANS`) | 3 (`PHASE32_ANS`) | **desconocidas** |
| marcadores numerados en prosa | **3** (`2name`, `3Moon`, `4How so mate?`) | **1** (`1name`) + la pista `3.` | **0** |
| linea-plantilla con huecos | **si**: `# X 2 S H 4 Y 0 Q B 15 #` | no | no |
| ecuaciones con letra `X -> ...` | **4** (`Q`, `B`, `H`, `S`) | no | **0** |
| pistas resueltas fuera del texto | empresa, latin, siglas, klingon, hardware | una persona real, una cita literaria, un principio de fisica | el acertijo de `2143..2288` |
| anuncia el formato del siguiente | no | **si**, ultima linea | no |
| lleva el candado siguiente dentro | no | **si**, `ct_phase32` completo | **si**, `ct_p32_trailing` completo (`96/96` B) |
| texto cifrado dentro del plano | no | no | **si**: `ZONA_B`, 1539 B Beaufort |

**[MEDIDO] La Fase 3.2 NO tiene marcadores numerados en su texto imprimible**, ni
linea-plantilla, ni ecuaciones con letra. Es la unica de las tres que no los tiene.

### La conclusion que sale de la comparativa

Las dos fases resueltas piden su contrasena con **andamiaje visible**: marcadores
numerados pegados a palabras, y en la Fase 2 ademas una linea-plantilla y cuatro
ecuaciones con letra. Ese andamiaje es lo que te dice **cuantas piezas son y en que
orden van**.

La Fase 3.2 no tiene ese andamiaje en su texto imprimible. Lo que tiene son dos
instrucciones en prosa (la del monologo y el acertijo de `2143..2288`) y **ningun
indicador de cuantas piezas quiere ni de su orden**. Por eso los barridos que suponen
"concatena estas N cosas" no tienen de donde sacar N.

**[SIN RESOLVER]** Donde esta el andamiaje de la Fase 3.2. Las dos posibilidades que la
comparativa deja abiertas: (a) esta dentro del monologo, que es la unica prosa larga de
la fase y es de puno del autor en un 77,8 %; o (b) el candado `ct_p32_trailing` no sigue
la gramatica de las fases anteriores, y por eso fue el muro que forzo el desvio de
Decentraland en 2022.

## 4. `hj_docs_WALKTHROUGH.md`: el andamiaje de formato ya estaba documentado

Busqueda documental 2026-11-17 (`connected enf` x11, `wise man above` x1,
`hundred fourty` x2, `sad board` x4).

### 4.1 `/(aa,connected enf)` NO es decoracion: es la directiva de formato

**Esto responde la pregunta que yo habia dejado abierta** ("donde esta la trampa de
formato de la Fase 3.2"). El autor **etiqueta** el formato de cada pieza:

| Marcador | Significado |
|---|---|
| `aaa` | todo en minusculas |
| `aBa` | **mixed case: dejar el original tal cual** |
| `connected enf` | **sin espacios** |
| `connected not enf` | **conservar los espacios** |

| Pieza | Su marcador |
|---|---|
| Parte 1 (`causality`) | `/(aaa, connected enf)` |
| Partes 2&ndash;4 (`Safenet`, `Luna`, `HSM`) | **sin marcador** &rarr; hubo que barrer el `case` hasta que el hash cuadrara |
| Parte 6 (hex genesis) | `/(aBa, connected enf)` |
| Parte 7 (FEN) | `/(aBa, connected **not** enf)` |

Y los **tres** parrafos de la Fase 3 llevan `/(aa,connected enf)` = minusculas y sin
espacios, que es exactamente la forma de `PHASE32_ANS`. **[MEDIDO] La Fase 3.2 no lleva
ninguna de estas etiquetas**, igual que no lleva marcadores numerados.

### 4.2 Las tres frases sin consumir, segun la documentacion

| Frase | Lo que dice el walkthrough |
|---|---|
| `worth hundred fourty of the investment` | lo lee como **pista del creador sobre el valor real** (140x) de resolverlo, no como clave |
| `reinserting the prime basics` | **anticipa la "prime part" de SalPhaseIon** &mdash; apunta hacia adelante, a la Ruta 2, no a `ct_p32_trailing` |
| `over twentythree ciphers&hellip; seven intertwined passwords&hellip; brute forcing` | la escala literal del final de Cosmic Duality |

> **[DOCUMENTADO] Y una nota del walkthrough que corrige mi hipotesis (a):** del discurso
> del Arquitecto dice literalmente que **no contiene ningun sub-puzzle propio** &mdash; que
> es *lore* mas instrucciones futuras. Asi que buscar el andamiaje de la Fase 3.2 dentro
> del monologo va contra lo que el propio proyecto ya habia concluido.

### 4.3 El `sad board`, y una contradiccion dentro de la documentacion

- **&sect;3.2.4 dice que esta CERRADO:** *"The phrase's only confirmed purpose is to supply
  the VIC alphabet; no concrete board position is given from which to derive a key&hellip;
  The lead is currently CLOSED as a dead end"*, tras ~288 candidatos derivados de la Fase
  3.2, el string EBCDIC pre-Beaufort, los digitos VIC en los dos sentidos, el FEN de la
  Fase 2 y un diccionario de ~370.000 palabras.
- **Pero su propia lista de "most promising untried threads" lo pone el NUMERO 1:**
  *"build the chess clue&hellip; as an actual board/coordinate construction (14-wide)&hellip;
  No community history to repeat"*.

**[CONTRADICCION] Las dos afirmaciones estan en el mismo fichero y se oponen.** El EXP 627
y el EXP 628 atacaron precisamente esa via (ancho 14, tablero 2x14, coordenadas) y dieron
**0** con control positivo visto, lo que apoya la version de &sect;3.2.4.

### 4.4 Un blob que no esta en el MAPA ni en el indice

El walkthrough menciona un **cuarto blob huerfano**: `Salted__` con salt
`74c974e3f92e64b5` y 96 B de ciphertext, *"self-verifying oracle that resists all tested
keys"*. **[MEDIDO]** aparece 1 vez en el walkthrough y **0 veces en `MAPA_GSMG.html` y 0
en `INDICE_CANONICO_OBJETOS.md`**. No se ha auditado en esta sesion y no esta en el
inventario de candados. Conviene localizar el fichero antes de darlo por existente.

### 4.5 El `......` de la Fase 3

Los 6 puntos de *"Therefor, if so, the ...... is ours"* se leen como **`future`**
(*"the future is ours"*, por *Designing the Future* de Jacque Fresco), lo que hace de esa
frase el **puntero a la persona**, no relleno narrativo. **[LECTURA]** encaja con el
`1name` que viene justo despues y con la nota del walkthrough de que en Fase 2 ya
*"`...` can mean 'replace with a word'"*; no es una medicion.
