# Índice Canónico de Objetos — GSMG 5 BTC

> Generado por `generar_indice_canonico.py` midiendo los ficheros reales. **Ningún valor está escrito a mano.**
> Antes de derivar cualquier objeto, búscalo aquí por su NOMBRE DEL PROYECTO.

## 1. La sopa de SalPhaseIon — 1075 caracteres, 14 segmentos

| Nombre del proyecto | Rango | Long | Alfabeto | Valor / significado |
|---|---|---|---|---|
| `dbbi` | 0..91 | 91 | `abcdefghi` | sin resolver. b=25 e=18, IoC=0.1509, muros en C04/C06/C10 |
| `abba1` | 91..195 | 104 | `ab` | `matrixsumlist` (13 bytes ASCII 7-bit, los 13 MSB son 0) |
| `faed` | 195..765 | 570 | `abcdefghi` | sin resolver. g=107 i=75, IoC=0.1181 |
| `z (sep)` | 765..766 | 1 | `z` | separador |
| `AGDA` | 766..829 | 63 | `abcdefghio` | BigInt base-10 → `lastwordsbeforearchichoice` |
| `z (sep)` | 829..830 | 1 | `z` | separador |
| `CFOB` | 830..859 | 29 | `abcdfghio` | BigInt base-10 → `thispassword` |
| `z (sep)` | 859..860 | 1 | `z` | separador |
| `shabef` | 860..866 | 6 | `abefhs` | `shabef` = **sha256** (a..i → 1..9) |
| `hint29` | 866..895 | 29 | `acdfhilmnorstu` | `ourfirsthintisyourlastcommand` |
| `blob_p1` | 895..959 | 64 | `+012346789BCDF` | primera mitad del base64 de `ct_salphaseion` |
| `s40` | 959..999 | 40 | `ab` | binario a/b → **`enter`** — PARTE el blob en dos |
| `blob_p2` | 999..1063 | 64 | `+/0134568BEGHI` | segunda mitad del base64 de `ct_salphaseion` |
| `shabefanstoo` | 1063..1075 | 12 | `abefhnost` | `shabefanstoo` = «sha256 ans too» |

**Verificado:** `sopa[895:959] + sopa[999:1063]` == `ct_salphaseion.txt` → `True`

## 2. Los 6 candados AES-256-CBC

Convención del autor, verificada en los 3 resueltos: `pw = hex(sha256(respuesta))`, `-md sha256`, sin salto de línea final.

| Fichero | Estado | Sal | Cifrado | Texto plano | Respuesta |
|---|---|---|---|---|---|
| `ct_phase2.txt` | RESUELTO | `06286612d43ed7ed` | 656 B (41 bloques) | **648 B** | `causality` |
| `ct_phase3.txt` | RESUELTO | `9fbc451d13d071f4` | 4096 B (256 bloques) | **4090 B** | `PHASE31_ANS` (227 chars, sha256 `1a57c572…`, ver sec. 8) |
| `ct_phase32.txt` | RESUELTO | `eefc4c5befc1656a` | 2432 B (152 bloques) | **2422 B** | `jacquefresco`+`giveitjustonesecond`+`heisenbergsuncertaintyprinciple` |
| `ct_p32_trailing.txt` | ABIERTO | `b45a5e3d827593ca` | 80 B (5 bloques) | 65..80 B | — |
| `ct_salphaseion.txt` | ABIERTO | `3ab585348552415d` | 80 B (5 bloques) | 65..80 B | — |
| `ct_cosmic.txt` | ABIERTO | `2d3f6fe06dc950e6` | 1328 B (83 bloques) | 1313..1328 B | — |

> **Blob RETIRADO (no es candado del autor):** `ct_urlblob.txt` · salt `74c974e3f92e64b5` · 96 B CT (112 B raw) — **RETIRADO / FALSO 404** de `gsmg.io` (`MAPA_GSMG.html`, `id="urlblob"`). No volver a investigarlo.

**Las 6 sales son aleatorias** (Exp 2026-11-17): 47/48 bytes distintos, entropía 5.543, 0 derivaciones de 12 semillas conocidas, con los 3 resueltos como control.

## 3. La cadena del autor (verificada byte a byte)

```
Fase 2 (causality) ──► Fase 3
                         plano = 4090 B: 726 B de texto + ct_phase32 COMPLETO
                         reensamblado == ct_phase32.txt : True
                      ──► Fase 3.2 (jacquefresco+giveit…+heisenberg…)
                            plano = 2422 B en 3 zonas:
                              0..447    texto imprimible (charla del Arquitecto)
                              447..1986 monólogo CIFRADO: 1539 B, 26 símbolos
                              1986..2422  texto: los 149 dígitos + acertijo fubcd
                            + ct_p32_trailing COMPLETO (True)
                      ──► ct_p32_trailing  ◄── ABIERTO (último eslabón de la cadena)

página «theseedisplanted» ──► sopa de 1075 chars ──► ct_salphaseion  ◄── ABIERTO
                                  (NO está embebido en ninguna fase: llega de fuera)

ct_cosmic  ◄── ABIERTO, y no sale de ninguna de las dos ramas
```

