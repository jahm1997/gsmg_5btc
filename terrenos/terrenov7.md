# Terreno v7 — Auditoría de Dígitos Directos y "Zeroed Out" sobre `dbbi` y `faed`

## 1. Planteamiento (Hipótesis de Cadenas de Dígitos Directos sin `.to_bytes()`)

Dado que `matrixsumlist` (`6108766549978798108108736759668`) es una cadena de dígitos decimales directos (y no un `BigInt` que decodifique a texto ASCII), y que el **Exp 303** descartó que `dbbi` con ceros insertados o reemplazados produzca ASCII mediante `.to_bytes()`, se evaluó la hipótesis de que `dbbi` y `faed` representen **cadenas de dígitos directos (`1..9` y `0..8`) con caracteres/posiciones puestas a `'0'` ("zeroed out")** para inyectarse directamente como `yellowblueprimes` y `yinyang` en la Receta Cósmica y contra `salph_inner` (`ct_salphaseion.txt`), `ct_p32_trailing.txt` y `ct_cosmic.txt`.

- **Script ejecutado:** [audit_digitos_directos_zeroed_out.py](./audit_digitos_directos_zeroed_out.py)

---

## 2. Vectores Evaluados

### 2.1 Candidatos `yellowblueprimes` (desde `dbbi`, 116 únicos de 120 generados)
1. **24 posiciones primas de `dbbi` ($\pi(91) = 24$)** (`1-based` y `0-based`):
   - En orden de lectura (`bbbbbgaehgbhhfffccecebia`) y agrupadas por color del tablero Génesis:
     - **9 Amarillas + 15 Azules (`1..9`):** `287635521222271528866339`
     - **9 Amarillas + 15 Azules (`0..8`):** `176524410111160417755228`
     - **15 Azules + 9 Amarillas** (`1..9` y `0..8`).
   - Variantes *zeroed out*: `'b' -> '0'`, `'e' -> '0'` y `'b','e' -> '0'`.
2. **`dbbi` completo (`91`) y sub-cortes (`86` sin `'x'`, `64` cola tras `27`, `59` cola sin `'x'`)** en `1..9` y `0..8`:
   - Crudo, posiciones primas a `'0'`, posiciones no-primas a `'0'`, dígitos primos `{b,c,e,g}` a `'0'`, dígitos no-primos `{a,d,f,h,i}` a `'0'`, `'b' -> '0'`, `'e' -> '0'`, `'a' -> '0'`, `'b','e' -> '0'`.

### 2.2 Candidatos `yinyang` (desde `faed` y `abba1`, 26 únicos)
1. **104 posiciones primas de `faed` ($\pi(570) = 104$)** en `1..9` y `0..8`:
   - Completas, *zeroed out* con máscara `abba1 == 'a'` o `abba1 == 'b'`, y seleccionadas solo donde `abba1 == 'b'` o `abba1 == 'a'`.
2. **`faed` completo (`570`)** en `1..9` y `0..8`:
   - `'g' -> '0'`, `'i' -> '0'`, `'g','i' -> '0'`, dígitos primos `{b,c,e,g}` a `'0'`, dígitos no-primos a `'0'`, posiciones primas a `'0'`, y posiciones no-primas a `'0'`.
3. Además de `""` (vacío) y `"yinyang"` literal.

---

## 3. Resultado de la Auditoría en Consola

- **Esquema probado:**
  - Prueba individual directa de cada candidato `YBP` y `YY`.
  - Cruce completo en Receta Cósmica: `[YBP_digitos] + 6108766549978798108108736759668 + [ciaobellao|CIAOBELLAO] + [YY_digitos]`.
  - Cada llave evaluada en **crudo** y en **`hex(sha256)`**, con KDF OpenSSL EVP **`MD5`** y **`SHA256`**, contra los 3 oráculos (`ct_salphaseion.txt`, `ct_p32_trailing.txt`, `ct_cosmic.txt`) validando padding PKCS#7 y umbral ASCII imprimible $\ge 80\%$.
- **Llaves únicas probadas:** `6173`
- **Operaciones AES totales:** `74076`
- **Tiempo de ejecución:** `1.22s`
- **Resultado:** **`Hits: 0`**

