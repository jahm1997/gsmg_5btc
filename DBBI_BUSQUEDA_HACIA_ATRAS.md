# `dbbi` atacado hacia atrás — la hipótesis de los ceros borrados, refutada

**Fecha:** 2026-11-10 · Nace de tu insistencia en que **sí o sí hay que sacarle el ASCII**.
**Dejé de barrer hacia delante y lo ataqué hacia atrás. El algoritmo está validado y el resultado
es exhaustivo, no un muestreo.**

---

## 1. Primero, dos cosas que aclaré de paso

### Los nombres de los bloques no son nombres

`dbbi`, `faed`, `cfob`, `agda` son **las cuatro primeras letras de cada bloque**
(`dbbi`**bfbhcc…**, `faed`**ggeedf…**). Son etiquetas que pusimos nosotros. **El "DB de database"
no es una pista: es coincidencia del alfabeto.**

### El `agda` canónico tiene 63 símbolos, y mi copia tenía 62

| Variante | Símbolos | Descifra a |
|---|---|---|
| `agdafaoaheiecggchgicbbhcgbehcf`**`c`**`oabicfdhhcdbbcagbdaiobbgbeadedde` | **63** | ✅ **`lastwordsbeforearchichoice`** |
| la misma + `cfo` | 66 | binario |
| sin la `c` (la que yo tenía) | 62 | binario |

**Igual que con `cfob`: hay variantes en el repositorio y solo una sirve.** Las dos canónicas:
`agda` de 63 y `cfob` = `cfobfdhgdobdgooiigdocdaoofidh`.

---

## 2. 🌟 El ataque hacia atrás, y su control

**La idea:** en vez de insertar ceros a ciegas en `dbbi` y mirar si sale texto, **partir del texto**.
Si `dbbi` es un texto al que le borraron los ceros de su representación decimal, entonces:

> los dígitos decimales del texto, **quitándoles los ceros**, tienen que dar **exactamente** los
> 91 dígitos de `dbbi`.

**El algoritmo:** búsqueda en profundidad sobre el texto, carácter a carácter, **podando** en cuanto
los dígitos líderes ya determinados dejan de encajar. Los primeros *k* bytes acotan el número entre
`B·256^(L−k)` y `(B+1)·256^(L−k)−1`; los dígitos comunes a esas dos cotas **ya están fijados**, y si
al quitarles los ceros no son prefijo de `dbbi`, esa rama muere entera.

### El control positivo

Le di los dígitos de **`agda` con los ceros borrados a propósito** y le pedí el texto de 26 bytes:

```
nodos explorados: 15.991
solución: 'lastwordsbeforearchichoice'      ✅
```

**El algoritmo encuentra la respuesta conocida.** A partir de aquí sus ceros valen.

---

## 3. ❌ El resultado: refutado, y exhaustivamente

| Alfabeto | Longitudes | Nodos | Resultado |
|---|---|---|---|
| **`a-z`** | 30 a 60 | 3.541 | **SIN SOLUCIÓN — exploración completa** |
| **`a-z0-9`** | 30 a 60 | 10.003 | **SIN SOLUCIÓN — completa** |
| **`a-zA-Z`** | 30 a 60 | 4.311.535 | **SIN SOLUCIÓN — completa** |
| ASCII imprimible completo | 30 a 60 | 14.002.955 | sin solución, **cortado por tiempo en L=39** |

**Y lo mismo para `faed`** (L = 236, 237, 238, 250, 252, 255, 260 con `a-z`): sin solución.

**Esto no es un barrido con suerte: la poda explora el espacio ENTERO.** Que muera en 3.541 nodos
significa que no queda ni una rama viva, no que me cansé.

---

## 4. Qué queda refutado y qué no

**REFUTADO:** que `dbbi` sea un texto en minúsculas, alfanumérico o alfabético al que se le borraron
los ceros de su representación decimal. Para cualquier longitud entre 30 y 60 caracteres.

**NO refutado:**

1. Que "zeroed out" signifique **sustituir** símbolos por `0` dentro del bloque (no borrar dígitos
   del decimal). Eso lo barrí antes hasta 3 sustituciones: 125.671 combinaciones, 0.
2. Que "zeroed out" **no se aplique a `dbbi`** sino a otra cosa.
3. Que el plano de `dbbi` **no sea texto ASCII** sino binario — una clave, un hash, un ingrediente
   que va concatenado y hasheado sin necesidad de ser legible.
4. Que la decodificación de `dbbi` **no sea** decimal → hex → ASCII, aunque lo sea para los otros
   tres bloques.

**Mi lectura:** la 3 y la 4 son ahora las vivas. Llevamos todo el día asumiendo que `dbbi` tiene que
dar texto legible **porque los otros tres lo dan**. Pero los otros tres dan **nombres de
ingredientes** — y ya tenemos los cuatro nombres. **Puede que `dbbi` no tenga que dar un nombre,
sino un valor.**

---

## 5. ❓ Lo que NO verifiqué

- **El alfabeto imprimible completo no terminó**: se cortó por tiempo en L=39 tras 14 millones de
  nodos. Para longitudes ≥39 con símbolos raros, la búsqueda está incompleta.
- **Solo probé longitudes de 30 a 60** para `dbbi`. Fuera de ese rango no he mirado.
- **Asumí que el texto se codifica en ASCII de 1 byte.** Si fuera UTF-8 multibyte o EBCDIC
  (y el autor ya usó **cp1141** una vez), esta búsqueda no lo vería.
- **Para `faed` solo probé 7 longitudes**, no un rango completo.
