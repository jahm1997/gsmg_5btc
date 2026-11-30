# Panorama GSMG 5 BTC — qué está CERRADO y qué sigue ABIERTO

> Estado al **2026-11-17**. Cada fila lleva su evidencia. Síntesis de lo verificado en
> sesión más `INDICE_CANONICO_OBJETOS.md` (autogenerado y con `assert`).
> Etiquetas: **[MEDIDO]** comprobado por código · **[DOCUMENTADO]** en los docs del
> proyecto · **[LECTURA]** interpretación · **[SIN RESOLVER]** no derivado.

---

## 1. La cadena del autor — CERRADA hasta la Fase 3.2

| Fase | Estado | Respuesta | Evidencia |
|---|---|---|---|
| Fase 0 (`puzzle.png` → URL) | ✅ **CERRADO** | espiral de 192 bits → `theseedisplanted` | [DOCUMENTADO] |
| Fase 1 | ✅ **CERRADO** | `theflowerblossoms…concretesurface` (53) | [MEDIDO] `sha256` = `5ac40783…` |
| Fase 2 | ✅ **CERRADO** | `causality` (9) | [MEDIDO] `sha256` = `eb3efb51…` |
| Fase 3 | ✅ **CERRADO** | `PHASE31_ANS`, 7 piezas, 227 chars | [MEDIDO] `sha256` = `1a57c572…` |
| Fase 3.2 | ✅ **CERRADO** | `jacquefresco`+`giveitjustonesecond`+`heisenbergsuncertaintyprinciple` | [MEDIDO] `sha256` = `250f3772…` |
| Salto Decentraland → SalPhaseIon | ✅ **CERRADO** | `GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe` (59) | [MEDIDO] `sha256` = `89727c59…`, los 64 chars |

**Convención, verificada en los 3 descifrados:** `pw = hex(sha256(respuesta))`, `-md sha256`,
sin salto de línea final. Paddings PKCS#7 observados: 8 / 6 / 10. [MEDIDO]

**La cadena es cerrada:** la Fase 3 lleva el `ct_phase32` completo e idéntico (2.448 B), y la
Fase 3.2 lleva el `ct_p32_trailing` completo (`96/96` B). [MEDIDO]

---

## 2. Los candados — 3 abiertos, 1 retirado

| Fichero | Estado | Sal | CT | Plano |
|---|---|---|---|---|
| `ct_phase2.txt` | ✅ CERRADO | `06286612d43ed7ed` | 656 B | 648 B |
| `ct_phase3.txt` | ✅ CERRADO | `9fbc451d13d071f4` | 4096 B | 4090 B |
| `ct_phase32.txt` | ✅ CERRADO | `eefc4c5befc1656a` | 2432 B | 2422 B |
| `ct_p32_trailing.txt` | 🔴 **ABIERTO** | `b45a5e3d827593ca` | 80 B | 65..80 B |
| `ct_salphaseion.txt` | 🔴 **ABIERTO** | `3ab585348552415d` | 80 B | 65..80 B |
| `ct_cosmic.txt` | 🔴 **ABIERTO** | `2d3f6fe06dc950e6` | 1328 B | 1313..1328 B |
| `ct_urlblob.txt` | ⛔ **RETIRADO** | `74c974e3f92e64b5` | 96 B | — |

`ct_urlblob` **no es candado del autor**: es un 404 de `gsmg.io` idéntico al de una ruta
inventada. Era el supuesto «cuarto blob huérfano» del walkthrough. No volver a investigarlo.

**Topología:** `ct_p32_trailing` es el único abierto que pertenece a la cadena.
`ct_salphaseion` llega de la página web dentro de la sopa, partido en dos por `enter`.
`ct_cosmic` no sale de ninguna de las dos ramas. [MEDIDO]

**Las 6 sales son aleatorias** — vía cerrada: 47/48 bytes distintos, entropía 5,543, cero
derivaciones de 12 semillas, con los 3 resueltos como control. [MEDIDO]

---

## 3. La Fase 3.2, desmontada — CERRADA por completo salvo su llave

| Zona | Offset | Long | Estado |
|---|---|---|---|
| `ZONA_A` | `0..447` | 447 B | ✅ texto claro; acaba en «One for one, four for one» = escapes VIC 1 y 4 |
| `ZONA_B` | `447..1986` | 1539 B | ✅ **CERRADO**: Beaufort `n=(p−k) mod 26`, clave `THEMATRIXHASYOU`, periodo 15. Ida y vuelta **1539/1539** |
| `ZONA_C` | `1986..2422` | 436 B | ✅ 149 dígitos + acertijo (145 B) + el candado siguiente (`96/96`) |

- **`M91` cerrado:** los 149 dígitos por el tablero de 28 celdas dan las 91 letras
  `INCASEYOUMANAGETOCRACKTHIS…FUNDSTOLIVE`. [MEDIDO]
- **El mito del residuo `.JQZXW`, CERRADO:** de los 28 códigos solo se usan 21. Los 7
  ausentes con **0 apariciones** son `10(.)`, `44(.)`, `45(J)`, `46(Q)`, `47(Z)`, `48(X)`,
  `49(W)`. Quien busque un secreto en `.JQZXW` persigue letras que el autor no codificó. [MEDIDO]
- **Sin esteganografía en la Zona B:** la ida y vuelta al 100 % no deja bytes libres. [MEDIDO]

---

## 4. La gramática del autor — CERRADA