## 4. M91 y el tablero VIC

| Nombre | Valor |
|---|---|
| `VIC_DIGITS` / `DIGITS_149` | los 149 dígitos de la cola de Fase 3.2 |
| tablero limpio del autor (22 letras) | `FUBCDORACLETHINGKYMVPS` — concatenación literal de las 4 palabras del acertijo (`FUBCD`+`ORACLE`+`THINGKY`+`MVPS`), sin `.` ni `.JQZXW`; la 2.ª `C` ocupa la celda `10` (no usada en los 149 dígitos, ya que `M91` usó siempre `5` para `C`) |
| tablero dCode (28 celdas) | `FUBCDORA.LETHINGKYMVPS.JQZXW` — **28 símbolos = las 28 celdas** de un checkerboard de 2 escapes; los dos `.` y `.JQZXW` son relleno añadido por los solvers para dCode.fr |
| escapes | **1 y 4**, de «One for one, four for one» |
| reparto (forzado) | fila 0 `FUBCDORA` en dígitos 0,2,3,5,6,7,8,9 · fila 1 `.LETHINGKY` en 10..19 · fila 4 `MVPS.JQZXW` en 40..49 |
| **`M91`** | `INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE` (91 letras) |
| | «IN CASE YOU MANAGE TO CRACK THIS THE PRIVATE KEYS BELONG TO HALF AND BETTER HALF AND THEY ALSO NEED FUNDS TO LIVE» |

**La longitud 91 está forzada por los escapes {1,4}, no por el reparto de letras.** Otras convenciones de escape dan 95, 97, 99, 128, 130, 133 o 135.

## 5. El monólogo del Arquitecto

| Nombre | Valor |
|---|---|
| `architect_full_monologue.txt` | 1539 chars, 26 símbolos |
| su origen | la zona media CIFRADA del plano de Fase 3.2 (`P32[447:1986]`), que mide 1539 B con 26 símbolos |
| frases que contiene | `returntothesourcecodes`, `temporarydissemination`, `thecodeyouhopefullycarry`, `reinsertingtheprimebasics`, `worthhundredfourty`, `sevenintertwinedpasswords`, `ciaobellao` |

## 6. Dianas del oráculo

| Nombre | hash160 | Dirección |
|---|---|---|
| HALF | `a9553269572a317e39f0f518cb87c1a0ee1dbae4` | `1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe` |
| LUCY (better half) | `4bc468447fe1b048ad030a2f9a125478eabc4ed6` | `17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa` |

## 7. Leyes del método (medidas, no supuestas)

1. **Las respuestas son referencias culturales EXTERNAS.** Medido: **0 de 8** palabras de la clave de Fase 3.2 aparecen en el texto de Fase 3. El autor da definiciones y acertijos; los nombres hay que reconocerlos fuera (Jacque Fresco, una cita de Alicia, el principio de incertidumbre).
2. **El IC no puede probar idioma.** Es función de los conteos y es invariante bajo reordenamiento: 5 barajados de los 436 tokens de `faed` dan `0.07429` dígito a dígito.
3. **Más bits de libertad que caracteres de salida = palabras garantizadas.** La celosía Viterbi de `dbbi` tiene `3^86·2^5 = 2^141.3` caminos para 9 caracteres: 15.7 bits por carácter.
4. **La criba PKCS#7 por azar es `Σ(1/256)^k, k=1..16 = 0.3921569 %`**, no `1/256`.
5. **El control positivo va DENTRO del barrido que se mide**, nunca al lado.

### Directivas de formato verificadas (`/(..., connected enf)`)

| Directiva | Dónde apareció | Regla exacta |
|---|---|---|
| `/(aaa, connected enf)` / `/(aa,connected enf)` | Fase 2 Parte 1 (`causality`) y 3 párrafos de `ct_phase3.txt` | Todo en **minúsculas**, **sin espacios** ni puntuación |
| `/(aBa, connected enf)` | Fase 2 Parte 6 (`0x736B...656854`) | **Mayúsculas/minúsculas mixtas** (conservar as-is), **sin espacios** |
| `/(aBa, connected not enf)` | Fase 2 Parte 7 (FEN `B5KR/.../3N1N2 b - - 0 1`) | **Mayúsculas/minúsculas mixtas** (conservar as-is), **mantener espacios** |

> En `ct_phase32.txt` (2.422 B) hay **0** directivas `/(...)` y **0** marcadores numerados (`1name`, `2name`, `3.`).

## 8. Las respuestas de las fases (sha256 recalculado al generar este fichero)