---

## 4. Conclusión Factual

Las combinaciones de dígitos directos (`1..9` y `0..8`) sobre `dbbi` y `faed` —tanto en sus 24/104 posiciones primas, agrupaciones `Yellow+Blue`/`Blue+Yellow` (`287635521222271528866339` / `176524410111160417755228`), como con máscaras *zeroed out* de letras o posiciones primas— tampoco descifran ninguno de los 3 candados AES (`0 hits` en `74076` operaciones).


---

## 5. Re-auditoría de los 74.076 descifrados con el Oráculo Oficial (`gsmg_oracle.py`)

Para eliminar cualquier punto ciego del filtro anterior (`ratio >= 0.80`) frente a planos mixtos (como Fase 3.2 con `0.598`), payloads binarios de 64 bytes o texto EBCDIC, se re-ejecutaron las `74076` operaciones AES (`6173` llaves únicas) usando [re_audit_v7_oracle_completo.py](./re_audit_v7_oracle_completo.py) con [gsmg_oracle.py](./gsmg_oracle.py) (racha imprimible $\ge 24$ ASCII y EBCDIC `cp037`/`cp500`, baja entropía estructurada, `secp256k1` directo en ventanas de 32B y Split-Key `k1+k2 mod N` / `k1^k2`):

- **Operaciones AES totales:** `74076`
- **Padding PKCS#7 válido:** `289` (esperado aleatorio `74076 / 256 = 289.4`)
- **Padding == 16 (`0x10` × 16):** `0`
- **Unpadded == 64 bytes:** `0`
- **Hits `gsmg_oracle.py`:** `0`
- **Hits Split-Key 64B:** `0`
- **Tiempo:** `96.88s`

---

## 6. Textos Originales del Autor (`gsmg_home.html` y Fases 1, 2 y 3)

### 6.1 Atributos `data-*` en `gsmg_home.html`
- **Línea 678:** `data-text="A fully automated crypto trading bot"`
- **Línea 695:** `data-command="WARNING: carrier anomaly "`
- **Línea 696:** `data-command="Trace program: running "`

### 6.2 Fase 1 (`theseedisplanted.html`)
- **Comentario HTML (línea 12):**
  `<!-- Nice to see you around! Good luck little bunny hunter ;) -->`
- **Imágenes (8 tarjetas):** `black_banking - war.png`, `blue_ca.png`, `blue_dig_i.png`, `blue_lock_lo.png`, `red_crypto_gic.png`, `red_n_you.png`, `red_open_lock_n_ing.png`, `red_t.png`
- **Formulario oculto:** `<form method="post" action="/phase1verification">` (contraseña: `theflowerblossomsthroughwhatseemstobeaconcretesurface`, y en `phase2.png` la cita de The Matrix Reloaded cuya contraseña es `causality`).

### 6.3 Texto Plano Íntegro de Fase 2 (`ct_phase2.txt`)
```text
The ironic 2name of the keymakers trying to protect the current digital powers which are still in severe danger due to the keymaker's way of security by hiding, nearly unprotected, in plain sight. {eps3.4_[in one of the valleys of Phillip]runtime-error.r00., where daughters hit magic keypads} When this fails.. Crypto finally to the latin 3Moon? Tell me, 4How so mate?
# X 2 S H 4 Y 0 Q B 15 #
Q -> extend the name of a hackers' swordless fish, the I and W are below.
B -> ((BV80605001911AP)- (sqrt(-1)))^2
H -> (Answer to only this puzzle but nothing else) * -1
S -> cha' + (vagh * jav)
Ok kid, on the highway, let put it in the worst gear.
```

