# Ruta de archive.org — qué buscar exactamente

**Para:** jahm1997 · **Fecha:** 2026-11-10

## Lo que buscamos, en una frase

El **texto literal de `gsmg.io/puzzle`** (la "primera pieza"), en todas sus versiones. Porque el poema del autor dice:

> *"Go back to the first puzzle piece without further ado.*
> *It might have shown you only one door, beware that the rabbits nest may contain **a whole lot more**."*

Nosotros conocemos **una sola puerta**:

```
SHA256("GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe")
  = 89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32
```

El autor avisa de que hay **más**. Las otras puertas son **otros textos de esa misma página**. Y aquí está el problema: **no tenemos la página, solo la frase conocida.** La cadena `GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9…` sí aparece en muchos archivos del repo (copiada de walkthroughs). Pero la página completa —el resto del texto, comentarios, nombres de archivo— no está. El archivo local `gsmg_puzzle.html` **no es HTML**: es la imagen PNG del puzzle, además **dañada por una conversión de saltos de línea** (cabecera `PNG\r\r\n\x1a\r\n` en lugar de `\x89PNG\r\n\x1a\n`; tiene `IHDR` e `IEND`). Si hay otras puertas, están en lo que no tenemos.

---

## 1. Listado completo (empieza por aquí)

En el navegador:

```
https://web.archive.org/web/2019*/gsmg.io*
```

Y el listado en crudo, que es el bueno porque enseña páginas que no sabemos que existen:

```
http://web.archive.org/cdx/search/cdx?url=gsmg.io*&output=text&fl=timestamp,original,statuscode&collapse=urlkey&limit=3000
```

Guárdalo tal cual en `puzzles/gsmg_5btc/archive_cdx_gsmg.txt` y yo lo proceso.

---

## 2. URLs concretas, por orden de valor

| Prioridad | URL | Qué queremos |
|---|---|---|
| **1** | `https://gsmg.io/puzzle` | **El texto literal, carácter a carácter.** Todas las versiones de 2019 y 2020. Esto es "la primera pieza" y es lo único que falta |
| **2** | `https://gsmg.io/theseedisplanted` | La página a la que lleva el tablero Génesis. Nuestra copia local tiene 856 B y no es la sopa |
| 3 | `https://gsmg.io/` | La home, entre 2019-04 y 2020-06 |
| 4 | `https://gsmg.io/89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32` | SalPhaseIon. La verifiqué en vivo y es idéntica, pero una versión **anterior** podría traer texto que el autor luego quitó |
| 5 | Cualquier otra ruta que salga en el CDX | Las que no sabemos que existen son las que importan |

---

## 3. Fechas que importan

| Fecha | Qué pasó |
|---|---|
| **2019-04-20** | Lanzamiento. Alguien rompe la imagen Génesis el mismo día |
| **2019-04-22** | El primer hint (#225): el sha256 de la contraseña de Fase 1 |
| **2020-01-14** | El poema *"Roses are White but often Red"* |
| **2020-04-26** | El hint de Decentraland (`HASHTHETEXT`) |

Si hay snapshots **justo antes y justo después** de esas fechas, quiero los dos: la diferencia es lo que el autor cambió.

---

## 4. De cada página, qué me sirve

1. **El texto visible, literal.** Sin reformatear, sin quitar espacios, sin cambiar mayúsculas. La ley es `sha256` y un espacio de más cambia el hash entero. Lo mejor: guardar el HTML crudo con `Ctrl+S`, o abrir `view-source:` y copiar todo.
2. **Los comentarios HTML** (`<!-- ... -->`). Ahí es donde los autores esconden cosas.
3. **Los nombres de archivo de las imágenes.** En SalPhaseIon hay 8 nombres que se ensamblan por color; puede haber más.
4. **Los `<script>` y los `.js`** que la página cargue.

Guárdalo en `puzzles/gsmg_5btc/archive/` con un nombre que diga qué es: `puzzle_20190420.html`, `theseedisplanted_20190601.html`, etc.

---

## 5. Si archive.org sigue caído

Alternativas, por orden:

1. **`https://timetravel.mementoweb.org/timemap/link/https://gsmg.io/puzzle`** — agrega varios archivos web, no solo el Internet Archive.
2. **`https://arquivo.pt`** y **`https://web.archive.org.uk`** — archivos nacionales, a veces tienen lo que falta.
3. **La caché de Bing/Yandex** de `gsmg.io/puzzle`.
4. **`gsmg.io/puzzle` en vivo** — puede que siga en pie, como SalPhaseIon. Pruébalo directamente; si responde, con eso me basta.

---

## 6. Qué haré yo con eso

Por cada texto de la página: `sha256` en todas sus normalizaciones (literal, sin espacios, mayúsculas, minúsculas, con y sin saltos de línea) → y comprobar si el resultado es una **URL de gsmg.io que existe**. Así se encontró SalPhaseIon. Si el poema dice que hay más puertas, se abren igual que se abrió esa.

---

# ⚠️ ACTUALIZACIÓN 2026-11-10 — este documento quedó en gran parte superado

**jahm1997 verificó que `gsmg.io/puzzle` sigue activo, y fui a por ella. Ya la teníamos.**

`gsmg.io/puzzle` sirve `Content-Type: image/png`, y ese PNG es **byte a byte nuestro `puzzle.png`**
(sha `38125bbd…`, 29.931 B). La "primera pieza" **es la imagen**, no un HTML. Lo que este documento
pedía recuperar (§1 y §2, prioridades 1 y 2) **ya estaba en el repositorio**.

Resultado completo en **`OBJETIVO_2_LA_PRIMERA_PIEZA.md`**: PNG limpio sin chunks de texto, QR
decodificado a mano (lleva la misma dirección del premio), y **14 hashes del texto de la página
probados contra el servidor real: 14 × 404**, con el control en 200. **No hay segunda puerta.**

## Lo que SIGUE siendo válido de este documento

Solo dos preguntas, y las dos son nuevas:

1. **¿Cambió el autor la imagen?** El `Last-Modified` de `gsmg.io/puzzle` es **2026-08-15 23:16:52**
   y el puzzle es de 2019. Una versión archivada anterior podría no ser idéntica a la de hoy.
   ```
   http://web.archive.org/cdx/search/cdx?url=gsmg.io/puzzle&output=text&fl=timestamp,original,statuscode,digest
   ```
   El campo `digest` delata cualquier cambio sin necesidad de descargar nada.

2. **El `statuscode` de la ruta de `ct_urlblob`** (objetivo 1). Si alguna captura la muestra con
   **200**, el blob se reabre; si solo hay 404 o 302, queda confirmado que el autor nunca puso nada ahí.
   ```
   http://web.archive.org/cdx/search/cdx?url=gsmg.io/53616c7465645f5f*&output=text&fl=timestamp,original,statuscode
   ```

El resto de este documento (las prioridades 3 a 5, las fechas, el método de hasheo) se conserva como
registro, pero **ya no es la vía prioritaria**.
