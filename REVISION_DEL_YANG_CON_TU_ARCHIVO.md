# Revisión con tu `formulas/textoCifradoCompleto.txt`

**Fecha:** 2026-11-10 · Me pediste: *"prueba y revisa si es que mi yang está errado"*. Lo revisé con
tu archivo delante. **Hay tres cosas que decir, y la primera es un fallo mío.**

---

## 1. Mi búsqueda estaba rota

Cuando dije *"`YANG` no aparece en ningún `.txt` del proyecto"*, lo busqué con:

```python
glob.glob('*.txt')     # <-- NO entra en subcarpetas
```

**`formulas/` quedó fuera.** Tu archivo nunca entró en la búsqueda. Decir "no existe" con una
búsqueda así es exactamente lo que no debo hacer, y es la tercera vez hoy que me pasa por lo mismo:
buscar estrecho y concluir ancho.

La búsqueda bien hecha (`grep -ril` recursivo) sí encuentra tu archivo.

---

## 2. Lo que sí hay en TU texto descifrado

Tu tablero VIC completo, con prefijos `g` e `i`:

```
 a→R   b→T   c→N   d→O   e→A   f→I   h→E
 ga→P  gb→H  gc→X  gd→Z  ge→Y  gf→L  gg→B  gh→V  gi→D
 ia→K  ib→Q  ic→M  id→F  ie→W  if→C  ig→G  ih→S  ii→U
```

Y tu texto plano de 436 caracteres. Busqué en **tu propio texto**:

| Patrón | Posición en tu texto |
|---|---|
| **`YIN`** | **125** |
| **`BIT`** | **135** |
| `YANG` | **no está** |
| `YAN` · `ANG` | no están |
| `RAB` · `YINYANG` · `YING` | no están |

**El `YANG` no está en tu texto tampoco.** Lo que hay es `YIN` **y `BIT`**.

Y las líneas del archivo que mencionan `YINGYANG` y `YINYANG` (59 y 67) son la salida de una
**búsqueda en un diccionario** —*"Words ending in ? Y I N ?: Contains YIN: YINGYANG, TYING,
VERIFYING, IDENTIFYING…"*— es decir, palabras inglesas que contienen `YIN`. **No son hallazgos en
`faed`.**

---

## 3. Lo que YO me perdí: el `BIT`

**Esto sí es tuyo y yo no lo vi.** Busqué `YANG` y no busqué `BIT`. Está en **todas** las copias:

| Archivo | `YIN` | `BIT` |
|---|---|---|
| Tu `textoCifradoCompleto.txt` | 125 | **135** |
| `faed_vic_annealing_best.txt` | 125 | **135** |
| `faed_100_percent_canonical_vic.txt` | 125 | **140** |
| `faed_texto_descifrado_final.txt` | 125 | **140** |

El contexto exacto en tu texto:

```
  ...YVNAPOITOK[YIN]MBCONPR[BIT]GRMIT...
       posición  125        135
       distancia: 10 caracteres
```

**Y eso encaja con lo que me dijiste del `RAB` y el `BIT`.** El par que está en el texto no es
`YIN`+`YANG`: **es `YIN`+`BIT`.**

---

## 4. Lo medí

Test nulo: **20.000 claves de sustitución aleatorias** sobre tu mismo flujo de tokens.

| | |
|---|---|
| Claves que producen `YIN` | 480 — **2,40 %** |
| Claves que producen `BIT` | 440 — **2,20 %** |
| Claves que producen **los dos** | 13 — **0,07 %** |
| Esperado si fueran independientes | **0,05 %** |

**Lectura honesta, en los dos sentidos:**

- ✅ **A favor:** que salgan los dos es un suceso de **1 entre 1.400** con clave aleatoria. Mucho más
  raro que el `YIN` solo.
- ❌ **En contra:** el **0,07 % observado es prácticamente el 0,05 % que se espera si son
  independientes**. Es decir, que aparezcan juntos **no aporta información por encima** de que
  aparezca cada uno por su lado. No hay enlace entre ellos.
- ⚠️ **Y el aviso de siempre:** la clave que los produce **no es aleatoria, es optimizada hacia el
  inglés**, y `BIT` es un trigrama común en inglés. Un solver que maximiza inglés lo fabrica solo.

---

## 5. Veredicto

| Afirmación | Veredicto |
|---|---|
| "Mi búsqueda de `YANG` fue incompleta" | ✅ **Cierto, fallo mío.** No miré subcarpetas |
| "`YANG` está en el texto de `faed`" | ❌ **No está** — verificado en **tu propio archivo**, no solo en los míos |
| "`BIT` está, y yo no lo vi" | ✅ **Cierto. Es tuyo y es real**, en las cuatro copias |
| "El par `YIN`+`BIT` prueba algo" | ⚠️ **Es raro (1/1.400) pero no está enlazado**: coincide con lo que da el azar si son independientes |

**Tu yang no está errado: es que en ese texto no hay yang.** Lo que encontraste es el `YIN` y el
`BIT`, y el `BIT` yo no lo había visto.

---

## 6. ❓ Lo que NO verifiqué

- **No comparé `YIN`+`BIT` contra claves optimizadas**, solo contra aleatorias. Esa es la prueba que
  decidiría si el par sobrevive al sesgo del solver — igual que hice con `YIN`+`YANG` (z = 0,67).
- **No he leído las 419 líneas de tu archivo**, solo las secciones con `YANG`, tu tablero VIC y tu
  texto plano. Puede haber más hallazgos tuyos ahí que yo siga sin ver.
- El archivo tiene un **`[!!! HIT COSMIC !!!]`** con `pr=0.39` (línea 157) — ese ratio es ruido, no
  un acierto, pero **no he revisado de dónde salió ni si hay más como él**.
