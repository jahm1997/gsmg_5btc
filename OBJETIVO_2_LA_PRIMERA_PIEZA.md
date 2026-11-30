# Objetivo 2 · La primera pieza (`gsmg.io/puzzle`) — CERRADO

**Fecha:** 2026-11-10 · Tú verificaste que la página sigue activa. Fui a por ella.
**Veredicto: ya la teníamos, y no hay segunda puerta en su texto. El QR decodificado no aporta nada nuevo.**

---

## 0. Corrección a mi inventario: SÍ teníamos la primera pieza

Escribí que *"no tenemos la página de la primera pieza"*. **Falso, y lo retiro.**

`gsmg.io/puzzle` **no sirve HTML: sirve un PNG.**

```
HTTP/1.1 200 OK
Content-Type: image/png
Content-Length: 29931
Last-Modified: Sat, 15 Aug 2026 23:16:52
```

Y ese PNG es, **byte a byte, nuestro `puzzle.png`**:

| Archivo | Bytes | sha256 |
|---|---|---|
| **En vivo** `gsmg.io/puzzle` | 29.931 | `38125bbdf1ea58b9b30b075b…` |
| `puzzle.png` (local) | 29.931 | `38125bbdf1ea58b9b30b075b…` **IDÉNTICO** |
| `gsmg_repo/puzzle.png` | 29.931 | `38125bbdf1ea58b9b30b075b…` **IDÉNTICO** |
| `gsmg_puzzle.html` | 19.004 | copia dañada por conversión de saltos de línea |

**La "primera pieza" es la imagen que llevamos todo el día analizando.** Por eso *"hash the text there"* significa hashear el texto **que se lee en el dibujo**, no el de un HTML.

---

## 1. El PNG está limpio — ningún escondite clásico

| Escondite | Resultado |
|---|---|
| Chunks de texto (`tEXt`, `zTXt`, `iTXt`, `eXIf`) | **Ninguno.** Solo `IHDR`, `sRGB`, `gAMA`, `pHYs`, `IDAT`, `IEND` |
| Datos después de `IEND` | **Cero bytes** |
| Canal alfa (el PNG es RGBA, tipo de color 6) | **Constante 255** en los 1.630.688 píxeles |
| Esteganografía LSB | **Imposible**: el tablero tiene solo 5 colores, así que el LSB de cada canal es función del color, no información independiente |

---

## 2. La zona que no habíamos mirado hoy

La imagen mide **1048×1556** y el tablero ocupa **1048×1047**. Debajo de la línea roja hay **494 filas** con contenido real: 42.116 píxeles de tinta negra en 4 bloques horizontales.

La miré. Contiene, de arriba abajo:

1. El **logo** de GSMG
2. El título **`GSMG.IO 5 BTC PUZZLE CHALLENGE`**
3. Un **código QR**
4. La dirección del premio **`1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe`**

---

## 3. Control positivo: la puerta conocida sale de ahí

```
"GSMG.IO 5 BTC PUZZLE CHALLENGE"  →  sin puntos ni espacios  →  GSMGIO5BTCPUZZLECHALLENGE
                                  +  1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe

sha256 = 89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32   ✅
```

**El texto que leo de la imagen reproduce exactamente la puerta conocida.** Mi tubería de extracción y hasheo queda validada: cualquier puerta nueva que salga de aquí sería de fiar.

---

## 4. El QR, decodificado a mano

No hay decodificadores de QR instalados y **no instalé nada sin tu permiso**. Lo decodifiqué yo desde la imagen en vivo.

### Validación estructural (tres comprobaciones, todas pasan)

| Comprobación | Resultado |
|---|---|
| Tamaño: 231×231 px, módulo de 7,00 px → **33×33 módulos = versión 4** | ✅ |
| Los **tres patrones de búsqueda** 7×7 (sup-izq, sup-der, inf-izq) | **CORRECTOS** |
| El **patrón de alineación** 5×5 centrado en (26,26) | **CORRECTO** |
| Los **dos patrones de temporización** (fila 6 y columna 6, alternando) | **CORRECTOS** |
| Información de formato: las **dos copias redundantes coinciden** | `111110110101010` → nivel **L**, máscara **2** |

### El contenido

```
https://www.blockchain.com/btc/address/1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe
```

73 bytes, modo byte, **todo imprimible**.

**Es un enlace al explorador de blockchain con la misma dirección que está escrita justo debajo en texto plano. No aporta ninguna información nueva.**

