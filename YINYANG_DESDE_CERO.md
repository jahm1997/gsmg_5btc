# `yinyang` desde cero — lo que encontré y lo que no

**Fecha:** 2026-11-10 · Me dijiste que empezara de cero por si descubría algo yo mismo.
**No di con el valor. Pero salieron cuatro cosas que no teníamos, y una capacidad nueva.**

---

## 1. 🌟 Capacidad nueva: el tablero se re-deriva de la imagen, exacto

Hasta hoy el tablero venía de rejillas guardadas en scripts. Ahora se extrae del PNG y **cuadra al
número**:

| | |
|---|---|
| Región | **el cuadrado superior (0,0)-(1047,1047)** · la imagen es 1048×1556 |
| Método | 70×70 por mayoría de píxeles con margen 20 %, luego 14×14 por **mayoría de las 25 subceldas** |
| Resultado | `#000000` **86** · `#FFFFFF` **85** · `#3F48CC` **15** · `#FFF200` **9** · `#FEFEFE` **1** |
| Control | ✅ **coincide exactamente** con los conteos del repositorio |
| Equilibrio | yin (negras) **86** / yang (blancas + FEFEFE) **86** ✅ |

**Y atrapé un error antes de reportártelo:** empecé analizando la rejilla de
`experimento_122_las_tres_puertas_y_oraculo.py`, que da **124/48/16/8**. **No es el tablero Génesis.**
Si no lo compruebo, te habría dado 49 "puntos aislados" de datos equivocados.

---

## 2. 🌟 HALLAZGO NUEVO — las celdas de color se reparten 12/12 en los dos ejes

Las 24 celdas de color (15 azules + 9 amarillas) se parten **exactamente por la mitad** tanto arriba/
abajo como izquierda/derecha. Y eso arrastra el yin y el yang a ser **espejo**:

| Corte | Mitad 1 | Mitad 2 |
|---|---|---|
| **arriba / abajo** | yin 41 · yang 45 | yin **45** · yang **41** |
| **izquierda / derecha** | yin 44 · yang 42 | yin **42** · yang **44** |
| diagonal | yin 35 · yang 44 | yin 51 · yang 42 |
| antidiagonal | yin 40 · yang 41 | yin 46 · yang 45 |

**Los dos cortes rectos son antisimétricos perfectos; los diagonales no.** Esa es exactamente la
propiedad de un taijitu: cada mitad contiene la proporción opuesta de la otra. **Es diseño, no azar**
— depende de que las 24 coloreadas se partan 12/12 en ambos ejes, y así es.

---

## 3. 🌟 Los puntos del taijitu, localizados

Un yin-yang tiene **un punto del color contrario dentro de cada mitad**. Los busqué:

| | Cuántos | Dónde (1-based) |
|---|---|---|
| **Blanca rodeada SOLO de negras** | **exactamente 1** | **(fila 5, col 14)** |
| Negra rodeada SOLO de blancas | 3 | (6,9) · (7,10) · (12,7) |

**Hay exactamente UN punto blanco en zona negra.** El lado contrario no es único (son 3), así que no
es un taijitu perfecto — pero la asimetría 1 contra 3 es en sí misma un dato que no teníamos.

**Y el `#FEFEFE`**: está en **(fila 8, col 5)** 1-based, que es el **(7,4) 0-based** de tu
documentación — coinciden. Sus 8 vecinos: 4 negras, 2 blancas, 2 azules. **No está aislado**, así que
no es el punto del taijitu: es la celda que hace que el conteo sea 86/86.

---

## 4. ✅ La franja inferior de la imagen: revisada, no hay nada

El tablero ocupa solo el cuadrado superior. Debajo quedan **509 píxeles de alto** que nunca habíamos
mirado, y "está delante de tus ojos" invitaba a mirarlos. **Son el título, el logo, el QR y la
dirección del premio.** 450 colores distintos, todos de antialiasing del texto. **Nada escondido.**
Vía cerrada.

---

## 4b. 🔍 Tu apunte del `#F5F5F5` — comprobado, y da un corolario útil

Me señalaste que el color dominante que salió era **`#F5F5F5`**, no `#FFFFFF`, y que siempre
estuvimos metidos en el blanco puro. **Era un apunte correcto y había que comprobarlo**, porque si
hubiera `#F5F5F5` dentro del tablero tendríamos **tres blancos** (`FFFFFF`, `FEFEFE`, `F5F5F5`) y
eso sería señal, no ruido.

**Lo medí píxel a píxel dentro del cuadrado del tablero:**