| Nombre | Long | sha256 | Trampas de formato |
|---|---|---|---|
| `PHASE1_ANS` | 53 | `5ac407837447fba2...` | minusculas, sin espacios |
| `PHASE2_ANS` | 9 | `eb3efb5151e62559...` | minusculas |
| `PHASE31_ANS` | 227 | `1a57c572caf3cf72...` | **5 trampas**: `causality` minuscula + `SafenetLunaHSM` CamelCase + `11110` + `0x` minuscula con el hex en MAYUSCULAS + FEN con el sufijo ` b - - 0 1` y sus espacios. Quitar cualquiera de las 5 rompe el hash (ablacion ejecutada 2026-11-17). |
| `PHASE32_ANS` | 62 | `250f37726d686293...` | minusculas; la trampa es la `s` interna de `heisenbergs` |
| `SALPH_ENTRY_PREIMAGE` | 59 | `89727c598b9cd1cf...` | **4 trampas**: todo MAYUSCULAS, sin espacios, sin el punto de `GSMG.IO` (`GSMGIO...`), concatenado directo con `1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe` y **sin salto de linea final** (con `\n` da `8784851d...`). |

Hex de `PHASE31_ANS` decodificado: `'sknab rof tuoliab dnoces fo knirb no rollecnahC 9002/naJ/30 semiT ehT'` (el titular de las Times **escrito al reves**).

### Salto Decentraland (`HASHTHETEXT`) -> SalPhaseIon (verificado)

- `HASHTHETEXT` es la **instruccion** (sha256 `5968dc5e...`), no la preimagen.
- **Preimagen exacta verificada** (59 chars, fuente `hj_docs_WALKTHROUGH.md` sec. 7.5): `GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe`
- `sha256(SALPH_ENTRY_PREIMAGE)` = **`89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32`** (exacto).

## 9. El plano de `ct_phase32.txt` (2.422 B) en 3 zonas

| Nombre | Offset | Long | Contenido |
|---|---|---|---|
| `ZONA_A` | `0..447` | 447 B | Preambulo del Arquitecto; acaba en "One for one, four for one" = los **escapes VIC 1 y 4** |
| `ZONA_B` | `447..1986` | 1539 B | Bloque EBCDIC + Beaufort, clave **`THEMATRIXHASYOU`** (periodo L=15). Su plano es `architect_full_monologue.txt` |
| `ZONA_C` | `1986..2422` | 436 B | `\r\n\r\n` + `VIC_DIGITS` (149) + `\r\n\r\n` + el acertijo (145 B) + `\r\n\r\n` + `ct_p32_trailing` completo (96/96 B) |

**Zona B verificada por ida y vuelta (2026-11-17):** forma `n = (p - k) mod 26`, clave
`THEMATRIXHASYOU`, periodo 15 medido **sin suponer el alfabeto** (100 % de consistencia en
L=15; L=13 da 10,03 % y L=16 da 8,88 %). Cifrar el monologo reproduce la Zona B **byte a
byte: 1539/1539**. No hay bytes ocultos ni esteganografia en ese bloque. Alfabeto cifrado
deducido, numeros 0..25: `2f 3a 60 cc cf ce cd c8 cb ca c9 f8 3f 3e 5f 25 2c f6 d1 c7 c5 c3 c1 c0 5b c2`

### Los codigos VIC que NUNCA se usan

De los 28 codigos del tablero, los 149 digitos usan solo **21**. Ausentes con **0 apariciones**:
`10(.)`, `44(.)`, `45(J)`, `46(Q)`, `47(Z)`, `48(X)`, `49(W)`: los dos puntos de relleno y las
5 letras menos frecuentes del ingles. `M91` usa 21 letras distintas: `ABCDEFGHIKLMNOPRSTUVY`.
**Cualquier hipotesis sobre un "residuo .JQZXW" persigue letras que el autor no codifico.**

## 10. `puzzle.png`

| Dato | Valor |
|---|---|
| tamano | 29931 B |
| sha256 | `38125bbdf1ea58b9...` |
| dimensiones | 1048x1556 px |
| colores distintos | 453 |
| los 6 mas frecuentes | `#000000` x531050, `#FFFFFF` x500585, `#F5F5F5` x422912, `#3F48CC` x83700, `#FFF200` x50400, `#ED1C24` x15705 |

> El conteo de celdas 14x14 (86/85/15/9/1) y la espiral de 192 bits estan establecidos en el
> MAPA y **no se recalculan aqui**: dependen de la regla de muestreo por celda completa.

## 11. Lo que este fichero NO afirma

- **`S91_A/B/C`**: en los scripts salen asignados a `"matrixsumlist"`, pero su definicion como
  invariante de 91 chars no se pudo verificar. No los uses desde aqui.
- **La preimagen de `89727c59`**: ya verificada con `assert` en la seccion 8 (`SALPH_ENTRY_PREIMAGE`).
- **El "Why" de los puntos suspensivos de la Zona A**: es conjetura de lectura, no medicion.
  `THEMATRIXHASYOU` si esta verificado, pero como clave de la Zona B, no como lectura de los `...`.
