# `dbbi` como valor binario — las tres lecturas, cerradas

**Fecha:** 2026-11-10 · Si `dbbi` no tiene que dar texto legible, entonces es un **valor**.
Probé las tres formas que un valor puede tomar en este puzzle. **Las tres a cero, con control en
cada una.**

---

## 1. ❌ Como clave privada de secp256k1

Es la lectura más natural: el puzzle entero va de claves privadas, y el plano de la Fase 3.2 dice
*"THE PRIVATE KEYS BELONG TO HALF AND BETTER HALF"*.

**Control primero:** implementé secp256k1 desde cero y comprobé que la clave `1` da
`1BgGZ9tcN4rm9KBzDn7KprQz87SZ26SAMH`, que es su dirección conocida. ✅

| Candidatos | 32 |
|---|---|
| Bloques | `dbbi` y `faed` |
| Bases | 10 (o=0), 9 (a=0..i=8), 9 biyectiva (a=1..i=9) |
| Derivaciones | mod n · los 32 bytes bajos · los 32 altos · sha256 del binario · sha256 del decimal · sha256 del texto |
| Direcciones por candidato | comprimida y sin comprimir |
| **Objetivos** | `1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe` · `17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa` |
| **Aciertos** | **0 de 64 direcciones** |

---

## 2. ❌ Como clave AES-256 directa, saltándose la derivación

Hasta ahora siempre pasamos la contraseña por `EVP_BytesToKey`. Pero si `dbbi` **ya es** 32 bytes,
puede ser la clave en crudo.

**Control plantado:** cifré un texto con una clave AES cruda conocida y lo metí entre los candados.
El barrido **lo encuentra** (con IV de ceros y con IV del salt). ✅

| | |
|---|---|
| Claves candidatas | 25 (primeros 32 B, últimos 32 B, sha256, primeros 16 B, en las 3 bases, de los 2 bloques) |
| IV probados | ceros · el salt duplicado · la primera mitad de la clave · la segunda |
| Candados | los 4, incluido `ct_urlblob` |
| Descifrados | **500** |
| **Aciertos reales** | **0** (los 2 que salen son el control) |

---

## 3. ❌ Como hash ya publicado

Comprobé si el binario de `dbbi` o `faed` empieza o termina por alguno de los hashes que el autor
publicó (`5ac40783`, `eb3efb51`, `1a57c572`, `250f3772`). **Ninguna coincidencia.**

```
dbbi (base 10) empieza por: 21380d6646de514396caba5d…
faed (base 10) empieza por: 1bd5951d3c34f95f20426ba5…
```

---

## 4. 📋 El inventario de lo que `dbbi` NO es, a día de hoy

| Hipótesis | Cómo se cerró |
|---|---|
| Texto inglés por sustitución | χ² = 40,2 · **seis** tests nulos, ninguno supera el ruido |
| Texto al que le borraron los ceros del decimal | **búsqueda exhaustiva con poda**, control validado, `a-z` / `a-z0-9` / `a-zA-Z`, L = 30 a 60 |
| Texto con ≤3 ceros **sustituidos** | 125.671 combinaciones |
| Texto con ≤3 ceros **insertados** | 125.671 combinaciones |
| Texto con ceros en posiciones primas | 2.024 combinaciones + 24 reglas |
| Ingrediente de la receta en base 9 o 10 | 259.200 descifrados, control dentro |
| **Clave privada** | **64 direcciones** |
| **Clave AES cruda** | **500 descifrados, control dentro** |
| Hash publicado | sin coincidencia |

---

## 5. Lo que queda, y mi lectura honesta

**Se me están acabando las lecturas de `dbbi` como objeto autónomo.** Todo lo que he probado
asume que `dbbi` **por sí solo** significa algo: un texto, un número, una clave. Y nada funciona.

**Lo que no he probado y es lo que queda:** que `dbbi` **no signifique nada por sí solo**, y que
necesite **otra pieza** para abrirse. Como la firma `VIC YOU WON`, que no salió de `dbbi` sino de
**`dbbi` MENOS `M91`**. Ese es el único momento en que `dbbi` ha dicho algo, y fue **combinándolo
con otra cosa**.

**La pregunta correcta deja de ser *"¿qué dice `dbbi`?"* y pasa a ser *"¿contra qué hay que
restarlo, sumarlo o XORearlo?"*.** Y para eso hace falta un segundo operando de 91 símbolos, que
es justo lo que M91 era.

---

## 6. ❓ Lo que NO verifiqué

- **Direcciones P2SH y bech32**: solo probé P2PKH (las que empiezan por `1`), que son las dos del
  puzzle. Si hubiera una dirección `3…` o `bc1…` no la habría visto.
- **AES en otros modos**: solo CBC. ECB, CTR, GCM no los toqué con clave cruda.
- **Claves AES-128 y AES-192** más allá de los primeros 16 bytes.
- **No busqué un segundo operando de 91 símbolos** en el material del autor; esa es la vía que
  señalo arriba y está sin empezar.