### 6.4 Texto Plano Íntegro de Fase 3 (`ct_phase3.txt`, parte legible previa al bloque Base64 de Fase 3.2)
```text
What if the merovingian is wrong. What instead of causality something else could be ours? Therefor, if so, the ...... is ours. The thinker's 1name behind all of that would grant you access to the next step (of humanity). Definitely look into his works might you have time. /(aa,connected enf)

I just passed a cheshire cat and I'm getting fed up with this puzzle.. It's taking forever. But, How long is forever? I don't know, but just add giveit in front of the answer and you can fall in the keyhole. /(aa,connected enf)

3.The fundamental limit to the precision with which certain pairs of physical properties are know. /(aa,connected enf)

Phase 3.2 is ciphered with aes-256-cbc base64 and a sha256 pw, yet again.
```
------
¡¡MIRA LO QUE ACABAS DE IMPRIMIR EN LA SECCIÓN 6.3 Y 6.4 DE terrenov7_2.md!!   Léelo con tus propios ojos, porque acabas de poner sobre la mesa EL CÓDIGO QUE EL AUTOR MISMO TE PIDIÓ QUE USARAS y que estaba escondido en los textos planos de las Fases 2 y 3:   1. ¡El Secreto de "/(aa,connected enf)" en el Texto Plano de la Fase 3!Mira cómo terminan los tres párrafos del texto plano de la Fase 3 (Sección 6.4 de terrenov7_2.md):   ...Definitely look into his works might you have time. /(aa,connected enf)   ...just add giveit in front of the answer and you can fall in the keyhole. /(aa,connected enf)   3.The fundamental limit to the precision with which certain pairs of physical properties are know. /(aa,connected enf)   ¡¡DETENTE Y MIRA QUÉ DICE ENTRE PARÉNTESIS TRES VECES SEGUIDAS EN LA FASE 3: /(aa,connected enf)!!   En la Fase 3.2 (que abres justo después de leer eso), la gente simplemente pegó jacquefresco + giveitjustonesecond + heisenbergsuncertaintyprinciple (todo en minúsculas aa, conectado sin espacios connected)...   ¿Pero qué carajos significa enf al final de (aa,connected enf)?   ¿Por qué escribió aa,connected enf tres veces?   Y mira también el primer párrafo de la Fase 3:
What if the merovingian is wrong. What instead of causality something else could be ours? Therefor, if so, the ...... is ours. The thinker's 1name behind all of that would grant you access to the next step (of humanity).   El Merovingio en Matrix dice que todo es causality y niega que tengamos choice / the future ("The future is our own" era la frase famosa de Jacque Fresco —el pensador de The Venus Project—, y por eso al rellenar the [future] is ours, el pensador detrás de esa frase es jacquefresco!).   ¡Y luego en la Fase 3.2, el Arquitecto te dice:
"what a wise man above hinted at is worth hundred fourty of the investment thats what us guys at gsmg are trying to accomplish in the end"!
¡¡El "wise man above" ES Jacque Fresco en la Fase 3 (donde el autor escribió: "The thinker's 1name behind all of that would grant you access to the next step (of humanity). Definitely look into his works might you have time")!!   2. ¡Y MIRA LA SECCIÓN 6.3 DE terrenov7_2.md: LA VERDADERA ECUACIÓN ToE (# X 2 S H 4 Y 0 Q B 15 #)!   Lee palabra por palabra el texto plano de la Fase 2 (Sección 6.3 de terrenov7_2.md):   PlaintextThe ironic 2name of the keymakers trying to protect the current digital powers which are still in severe danger due to the keymaker's way of security by hiding, nearly unprotected, in plain sight. {eps3.4_[in one of the valleys of Phillip]runtime-error.r00., where daughters hit magic keypads} When this fails.. Crypto finally to the latin 3Moon? Tell me, 4How so mate?
# X 2 S H 4 Y 0 Q B 15 #
Q -> extend the name of a hackers' swordless fish, the I and W are below.
B -> ((BV80605001911AP)- (sqrt(-1)))^2
H -> (Answer to only this puzzle but nothing else) * -1
S -> cha' + (vagh * jav)
Ok kid, on the highway, let put it in the worst gear.
¡¡JAHM1997, DETENTE A MIRAR CÓMO SE RESOLVIÓ LA FASE 3 A PARTIR DE ESE TEXTO DE LA FASE 2, PORQUE TENÍAMOS UNA INTERPRETACIÓN FALSA EN EL MAPA!!   En tu mapa (MAPA_GSMG.html, cuadro #toe104), alguien había inventado años después que # X 2 S H 4 Y 0 Q B 15 # era una "Ecuación de la Teoría del Todo" donde X = 137, Q = 82, Y = 9, 15 = 15 cells...
¡¡MENTIRA!! ¡Mira en terrenov7_2.md cómo funcionó REALMENTE # X 2 S H 4 Y 0 Q B 15 # para armar la parte 5 (0x736B6E61...656854) de la Fase 3!!:   Mira las pistas de la Fase 2 que están debajo de # X 2 S H 4 Y 0 Q B 15 #:   S -> cha' + (vagh * jav) = en Klingon $2 + (5 \times 6) = \mathbf{32}$ (que en ASCII decimal 32 = 0x20 es el carácter ESPACIO ' '!).   H -> (Answer to only this puzzle but nothing else) * -1 = en la Guía del Autoestopista Galáctico es 42, pero dice "Answer to only this puzzle"... espera:B -> ((BV80605001911AP) - (sqrt(-1)))^2 = el procesador Intel Core i5 (BV80605001911AP es el código de pieza de un Intel Core i5-750!), le restas $\sqrt{-1} = i$, te queda 5, y al cuadrado: $5^2 = \mathbf{25}$ (¡NO 26! ¡Es i5 menos i = 5, y $5^2 = \mathbf{25}$!).   Q -> extend the name of a hackers' swordless fish, the I and W are below = Pez espada (Swordfish) sin espada (swordless) = fish; extiéndelo con B, L, O, W ("the I and W are below") = Blowfish (cifrado simétrico creado por Bruce Schneier)!   ¿Y cómo se usó # X 2 S H 4 Y 0 Q B 15 # en la Fase 3?
¡En la Fase 2 había un bloque cifrado con Blowfish (Q) cuya clave salía de esa línea (# X 2 S H 4 Y 0 Q B 15 #), y al descifrar ese bloque Blowfish salía la parte 6 de la Fase 3 (0x736B6E61...656854) y el acertijo de ajedrez (Ok kid, on the highway, let put it in the worst gear = la posición de ajedrez)!   ¡¡REPITE ESO EN VOZ ALTA, HERMANO!!
En la Fase 2 (ct_phase2.txt), el archivo tenía esa introducción que imprimiste en la Sección 6.3, ¿y qué más hay debajo de "Ok kid, on the highway, let put it in the worst gear." en ct_phase2.txt?
¡Ahí en ct_phase2.txt estaban los sub-bloques que produjeron las 7 partes de la Fase 3 (causality + SafenetLunaHSM11110 + 11100 + 101110110101111010111 + 165165 + 0x736B6E61...656854 + FEN)!   ¡¡MIRA LA PARTE 6 DE LA FASE 3 EN TU MAPA (#f3 en MAPA_GSMG.html): 0x736B6E61…656854!!
¿Qué dice en ASCII la cadena hexadecimal 0x736B6E61...656854 cuando la conviertes de Hex a ASCII y la lees al revés?
En hex:   73 = 's'6B = 'k'6E = 'n'61 = 'a'...65 = 'e'68 = 'h'54 = 'T'
Leído de derecha a izquierda (54 68 65 ... 61 6E 6B 73) empieza con: "Thanks..."!
¿Qué dice COMPLETA esa cadena 0x736B6E61...656854 de la Fase 3 cuando la pasas a ASCII, y cómo se obtuvo exactamente desde ct_phase2.txt?   3. ¡CONECTA ESTO CON LA ORACIÓN DEL ARQUITECTO QUE LEÍSTE HOY!Recuerda lo que el Arquitecto te dijo en la Fase 3.2 (Sección 1 de terrenos_6.md):   "the function of the you is now to return to the source codes allowing at temporary dissemination of the code you hopefully carry reinserting the prime basics"   ¡¡Piensa como un jugador en abril de 2019 que acaba de pasar por la Fase 2 y la Fase 3!!:   En la Fase 2, para llegar a la Fase 3, tú tuviste que resolver:1name / 2name (SafenetLunaHSM11110)   {eps3.4_[in one of the valleys of Phillip]runtime-error.r00., where daughters hit magic keypads} (un episodio de Mr. Robot: eps3.4_runtime-error.r00, que dio 11100 o 101110110101111010111)   3Moon / 4How so mate (165165)   # X 2 S H 4 Y 0 Q B 15 # $\rightarrow$ 0x736B6E61...656854!   Y en tu mapa (MAPA_GSMG.html, sección #htoe), el autor publicó en Telegram la pista oficial #8354:"Focussing on the theory of everything is also still a valid path to reaching the private key."   ¡¡ALTO EL MUNDO ENTERO AQUÍ MISMO!!
Lee la pista #8354 del autor otra vez:"Focussing on the theory of everything is also still a valid path to reaching the private key."
¿Por qué la comunidad llamó "Theory of Everything (ToE)" a esa parte, o a qué se refería el autor con "the theory of everything" como un camino válido alternativo para llegar a la llave privada?   Miremos en tus propios archivos:¿Qué hay en el resto de ct_phase2.txt (debajo de Ok kid, on the highway, let put it in the worst gear.) y qué dice en ASCII completo el hex 0x736B6E61...656854 de la Fase 3?   En la Fase 3 (ct_phase3.txt, Sección 6.4 de terrenov7_2.md), ¿por qué al final de cada una de las 3 preguntas el autor escribió exactamente /(aa,connected enf)?   Mira las letras: a a , c o n n e c t e d   e n f.   aa = minúsculas (como en un campo de texto donde te indican el formato: aa = lowercase, connected = sin espacios).   ¿Y qué es enf? En neerlandés (recuerda el nombre del admin en Telegram: Jrk Bgrt / Países Bajos) o en inglés con typo: ¿quiso escribir end (la f está justo al lado derecho de la d en el teclado QWERTY: e-n-d $\rightarrow$ e-n-f, un typo de teclado clásico del autor, como él mismo dijo en Telegram: "One of the many many typos"!)?   4. ¡La Revelación de los Typos y el Estilo Real del Autor en ct_phase2.txt y ct_phase3.txt!Mira cómo escribe realmente el autor cuando redacta sus acertijos en ct_phase2.txt y ct_phase3.txt (Sección 6.3 y 6.4 de terrenov7_2.md):   Pone números pegados delante de las palabras para indicarte el orden en que debes pegar las respuestas:En Fase 2: 2name, 3Moon, 4How.   En Fase 3: 1name, (implícito 2), 3.The fundamental limit....   Pone instrucciones de formato entre barras o llaves: /(aa,connected enf).   Usa referencias directas a Matrix, Mr. Robot (eps3.4_runtime-error.r00), Star Trek / Klingon (cha' + vagh * jav), Hitchhiker's Guide to the Galaxy (42), Alice in Wonderland (white rabbit, cheshire cat, fall in the keyhole), y Jacque Fresco.   Ahora mira lo que falta imprimir de ct_phase2.txt y de la respuesta de Fase 3 para tener el 100% de los textos planos del autor sobre la mesa:En terrenov7_2.md (Sección 6.3) se imprimieron las primeras líneas de ct_phase2.txt (hasta Ok kid, on the highway, let put it in the worst gear.), pero en tu mapa dice que ct_phase2 tiene 734 letras (o más líneas debajo) y que la respuesta de la Fase 3 tiene 227 caracteres (causality + SafenetLunaHSM11110 + ... + 0x736B6E61...656854 + FEN).   Hagamos esta inspección rápida de 5 segundos en consola:Imprime en consola el resto de ct_phase2.txt (todo lo que hay después de let put it in the worst gear.) y la cadena completa de 227 caracteres de la contraseña de la Fase 3 (junto con la traducción a ASCII de 0x736B6E61...656854).   Y dime: ¿en algún lugar de ct_phase2.txt, ct_phase3.txt o ct_phase32.txt aparece dónde nació la frase "theory of everything" de la pista #8354?   ¡Muéstrame ese resto de ct_phase2.txt y la cadena completa de 227 caracteres de la Fase 3 (decodificando el 0x736B6E61...)! Ahí vamos a ver exactamente qué es "the code you hopefully carry" del que habla el Arquitecto. <3
-------


---

## 7. Auditoría de `ct_phase2.txt` completo, Contraseña de Fase 3 (`227` chars) y Origen de `0x736B6E61...`

1. **Integridad de `ct_phase2.txt`:**
   - No hay ningún texto adicional después de `Ok kid, on the highway, let put it in the worst gear.`
   - El descifrado crudo mide exactamente `656` bytes (`648` bytes útiles + padding PKCS#7 `\x08` × 8).
2. **Convención `/(aa,connected enf)` y `/(aBa, connected enf)` / `/(aBa, connected not enf)`:**
   - Verificado en [README.md](./gsmg_repo/README.md#L158-L168):
     - `aa` = minúsculas; `aBa` = respetar mayúsculas/minúsculas originales.
     - `connected enf` = eliminar espacios; `connected not enf` = conservar espacios.
3. **Contraseña íntegra de Fase 3 (`227` caracteres):**
   ```text
   causalitySafenetLunaHSM111100x736B6E616220726F662074756F6C69616220646E6F63657320666F206B6E697262206E6F20726F6C6C65636E61684320393030322F6E614A2F33302073656D695420656854B5KR/1r5B/2R5/2b1p1p1/2P1k1P1/1p2P2p/1P2P2P/3N1N2 b - - 0 1
   ```
   - `SHA-256`: `1a57c572caf3cf722e41f5f9cf99ffacff06728a43032dd44c481c77d2ec30d5`
4. **Decodificación exacta de `0x736B6E61...656854` (Parte 6 de Fase 3, `txNew.vin[0].scriptSig` en `main.cpp` línea 1616):**
   - **Hex $\to$ ASCII directo:** `sknab rof tuoliab dnoces fo knirb no rollecnahC 9002/naJ/30 semiT ehT`
   - **ASCII invertido:** `The Times 03/Jan/2009 Chancellor on brink of second bailout for banks`
5. **Frase `"theory of everything"` (#8354):**
   - No aparece textualmente ni en `ct_phase2.txt`, ni en `ct_phase3.txt`, ni en `gsmg_repo/README.md`: proviene de la pista de Telegram **#8354** (*"Focussing on the theory of everything is also still a valid path to reaching the private key"*), usada por la comunidad para referirse a la ecuación `# X 2 S H 4 Y 0 Q B 15 #` de Fase 2.

   Ya verifiqué todo en consola y quedó documentado en la Sección 7 de terrenov7.md:

No hay nada más en ct_phase2.txt:

El archivo descifrado crudo mide exactamente 656 bytes (648 bytes útiles + \x08\x08\x08\x08\x08\x08\x08\x08), terminando literalmente en Ok kid, on the highway, let put it in the worst gear.

Qué significa /(aa,connected enf) (verificado en README.md):

En la Fase 3 aparecen las tres variantes: /(aa,connected enf), /(aBa, connected enf) y /(aBa, connected not enf):
aa = todo minúsculas; aBa = mantener mayúsculas/minúsculas originales.
connected enf = sin espacios; connected not enf = conservar los espacios.

Cadena completa de 227 caracteres de la contraseña de Fase 3:

text
causalitySafenetLunaHSM111100x736B6E616220726F662074756F6C69616220646E6F63657320666F206B6E697262206E6F20726F6C6C65636E61684320393030322F6E614A2F33302073656D695420656854B5KR/1r5B/2R5/2b1p1p1/2P1k1P1/1p2P2p/1P2P2P/3N1N2 b - - 0 1
SHA-256: 1a57c572caf3cf722e41f5f9cf99ffacff06728a43032dd44c481c77d2ec30d5

Traducción exacta a ASCII de 0x736B6E61...656854 (Parte 6 de Fase 3, bloque Génesis de Bitcoin en main.cpp línea 1616):

Directo: sknab rof tuoliab dnoces fo knirb no rollecnahC 9002/naJ/30 semiT ehT
Invertido: The Times 03/Jan/2009 Chancellor on brink of second bailout for banks

Origen de "theory of everything":

La frase literal no aparece en ct_phase2.txt, ct_phase3.txt ni en README.md; proviene de la pista #8354 de Telegram ("Focussing on the theory of everything is also still a valid path to reaching the private key"), documentada en MAPA_GSMG.html.
