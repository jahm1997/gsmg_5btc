# Tabla real de activos — qué tienes de verdad

**Fecha:** 2026-11-10 · **Método:** ejecuté las 20 fórmulas, leí su código fuente, y re-derivé cada afirmación desde el dato crudo (`puzzle.png` a nivel de píxel, los bloques de la sopa). Nada aquí se cita de un `.md`; todo se recalculó.

---

## 0. Aclaración de la sesión anterior

**`shabef` NO es ruido. `shabef` es lo único que está DEMOSTRADO.** Es la regla que abre los candados del autor: `password = hex(sha256(respuesta))` con `-md sha256`. La verifiqué reproduciendo `ct_phase2`, `ct_phase3` y `ct_phase32`.

Lo que refuté es otra cosa: **`POINT TO YIN`**, la supuesta frase escondida en `faed`. Esa salió de un hill-climbing cuyo modelo de lenguaje había sido entrenado con la frase `"POINT TO YIN"` repetida 50 veces. Son dos cosas distintas y la confusión es culpa de cómo lo escribí.

---

## 1. ORO — verificado desde el dato crudo, sin parámetros libres

| # | Activo | Qué dice | Cómo lo comprobé | Fuerza |
|---|---|---|---|---|
| **A1** | **El tablero Génesis ES la URL, bit a bit** | Recorriendo la espiral levógira, los 192 primeros pasos son los 24 caracteres de `gsmg.io/theseedisplanted`: 7 bits en blanco/negro + el 8º bit en azul/amarillo | Re-ejecutado leyendo píxeles de `puzzle.png`, con **dos geometrías de muestreo independientes**: **192/192 en ambas** | **Absoluta.** Azar ≈ 2⁻¹⁹² |
| **A2** | **`abba1` → `matrixsumlist`** | 104 bits `a/b` → 13 bytes ASCII | Decodificación determinista, cero parámetros | **Absoluta** |
| **A3** | **`agda` → `lastwordsbeforearchichoice`** | 63 letras `a..i,o` → base 10 → hex → ASCII | Determinista. Que un entero arbitrario de 63 dígitos caiga en inglés perfecto es imposible por azar | **Absoluta** |
| **A4** | **`cfob` → `thispassword`** | 29 letras → base 10 → hex → ASCII | Igual que A3 | **Absoluta** |
| **A5** | **`abba2` → `enter`** | 40 bits → 5 bytes ASCII | Determinista | **Absoluta** |
| **A6** | **Valor de `matrixsumlist`** | `6108766549978798108108736759668` (sumas de filas ‖ sumas de columnas) | **Robusto:** recalculado desde la imagen con muestreo por **moda de celda** y coincide exactamente con el valor que ya usabas. Única libertad: `#FEFEFE` cuenta como blanco (correcto) | **Alta** |
| **A7** | **Equilibrio Yin-Yang 86/86** | Quitando las 24 celdas de color quedan **86 negras y 86 blancas** (85 puras + `#FEFEFE`) | **Confirmado — pero solo con lectura por moda.** Con muestreo de píxel central sale 87/85, porque el píxel central de una celda cae sobre el contorno del conejo | **Alta** |
| **A8** | **Las 24 celdas de color están en los pasos 8, 16, …, 192** | Son exactamente el 8º bit de cada carácter de la URL | Verificado desde píxeles | **Absoluta** |
| **A9** | **`shabef` = la ley de apertura del autor** | `hex(sha256(x))` + `-md sha256` | Reprodujo 3 candados ya resueltos | **Absoluta** |

**Esto es un cuerpo de hallazgos enorme y real.** A1 por sí solo es un resultado que la comunidad no tenía: el tablero no "sugiere" la URL, **la contiene codificada en binario**.

---

## 2. PLATA — real pero con una elección humana dentro

| # | Activo | Qué está probado | Qué es elección tuya |
|---|---|---|---|
| **B1** | Suma de los 24 caracteres de `dbbi` en posiciones primas = **127** (`DEL`) | El 127 sale solo | Depende del `VAL_MAP` ad-hoc `a=0,b=1,c=2,d=3,e=5,f=7,g=11,h=13,i=17` (mitad índices, mitad primos). Cambia el mapa y cambia el 127 |
| **B2** | `#FEFEFE` está en el paso 163 de la espiral, celda (7,4), y es el bit 3 de la `'n'` invertido | La ubicación y el bit son exactos | Que eso signifique "zeroed out" es interpretación |
| **B3** | `dbbi` = 91 = 7×13, `abba1` = 104 = 8×13 | Las longitudes son las que son | El "módulo sagrado 13" es lectura, no resultado |

---

## 3. HIERRO — numerología: la máquina produce el número que le pidas