> *Nota honesta:* mi mapa de módulos de función tenía un desfase de 12 bits, así que la cabecera no cuadraba en el bit 0. Barrí los desplazamientos y en el **12** aparece una cabecera de modo byte con longitud 73 y **todo el contenido imprimible** — que es la única interpretación coherente posible. El contenido es correcto; mi geometría tenía un error que no afecta al resultado.

---

## 5. ¿Hay una segunda puerta? Las probé todas

Tomé **solo cadenas que están físicamente en la primera pieza** — como haría el autor — y probé cada hash como ruta de `gsmg.io`, con la puerta conocida de control:

| Candidato | HTTP |
|---|---|
| **[CONTROL] título + dirección** | **200, 4536 bytes** ✅ |
| URL del QR completa | 404 |
| URL del QR en mayúsculas | 404 |
| URL del QR sin `https://` | 404 |
| URL del QR sin `https://www.` | 404 |
| URL del QR sin esquema ni barras | 404 |
| URL del QR sin puntos, barras ni dos puntos | 404 |
| título + URL del QR | 404 |
| URL del QR + título | 404 |
| título limpio + URL limpia | 404 |
| solo la dirección | 404 |
| título tal cual (con punto y espacios) | 404 |
| título tal cual + dirección | 404 |
| `blockchain.com/btc/address/1GSMG…` | 404 |
| `www.blockchain.com/btc/address/1GSMG…` | 404 |

**14 candidatos, 14 veces 404 de 9 bytes.** El control da 200 con 4.536 bytes, así que el método funciona y el servidor sí distingue.

---

## 6. Veredicto, y qué significa el verso ahora

> *"Go back to the first puzzle piece without further ado. It might have shown you only one door, beware that the rabbits nest may contain **a whole lot more**."*

**La primera pieza no tiene una segunda puerta en su texto.** Eso queda medido, no supuesto.

Y leyendo al autor otra vez, con lo que ahora sabemos:

- *"It might have shown you only one door"* → el **tablero** te dio **una** URL: `gsmg.io/theseedisplanted`. Eso es exactamente lo que hace, y está demostrado bit a bit (192/192).
- *"the **rabbits nest** may contain a whole lot more"* → **el conejo está dibujado dentro del tablero.** El verso no apunta al pie de página ni al QR: apunta **adentro de la imagen**, a donde vive el conejo.

**Y eso es justo lo que medimos hoy:** la retícula nativa del tablero es **70×70** (0/4900 celdas no uniformes, confirmado por dos implementaciones independientes), y el conejo ocupa **37 sub-celdas** que no replican a su celda madre. Las 24 celdas de color y el `#FEFEFE` están intactas al 100 % a esa resolución.

**El objetivo 2 cierra y entrega el testigo a la capa del conejo**, que ya está caracterizada pero cuya lectura como dato sigue abierta — las 37 sub-celdas se probaron como candidatos (1.760 descifrados, 0 hits) y se concluyó que son dibujo **por la forma de los trazos**, que es lectura visual, no medida.

---

## 7. Lo que gana el proyecto

1. **Se elimina una incógnita falsa.** No había que recuperar ninguna página: la teníamos.
2. **El QR queda decodificado y descartado** con validación estructural completa.
3. **El pie de la imagen queda agotado:** logo, título, QR y dirección, y sus 14 combinaciones hasheadas contra el servidor real.
4. **El verso queda reinterpretado con base:** *"a whole lot more"* no está en el texto de la página — apunta al conejo dentro del tablero.
5. **`archive.org` ya no es necesario para este objetivo.** Sigue siéndolo solo para el objetivo 1 (confirmar el `statuscode` de la ruta de `ct_urlblob`).

## 8. ❓ Lo que NO verifiqué

- **Versiones anteriores de la imagen.** El `Last-Modified` dice **2026-08-15**, pero el puzzle es de 2019. **Si el autor cambió la imagen en algún momento, una versión antigua podría contener algo distinto.** Eso sí necesita archive.org, y es una pregunta nueva que no teníamos.
- **El logo y los colores sueltos del pie.** Hay píxeles `#F5AF62`, `#62AFF5`, `#388AD2`, `#D28A38` en esa zona. Me llamó la atención que `#F5AF62` y `#62AFF5` sean el mismo valor con los bytes invertidos, pero **no lo investigué**: son 618 y 524 píxeles del degradado del logo, y no tengo ninguna medida que diga que signifiquen algo.