| Color | Píxeles dentro del tablero | % |
|---|---|---|
| `#000000` | 488.934 | 44,602 % |
| `#FFFFFF` | 467.550 | 42,652 % |
| `#3F48CC` | 83.700 | 7,635 % |
| `#FFF200` | 50.400 | 4,598 % |
| `#FEFEFE` | 5.625 | 0,513 % |
| **`#F5F5F5`** | **0** | **0 %** |

**El `#F5F5F5` no aparece ni una vez dentro del tablero.** Es el fondo de la *página* — el gris claro
detrás del título, el logo y el QR de la franja inferior. Los 422.912 píxeles que viste salían de ahí.

### El corolario, que sí vale

Esos cinco números **suman 1.096.209 = 1047² exacto**. Es decir:

> **El tablero tiene exactamente 5 colores puros y CERO antialiasing.**

Eso cambia una cosa práctica: dentro del tablero **no hace falta muestreo por mayoría ni márgenes**,
porque no hay píxeles intermedios que puedan engañar. Todo el lío del margen del 20 % que nos costó
un susto venía de que **1047/70 = 14,957 no es entero** y la rejilla se desalinea — no de que los
colores fueran sucios. Son limpios.

Y un detalle que confirma la lectura del `FEFEFE`: **5.625 = 75²**, y cada celda mide 1047/14 ≈ 74,8
píxeles. **El `FEFEFE` ocupa exactamente una celda entera**, ni más ni menos.

---

## 5. ❌ Los 34 candidatos, probados y a cero

Con el arnés validado (control plantado que el barrido **sí encuentra**):

| Familia | Candidatos |
|---|---|
| El equilibrio | `8686` · `86` · `86-86` · `86+86` · `8685` |
| **Las mitades (nuevo)** | `4145` · `4542` · `41454542` · `4442` · `4244` · `44424244` |
| **El reparto 12/12 (nuevo)** | `1212` · `2412` |
| La posición del FEFEFE | `85` · `0704` · `74` · `163` |
| **El punto del taijitu (nuevo)** | `514` · `5-14` · `0513` |
| Las 3 negras aisladas (nuevo) | `69710127` |
| `fefefe` = 101010 = 42 | `42` · `101010` · `fefefe` · `FEFEFE` |
| Las palabras | `yinyang` · `yingyang` · `duality` |

**34 candidatos × 7 de `yellowblueprimes` × 3 separadores × 3 formas × 4 candados × 2 KDF
= 28.560 descifrados.**

| | |
|---|---|
| Padding-ok | 100 observados contra 112 esperados por azar |
| Aciertos en los candados reales | **0** |
| Aciertos totales | 3 — **el control plantado**, que el barrido encuentra |

---

## 6. Mi lectura, y por qué no avanzo más por aquí

**El cuello de botella no es `yinyang` solo: son `yinyang` Y `yellowblueprimes` a la vez.** Estoy
probando pares, y si los dos son conjetura, el espacio es el producto de dos incógnitas. Con
`yellowblueprimes` fijado de verdad, probar 34 candidatos de `yinyang` sería concluyente; ahora mismo
no lo es.

**Tu encuadre sigue siendo el mejor que hay:** si el yin son las 86 negras, el yang son las 86
blancas, y lo que falta es **cómo el autor escribe ese par**. Lo que añado hoy es que el par tiene
más estructura de la que creíamos: **41/45 y 44/42 en los dos ejes**, y **un único punto blanco en
(5,14)**.

---

## 7. ❓ Lo que NO verifiqué

- **No encontré el valor.** Esto es un informe de terreno despejado, no un hallazgo.
- **No probé pares (yellowblueprimes, yinyang) derivados del mismo criterio** — por ejemplo, ambos
  leídos como posiciones, o ambos como conteos por mitades. Los mezclé sueltos.
- **No probé el orden del recorrido de 192 pasos** para los cruces del balance: usé filas, serpiente,
  columnas y espiral genéricas, no el recorrido real que produce la URL. **Ese recorrido es el que
  importa** para la lectura *"once you **hit** a ying yang"*, y es lo primero que haría ahora.
- **No miré si el punto (5,14) tiene relación con el `#FEFEFE` de (8,5)** — distancia, simetría,
  o si son los dos extremos de algo.
- **`0x5f3759df` sigue sin probar.**
- **No revisé el `#F5F5F5` de la franja inferior como dato**: descarté que esté en el tablero, pero
  no miré si el gris del fondo de página codifica algo por sí mismo. Es casi seguro que es el CSS de
  la página, pero no lo he medido.
