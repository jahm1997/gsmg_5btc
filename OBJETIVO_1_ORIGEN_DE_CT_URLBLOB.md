# Objetivo 1 · El origen de `ct_urlblob` — RESUELTO

**Fecha:** 2026-11-10 · **Veredicto: no es una pieza del autor. Se retira de la lista de objetivos.**
Cada conjetura, tres validaciones. Y una corrección mía de entrada.

---

## 0. Corrección: mi búsqueda anterior estaba mal hecha

Te dije que el cifrado de `ct_urlblob` **"no aparece en ningún otro sitio del repositorio"** y que por eso su origen era intrazable.

**Busqué lo que no tenía que buscar.** Busqué el **base64** — y claro que no aparece, porque el blob entró al proyecto **en hexadecimal**. En cuanto busqué el **salt** (`74c974e3f92e64b5`), salió en **7 archivos**, incluidos el walkthrough, el `CREATOR-INTEL` y el registro de intentos.

**Su origen sí estaba documentado.** Y una vez leído, resultó ser más interesante de lo que yo pensaba.

---

## 1. Qué es, byte a byte

| | |
|---|---|
| Archivo en disco | 152 bytes (152 caracteres base64) |
| Decodificado | **112 bytes** |
| Magic | `b'Salted__'` ✅ |
| Salt | `74c974e3f92e64b5` |
| Cifrado | **96 bytes = 6 bloques AES exactos** |
| Plano posible | **80 a 95 bytes** |
| sha256 del archivo | `c97ef1684806ab56c040cdb3de9c18fdf301b19c46035f8c5765efc3bdddf815` |
| Fecha en disco | 2026-11-07 15:29:39 |

**Estructuralmente es un contenedor OpenSSL legítimo.** Eso no está en duda.

---

## 2. V1 · El origen documentado

`hj_content_attempts.js`, entrada `urlblob-4th-orphaned-blob-salt-74c974e3`, autor **@DaneelOlivaw**, fecha **2026-02-07**:

> *"A hex-encoded Salted__ blob found as a literal gsmg.io URL path in the CDX: `gsmg.io/53616c7465645f5f74c974e3f92e64b5…0607` (captured 2026-02-07, returns the SPA shell)."*
>
> *"It is a genuine standalone OpenSSL blob but is **orphaned** — provenance is only a **community-posted URL path** (the page itself returns the empty SPA shell), and no tested key decrypts it."*

Y el walkthrough lo llama, con sus propias palabras, **"a fourth *orphaned* hex `Salted__` blob"**.

**Método de su descubridor:** vio una cadena hexadecimal larga usada como ruta de URL en el CDX de Wayback, reconoció el prefijo `53616c7465645f5f` como el ASCII `Salted__`, y lo decodificó.

---

## 3. V2 · Reconstruí la URL desde nuestro propio archivo, y cuadra exacto

```
53616c7465645f5f 74c974e3f92e64b5 9f7ea22a50dcb0d4...dfc3e0607
└── "Salted__" ──┘ └──── salt ────┘ └──── 96 bytes de cifrado ────┘
```

| Comprobación | Resultado |
|---|---|
| `bytes.fromhex("53616c7465645f5f")` | `b'Salted__'` ✅ |
| Salt en la posición esperada | `74c974e3f92e64b5` = el documentado ✅ |
| Últimos 4 caracteres hex | `0607` = el `…0607` del registro ✅ |

**El archivo local es exactamente el hex de esa ruta.** V2 pasa.

---

## 4. V3 · La prueba decisiva: gsmg.io no sirve nada ahí

Comparé tres rutas del sitio real, hoy:

| Ruta | HTTP | Bytes | sha256 de la respuesta |
|---|---|---|---|
| `gsmg.io/53616c7465645f5f74c9…` (el blob) | **404** | 9 | `4641333e9699e25e` |
| `gsmg.io/89727c598b9cd1cf…` (SalPhaseIon real) | **200** | **4536** | `a83d3de7810f26b1` |
| `gsmg.io/zzz-ruta-inventada-que-no-existe-12345` | **404** | 9 | **`4641333e9699e25e`** |

**La respuesta a la ruta del blob es byte a byte idéntica a la de una ruta que yo me acabé de inventar.** Y el servidor **sí** distingue contenido real: la URL de SalPhaseIon devuelve 200 con 4.536 bytes.

