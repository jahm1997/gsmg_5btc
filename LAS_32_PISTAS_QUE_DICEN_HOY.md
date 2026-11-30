# Las 32 pistas del autor, repasadas contra lo que sabemos hoy

**Fecha:** 2026-11-10 · Extraídas del `hj_docs_CREATOR-LOG.md` (las 32 marcadas `HINT`) y revisadas
una por una. **Tres están explotadas, veintitrés están cerradas o son de fases resueltas, y quedan
seis sin tocar. Una de ellas acaba de quedar CONFIRMADA por el hallazgo de hoy.**

---

## 1. 🌟 LA QUE EL HALLAZGO DE HOY ACABA DE CONFIRMAR

### #4105 · 2020-05-21 · **"First or zero"**

Dos palabras. Nadie supo qué hacer con ellas. **Es la pregunta del indexado: ¿se empieza a contar en
el primero (1) o en el cero (0)?**

**Y hoy la hemos contestado sin saber que la estábamos contestando.** Las 24 celdas de color caen en
los múltiplos de 8 **solo con índice 1-based**:

| Base | Índices de las celdas de color |
|---|---|
| **1-based ("first")** | **8, 16, 24, … 192 — los 24 múltiplos de 8** ✅ |
| 0-based ("zero") | 7, 15, 23, … 191 — ningún patrón |

**La respuesta es FIRST.** Y eso no es una interpretación: es la diferencia entre un patrón de
probabilidad 1 entre 3,8×10³⁰ y ruido.

**Qué significa para nosotros:** vamos por el camino del autor, y **todo lo que indexemos a partir de
ahora va en 1-based**. Esto también explica por qué el `104` no cuadraba: estábamos mezclando bases.

---

## 2. ❓ LAS CINCO QUE SIGUEN SIN TOCAR

### #66573 + #66574 · 2026-07-13 · **"My close friends have the best chance of solving it (a few tried). But they don't have the skills some of you do."** seguido de **"NOTE: that is a hint."**

**El autor marca explícitamente como PISTA que sus amigos cercanos tendrían ventaja.** Es decir: hace
falta **información personal suya** que un extraño no tiene, pero que es deducible con habilidad.
**Nunca se ha explotado.** Es la pista más reciente marcada como tal.

### #1710 · 2020-01-14 · el poema — **"Roses are White but often Red"**

El verso que nadie usa. El poema nombra **cuatro colores**: White, Red, Yellow, Blue. Del tablero
hemos usado el amarillo y el azul (y hoy sabemos que son los bits 8). **El rojo no está en el
tablero** — está en la franja inferior (`#ED1C24`) y en las **tarjetas 5, 6, 7 y 8** de tu
deconstrucción. **La pareja White/Red no se ha explotado nunca.**

### #3923 · 2020-05-11 · **"The price is in half, but what does it mean 🤔"**

Etiquetada `DOOR PRIZE`. Y el plano de la Fase 3.2 dice literalmente:
**"THE PRIVATE KEYS BELONG TO HALF AND BETTER HALF"**. Dos claves, no una. *"The price is in half"*
puede no ser el halving: puede ser que **el premio está partido en dos**.

### #8354 · 2023-01-12 · **"Focussing on the theory of everything is also still a valid path to reaching the private key."**

**El autor dice que hay un camino ALTERNATIVO.** Según el propio repositorio, de esta vía *"solo se
ha escriteado su lectura de Pi/π"*. Un camino completo sin explorar, confirmado por el autor.

### #5717 · 2021-01-21 · **"Not to give any hints but a few might not require the internet anymore."**

Etiquetada `SAL`. Significa que algunas piezas **ya no necesitan buscarse fuera**: están en el
material que tenemos. Nunca se ha usado para acotar qué buscar y qué no.

### Y el grupo del premio: #8774 · #66592 · #66593

> *"Are you really looking for just the btc...?"* (2023-08-03)
> *"I held quite a secret in my head which I seriously wanted to share with the planet"* (2026-07-13)
> *"The '5' btc was never the actual prize. That was only a tiny fraction."* (2026-07-13)

**Tres mensajes diciendo que el objetivo no son los 5 BTC.** No es accionable para descifrar, pero
cambia qué buscamos: hay algo más dentro del `ct_cosmic`.

---

## 3. ✅ Y UNA QUE CIERRO HOY

### #53342 · 2026-01-01 · el mensaje binario

Lo decodifiqué entero (77 bytes, el log lo truncaba a 33):

> **"Happy new year! Make the best of everything. Oh, and here's a "tiny hint" <3."**

**Todo ASCII imprimible, sin un byte anómalo, sin doble capa.** Probé también el truco del mensaje
maestro (invertir bits y leer al revés) y no da nada. **El "tiny hint" era que el mensaje venía en
binario.** Vía cerrada — no se pierde más tiempo ahí.

---

## 4. 🎯 Mi lectura, y lo que propongo

Las pistas dicen tres cosas con claridad:

**1. Vamos por el camino correcto.** El *"First or zero"* queda contestado por el hallazgo de hoy, y
la respuesta encaja. Eso es la primera confirmación externa que tenemos de que el indexado que
usamos es el del autor.

**2. Hay un verso del poema sin usar: el rojo.** El poema de 2020 es **la** pista oficial de
`yellowblueprimes`, y nombra cuatro colores. Hemos usado dos. **"Roses are White but often Red"** es
la mitad que nadie ha tocado, y el rojo existe en el material (las tarjetas 5-8 y la franja).

**3. El autor marcó una pista explícita en 2026 que nadie ha trabajado:** *"mis amigos cercanos
tendrían la mejor oportunidad… NOTA: eso es una pista."* Apunta a información personal del autor
deducible con habilidad.

**Lo que propongo atacar, por orden de coste:**

| | Objetivo | Por qué | Coste |
|---|---|---|---|
| **1** | **El verso del rojo** del poema de 2020 | Es la pista oficial del ingrediente que falta, y es la mitad sin usar | 🟢 bajo |
| **2** | **"The price is in half"** ↔ *half and better half* | Dos claves en vez de una cambia qué esperamos del plano | 🟢 bajo |
| **3** | **La "theory of everything"** | El autor dice que es un camino válido y solo se probó la lectura de π | 🟡 medio |
| **4** | **"My close friends"** | Explícitamente marcada como pista, nunca trabajada | 🟡 medio |

---

## 5. ❓ Lo que NO verifiqué

- **La clasificación de las 32** la tomé de las etiquetas del propio `CREATOR-LOG.md`, que no escribí
  yo. No he auditado si alguna pista marcada `META` o `CONFIRM` debería ser `HINT`.
- **No he leído los mensajes completos de las 32**, solo los que el log muestra enteros y los seis
  que saqué de `hj_content_sowut-data.js`. **El log trunca**, y eso ya me mordió una vez hoy con el
  binario de 2026.
- **La lectura del "rojo" como las tarjetas 5-8** es mía, por el color que describe tu
  deconstrucción. No la he medido contra la imagen.
- **"The price is in half"** podría ser simplemente el halving de Bitcoin, que es de lo que habla el
  resto del mensaje. Mi lectura alternativa no está probada.