**Las directivas de formato no eran adivinanzas: el autor las etiqueta.** [DOCUMENTADO]

| Directiva | Regla |
|---|---|
| `/(aaa, connected enf)` · `/(aa,connected enf)` | minúsculas, sin espacios |
| `/(aBa, connected enf)` | **conservar el case original**, sin espacios |
| `/(aBa, connected not enf)` | conservar el case, **mantener los espacios** |

Eso explica las 5 trampas de `PHASE31_ANS`, y las cinco rompen el hash al quitarlas. [MEDIDO]

**Andamiaje por marcadores numerados:** Fase 2 tiene **3** (`2name`, `3Moon`, `4How so mate?`,
en el mismo orden que `Safenet`·`Luna`·`HSM`), Fase 3 tiene **1** (`1name`), y
**la Fase 3.2 tiene 0** — ni marcadores, ni plantilla, ni ecuaciones, ni directivas `/(…)`. [MEDIDO]

**Ley del método:** las respuestas son referencias culturales externas. El autor da la
*definición* y el *token de pegamento* (`giveit`, literal en el offset 441), nunca la
respuesta. [MEDIDO]

---

## 5. Vías CERRADAS en negativo (no repetirlas)

| Vía | Cómo se cerró |
|---|---|
| Fuerza bruta paramétrica sobre `salph_inner` | EXP 700: 26.250.050 cands / 131.250.250 evals, criba `Z=−0.60`, 2/2 controles, **0** |
| Tablero VIC en dirección directa | EXP 701: 764 cands, control visto, **0** |
| Ancho 14 + *prime basics* / tablero 2×14 / duplicación | EXP 627 (261→783→3.132) y EXP 628 (232→4.176), controles PASS, **0** |
| Las 6 sales como dato | 0 derivaciones con control |
| `ct_urlblob` | 404 de `gsmg.io` |
| `faed` como texto | EXP 315: bigramas `z=+0.79`, hill-climbing `z=−1.18`, 12/12 barajados empatan |
| `dbbi` (bases 9..64, BigInt, AES, octal, geometrías del 91, T9, RLE, Polibio, Trífido) | EXPs 599–625, todos con nulo |
| Firmas ECDSA del premio | 6/6 válidas, sin fuga de nonce, HNP+LLL `None` |
| El IC como prueba de idioma | Imposible: invariante bajo reordenamiento |
| Viterbi sobre `dbbi` («seeds quick») | 2^141,3 caminos para 9 chars = sobreajuste |
| `PAGE` / página 63 del libro | 5 de 9 palabras ancla en 0 páginas; 41,9 % por azar |

---

## 6. Lo que sigue ABIERTO

### 6.1 `ct_p32_trailing` — el muro de 2019
- 🔴 **80 B, oráculo instantáneo.** Pertenece a la cadena y el autor te lo entrega.
- **Lo único sin consumir en sus 2.422 B:** el acertijo de `2143..2288`
  (*«Raising the stakes without extra chances of winning… on a sad board but as wide as the
  first one seen»*) y dos frases del monólogo (`worth hundred fourty`, `return to the source
  codes… reinserting the prime basics`).
- **[CONTRADICCIÓN] en la documentación:** §3.2.4 del walkthrough lo da por **vía muerta**
  («no concrete board position is given»), y su propia lista de pendientes lo pone el
  **nº 1**. Los EXP 627/628 atacaron esa vía con 0. El walkthrough lo escribieron solvers,
  así que su opinión sobre lo abierto **no es ley**.
- **[SIN RESOLVER]** dónde está su andamiaje. La Fase 3.2 no lo tiene en su texto.

### 6.2 `ct_salphaseion` (`salph_inner`)
- 🔴 **80 B.** Fuera de la cadena: llega por la página web.
- La directiva es `shabef` + `ourfirsthintisyourlastcommand` = «sha256 de nuestra primera
  pista es tu último comando». **[SIN RESOLVER]** qué cadena exacta es.
- Materia prima: `dbbi` (91) y `faed` (570), ambos sin resolver.

### 6.3 `ct_cosmic`
- 🔴 **1.328 B**, debe abrir a inglés plano. El autor lo llama la fase siguiente (`yinyang`).
- Pendientes acordados: el libro *Cosmic Duality* en papel (la única vía que mete
  información nueva al sistema), PBKDF2 cruzado y la cadena on-chain.

### 6.4 Lo que el creador dijo de la Fase 3.2 — y es poco
Filtrado a **sus propias palabras** (sin la glosa del proyecto, con límite de palabra):
**3 mensajes sustantivos de 510.**

| id | fecha | Jrk |
|---|---|---|
| `#660` | 2019-05-08 | «Apparently somebody managed to get into Phase 3» |
| `#2013` | 2020-02-25 | **«3.2 is a thing btw»** |
| `#2026` | 2020-02-25 | **«Don't know but most see 3.2 as the last part.»** |

**[MEDIDO] Cero mensajes suyos** sobre el `sad board`, el acertijo de las apuestas, `fubcd`,
el ajedrez, los 149 dígitos, Beaufort, EBCDIC, el monólogo, `prime basics`, `dissemination`
o Decentraland. Los otros 7 aciertos de mi filtro son ruido semántico: `ciao` pescó tres
despedidas y `better half` cómo llama a su pareja.

> **Consecuencia:** no hay guía del autor sobre la parte abierta de la Ruta 1. Lo que circula
> como «lo que dijo Jrk» de la Fase 3.2 es, en su mayoría, interpretación de la comunidad.