> *Nota de precisión:* el registro de 2026-02-07 decía que la ruta "devuelve el SPA shell". Hoy devuelve un **404 de 9 bytes**. O el sitio cambió, o esa descripción era imprecisa. En cualquier caso, la medición de hoy es inequívoca: **ahí no hay nada, y es indistinguible de una ruta inventada.**

---

## 5. El nudo lógico — pensando como el autor

Esto es lo que cierra el caso, y no hace falta ningún barrido para verlo.

**Para descubrir la URL `gsmg.io/<hex del blob>` hay que conocer ya el hex del blob.**

Un autor que quiere entregarte un cifrado lo pone **donde lo vas a encontrar**: en el texto de una página, dentro de una imagen, en un `<textarea>`. Así puso los otros tres:

| Blob | Dónde lo puso el autor |
|---|---|
| `cosmic` (`2d3f6fe0…`) | en el `<textarea>` de la página de SalPhaseIon |
| `salph_inner` (`3ab58534…`) | en la sopa, dentro de la misma página |
| `p32_trailing` (`b45a5e3d…`) | al final del **plano descifrado** de la Fase 3.2 |

Los tres están **dentro de contenido que el autor publicó**. El cuarto está en una ruta que devuelve 404.

**Una ruta de URL no puede ser un mecanismo de entrega**, porque es indescubrible: solo "encuentras" esa URL si ya tienes el blob. Así que la flecha apunta al contrario: **alguien que ya tenía el blob pidió esa URL**, y el rastreador de Wayback registró la petición.

---

## 6. Y tampoco es un artefacto trivial

Probé la hipótesis de que un solver lo hubiera cifrado con una contraseña cualquiera mientras hacía pruebas — algo que el proyecto nunca intentó porque asumía que era pieza del autor.

**Con control positivo** (candado sintético con contraseña `"test"`, que mi barrido encuentra):

| | |
|---|---|
| Candidatos triviales (`test`, `1234`, `password`, `gsmg`, `yinyang`, vacío, nombres del puzzle…) | 70 |
| Formas (cruda, `hex(sha256)`, digest) × KDF (`md5`, `sha256`) | 6 |
| **Descifrados** | **420** |
| Padding-ok | 2 (esperado por azar: 1,6) |
| **Legibles** | **0** |

No se abre con nada trivial.

---

## 7. Veredicto

**`ct_urlblob` es un contenedor OpenSSL real, pero no es una pieza del puzzle que el autor publicara.**

| Evidencia | |
|---|---|
| Estructura de blob OpenSSL válida (magic + salt + 6 bloques) | ✅ real |
| Único origen: una ruta de URL registrada en el CDX de Wayback | ⚠️ no es contenido publicado |
| `gsmg.io` en esa ruta: **404 idéntico a una ruta inventada** | ❌ el autor no puso nada ahí |
| Indescubrible salvo que ya tengas el blob | ❌ no puede ser mecanismo de entrega |
| No comparte ningún bloque de cifrado con los otros tres | ⚠️ contenedor independiente |
| No abre con contraseñas triviales (420 descifrados) | — |

**Lo que gana el proyecto con esto:**

1. **Son TRES candados, no cuatro.** `ct_urlblob` sale de la lista de objetivos.
2. **Dejan de contaminarse los barridos.** Hasta ahora cada batería se lanzaba contra 4 oráculos; uno de ellos era ruido, y sus falsos positivos de padding (1 de cada 255) entraban en todas las cuentas.
3. **Y la lección general:** la prueba de si algo es pieza del autor no es que *parezca* un cifrado, sino **que esté donde el autor lo puso**. Los tres reales lo están. Este no.

---

## 8. ❓ Lo que NO pude verificar

**El registro del CDX de Wayback.** Es lo único que convertiría "alguien pidió esa URL" en "**esta persona** la pidió **este día**", y diría si el autor tuvo alguna vez algo ahí antes de 2026. **`archive.org` sigue caído** (*"Internet Archive services are temporarily offline"*).

**Cuando vuelva**, además de `gsmg.io/puzzle` (objetivo 2), vale la pena este listado:

```
http://web.archive.org/cdx/search/cdx?url=gsmg.io/53616c7465645f5f*&output=text&fl=timestamp,original,statuscode
```

Si ese CDX muestra la ruta con un `statuscode` **200** en alguna fecha, el veredicto cambia y hay que reabrirlo. Si muestra 404 o 302, queda confirmado.

**Mientras tanto, sigue retirado.** Pero con la reapertura escrita y la consulta exacta, no con un "ya veremos".