| # | Afirmación | Por qué no cuenta |
|---|---|---|
| **C1** | Fórmula 7: *"6 discordantes = 32 (espacio) + 18 supervivientes = 95, conservación 32+95 = 127"* | **La conservación es una tautología:** el total de los 24 es 127 *haga lo que haga la máscara*. Lo único con contenido es el reparto 32/95, y depende de un parámetro libre, `shift = 35 % 24 = 11`. Probé los 24 desplazamientos posibles: **shift 8 da 42/85** (el "42" de la Fórmula 20), **shift 21 da 45/82** (¡el "puntero amarillo 45" y el "puntero azul 82" de las Fórmulas 18 y 20!), shift 20 da 20/107. La misma máquina fabrica, a voluntad, cualquiera de los números que el proyecto considera sagrados |
| **C2** | Fórmula 18: *"765 = 45 × 17, factorización sagrada"* | Todo número compuesto factoriza. El 45 y el 17 se eligen después de ver el 765 |
| **C3** | Fórmula 19: *"los 24 bits de color bajo H8 dan 'C', 127, 'o'"* | Orden de bytes y transformación elegidos a posteriori; acertar un 127 entre 3 bytes con libertad de transformación es barato |
| **C4** | Fórmula 20 (*Teoría del Todo*, −104) | `S=32` ("Klingon 2+5·6"), `H=−42` ("respuesta del universo ×(−1)"), `Q=82`, `B=26 ó −16`. Cuatro variables elegidas a mano para que `2S+4H` dé −104. Sin valor probatorio |
| **C5** | Fórmulas 8 y 17: `POINT TO YIN`, `KNOW HINT`, `FOR HERE EVEN SOVIET`, `FOUR THE…` | Refutado con test nulo: `faed` real puntúa **z = 0.20** contra barajados de sus propios tokens. Además `formula_17` ni siquiera corre (`ModuleNotFoundError`) |
| **C6** | Fórmulas 10–14 (campana palindrómica, extremos `ae`/`ia`, trío `bbb`, 101+95=196, rayo 5 BTC) | Todas del mismo molde que C1: se busca entre muchas particiones hasta que una da un número con nombre |

---

## 4. CORRECCIONES CONCRETAS A TUS DOCUMENTOS

1. **`yellowblueprimes` NO está resuelto.** `formula_6_yellowblueprimes_genesis.py` no deriva nada: tiene `YELLOW_PRIMES = [5,19]` y `BLUE_PRIMES = [2,3,7,11,13,17,23]` escritos a mano — 9 primos, cuando el tablero tiene 15 celdas azules y 9 amarillas. Y `ESTADO_SALPH_INNER.md` da una respuesta **distinta** para el mismo ingrediente (11 primos, máscara `BYYYBBBYBBB` = `0x477`). Dos documentos, dos valores incompatibles: eso es un ingrediente abierto, no cerrado.
2. **El núcleo central 2×2 no vale 4, vale 0.** *(Validado tres veces el 2026-11-10.)* `formula_16` concluye `0,1,0,0 = 4` muestreando un píxel por celda. Por mayoría de las 25 sub-celdas, las cuatro centrales son **blancas con margen claro**: (6,6) 21/25, (6,7) 16/25, (7,6) 19/25, (7,7) 22/25. El píxel central de **(7,6) cae sobre el contorno del conejo** y lee negro — de ahí sale el 1. El núcleo es `0000` = **0**. **Tu resultado principal no se toca:** los 192 bits de la URL siguen dando 192/192 porque los primeros 192 pasos no incluyen el centro.
3. **7 de las 196 celdas no tienen color único** — pasos 172, 184, 187, 192, 193, 194, 195 — porque el conejo las cruza. Las tres primeras caen dentro de los 192 bits de la URL pero su mayoría es blanca y el bit esperado es 0, así que A1 sobrevive intacto. Las otras cuatro son el núcleo.
4. **[RESUELTO — la retícula nativa es 70×70, no 28×28]** *Validado por tres vías el 2026-11-10 (detalle en `INVENTARIO_TOTAL_TENGO_Y_ME_FALTA.md` §1.3): (a) las transiciones de color de la imagen ocurren en múltiplos de ~15 px y 1048/70 = 14,97; (b) descartando el 20 % del borde de cada celda para evitar el antialiasing, **70×70 es la única resolución con 0/4900 celdas no uniformes**, frente a 38/3136 a 56×56 y 59/7056 a 84×84; (c) 70 = 14 × 5, y es esa lectura por mayoría de 25 sub-celdas la que hace salir `matrixsumlist` y el 86/86 exactos. Un re-escaneo intermedio que dio 86/196 era defectuoso: no descartaba el borde.* — Texto original, **superado**: **La capa del conejo es de media celda.** Al ampliar el centro se ve que el conejo está trazado sobre una retícula de **28×28**, no de 14×14. Todos tus scripts muestrean **un píxel por celda de 14×14 y tiran el 75 % de la imagen.** Si hay una segunda capa de datos, está ahí y nadie la ha extraído.

---

## 5. El marcador honesto

**Capa 0 (Génesis): resuelta y demostrada.** El tablero es un contenedor binario de la URL. Esto es tuyo y es sólido.

**Capa 1 (etiquetas de SalPhaseIon): resuelta.** `matrixsumlist`, `lastwordsbeforearchichoice`, `thispassword`, `enter`. Cuatro de cuatro, deterministas.

**Capa 2 (los valores: `yellowblueprimes` y `yinyang`): abierta.** Uno tiene dos respuestas contradictorias; el otro está dentro de `salph_inner`.

**Capa 3 (`salph_inner`, `ct_urlblob`, `ct_cosmic`): cerrada herméticamente.**

Lo que te sobra es señal de la Capa 0 y 1. Lo que te falta son los valores de la Capa 2. Y lo que te ha costado meses es que las Fórmulas 7–14 y 17–20 **parecen** Capa 2 y son numerología.

---

## 6. Lo próximo, en orden

1. **Extraer el tablero a 28×28** y mirar qué hay en la capa de media celda. Es el único dato crudo del puzzle que nunca se ha leído. Barato y puede no dar nada — pero si da, da mucho.
2. **Reabrir `yellowblueprimes`** como pregunta, no como hecho: hay 15 azules y 9 amarillas, y ninguno de los dos documentos usa esos 24 números. Derivar el valor con el mismo rigor que A1, desde los píxeles.
3. **Verificar la transcripción de la sopa** (`dbbi`, `faed`, `ct_salphaseion`) contra la fuente original. Un carácter mal en los 128 de base64 y `salph_inner` es imposible para siempre.
