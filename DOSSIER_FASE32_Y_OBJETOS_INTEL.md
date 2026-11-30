# DOSSIER INTEGRAL: FASE 3.2, CANDADO CT_URLBLOB, REGLAS DEL CREADOR Y CÓDIGOS FUENTE HTML

Generado por: `generar_dossier_intel_y_f32.py`  

Repositorio: `c:\PROYECTOS\jahm1997/curva eliptica/puzzles/gsmg_5btc`  

Fecha de generación: 2026-11-17  

Protocolo: `/strict-compliance` (Modo Cognitivo de 3.er Orden)


---

## BLOQUE 1: ORIGEN EXACTO DE LOS 152 CARACTERES BASE64 DE `ct_urlblob.txt`

### 1.1 Contenido literal de `ct_urlblob.txt` (152 caracteres Base64):

```text
U2FsdGVkX190yXTj+S5ktZ9+oipQ3LDUKJ0XbUzp26f5mmlbjQeXtcd5HmWo0raKWHn10xrl6KJjUgXeMbhRz0OyU09YdlaW08KgH386QfcoT7vMg2UXy/e6YTxDqRnZ3GaeSCS6umpcrrd9/D4GBw==
```

### 1.2 Ficha Forense Técnica:

- **Longitud Base64 en disco:** 152 caracteres
- **Longitud binaria decodificada:** 112 bytes
- **Cabecera OpenSSL:** `b'Salted__'` (8 bytes: `53616c7465645f5f`)
- **Salt criptográfica:** `74c974e3f92e64b5` (8 bytes: `b't\xc9t\xe3\xf9.d\xb5'`)
- **Longitud Ciphertext:** 96 bytes = 6 bloques AES exactos de 16 bytes
- **Entropía de Shannon:** 6.3764 bits/byte (entropía máxima posible para 112 bytes sin repetición: 6.807; azar puro: ~6.35)
- **SHA-256 (texto Base64):** `c97ef1684806ab56c040cdb3de9c18fdf301b19c46035f8c5765efc3bdddf815`
- **SHA-256 (binario decodificado):** `25b3619a18174794d4ddd0d743f78f04007c0cf1830f6cf9301bc671631799bb`
- **Estado en `gsmg_oracle.py`:** **ACTIVO** permanentemente como 4.º candado de evaluación (`DEFAULT_ORACLE_TARGETS = ('ct_p32_trailing.txt', 'ct_salphaseion.txt', 'ct_cosmic.txt', 'ct_urlblob.txt')`).

### 1.3 Cita Textual de `hj_docs_WALKTHROUGH.md` (§9.8, Línea 2087):

> There is also a **third, never-noted 80-byte blob** at the **end of the Phase 3.2 plaintext** (`p32_trailing`, salt `b45a5e3d827593ca`, base64 `U2FsdGVkX1+0Wl49…mdC0NAv4`) and a **fourth orphaned** hex `Salted__` blob (salt `74c974e3f92e64b5`, 96-byte ct) — both self-verifying oracles that resist all tested keys. ❌ UNDECODED.

### 1.4 Entrada Textual Completa de `hj_content_attempts.js`:

```javascript
{
  "id": "urlblob-4th-orphaned-blob-salt-74c974e3",
  "phase": "salphaseion",
  "category": "blob combination & format",
  "title": "The 4th blob (urlblob, salt 74c974e3f92e64b5, 96-byte ct): located in a gsmg.io 'Salted__' URL path, recovered in full & committed reproducibly, and swept null — an orphaned, independent container",
  "who": "this project",
  "source": "this session (Wayback CDX hex URL + urlblob.bin)",
  "date": "2026-02-07",
  "input": "A hex-encoded Salted__ blob found as a literal gsmg.io URL path in the CDX: gsmg.io/53616c7465645f5f74c974e3f92e64b5…0607 (captured 2026-02-07, returns the SPA shell). Decoded to urlblob.bin (112 bytes total) = magic 'Salted__' + salt 74c974e3f92e64b5 + 96-byte ciphertext (6 AES blocks). This is the FOURTH distinct OpenSSL blob, alongside cosmic (2d3f6fe0…), salph_inner (3ab58534…) and p32_trailing (b45a5e3d…).",
  "method": "Spotted a long hex string used as a URL path in the Wayback CDX, recognized its prefix 53616c7465645f5f as ASCII 'Salted__' (the OpenSSL enc magic), and hex-decoded it to recover a complete fourth AES-256-CBC blob with its own random salt. Reasoning: a self-contained 96-byte blob would be an instantly-verifiable oracle (a correct key yields ≤95 readable bytes), so it was worth cataloguing and adding to the candidate-key sweeps.",
  "output": "Recovered urlblob.bin: salt 74c974e3f92e64b5, 96-byte ciphertext. It is a genuine standalone OpenSSL blob but is orphaned — provenance is only a community-posted URL path (the page itself returns the empty SPA shell), and no tested key decrypts it. Structural analysis (BLOB-COMBINATION) confirms it shares no ciphertext blocks with the other three blobs, so it is an independent container, not a fragment of cosmic.  ·  [merged: “The 4th blob (urlblob) recovered in full, committed reproducibly, and re-swept null with the byte-exact harness”] 76 tests → 0 valid padding, 0 readable hits. The prior null is re-confirmed under the authoritative byte-exact harness; the artifact is now reproducible.",
  "outcome": "verified-insight",
  "insight": "A fourth, previously-uncatalogued OpenSSL blob exists (salt 74c974e3f92e64b5, 96-byte ct) recovered by hex-decoding a 'Salted__' gsmg.io URL path; it is a real but orphaned, independent container that no tested key opens.",
  "author": "@DaneelOlivaw",
  "provenance": "The four OpenSSL Salted__ blobs (cosmic 2d3f6fe0 · salph_inner 3ab58534 · p32_trailing b45a5e3d · urlblob 74c974e3) in ciphertexts/.",
  "links": [
   {
    "label": "Reference — canonical values",
    "href": "#/reference"
   }
  ]
 },
```

### 1.5 Reconstrucción Forense de la URL y Estado de Servidor (`OBJETIVO_1_ORIGEN_DE_CT_URLBLOB.md`):

```text
URL detectada en Wayback CDX: gsmg.io/53616c7465645f5f74c974e3f92e64b5...0607
Estructura hexadecimal:
  53616c7465645f5f = ASCII 'Salted__'
  74c974e3f92e64b5 = Salt (8 bytes)
  9f7ea22a50dcb0d4...dfc3e0607 = 96 bytes de Ciphertext (6 bloques AES)
Respuesta del servidor real (gsmg.io) en esa ruta:
  HTTP 404 (9 bytes, SHA-256: 4641333e9699e25e)
  Idéntico byte a byte a cualquier ruta inventada (e.g. gsmg.io/zzz-ruta-inventada-12345)
  SalPhaseIon legítima devuelve HTTP 200 con 4.536 bytes.
Conclusión:
  El archivo local es un contenedor AES-256-CBC válido generado por OpenSSL, pero su presencia en el
  CDX de Wayback Machine proviene de una petición enviada por un usuario de la comunidad y no de un enlace
  publicado por el autor en la interfaz del puzzle. A pesar de su carácter huérfano, permanece ACTIVO en
  gsmg_oracle.py para auditoría exhaustiva en cada prueba de claves candidatas.
```


### 1.6 Registro Canónico en `MAPA_GSMG.html` (Líneas 1050-1054 y 11565-11575):

```html
<div class="n ret" id="urlblob">
  <h4>ct_urlblob — RETIRADO</h4>
  <p>no es pieza del autor</p>
  <p>gsmg.io da un 404 <b>idéntico</b> al de una ruta inventada</p>
</div>
```
```javascript
urlblob: {
  t: "ct_urlblob — RETIRADO", s: "No es pieza del autor · son 3 candados, no 4", c: [
    ["La prueba del servidor", "gsmg.io devuelve un 404 de 9 bytes (sha 4641333e9699e25e)..."],
    ["El nudo lógico", "Para descubrir gsmg.io/<hex del blob> tendrías que ya tener el blob..."],
    ["El rastro", "Entró al corpus como hex, no como base64, y su salt aparece en 7 archivos..."],
    ["La consecuencia", "Son TRES candados, no cuatro. Todo barrido que lo incluía gastaba un 25 % de más."]
  ]
}
```

---

## BLOQUE 2: TEXTO ÍNTEGRO DE LA SECCIÓN §3.2 DE `hj_docs_WALKTHROUGH.md`

*(Copia textual completa de las secciones 3.2.0 a 3.2.5 sin resúmenes ni omisiones)*


## Phase 3.2 — The Architect (EBCDIC → Beaufort → VIC)

<div class="wt-imo">

- **Input** — `phase32.txt`, opened with the Phase-3 key.
- **Method** — Decode the bytes via IBM EBCDIC code page 1141 ("one for one, four for one"); run the Beaufort cipher (key `THEMATRIXHASYOU`) on the letter block and the VIC straddling-checkerboard (alphabet `FUBCDORA.LETHINGKYMVPS.JQZXW`, markers 1 and 4) on the digit block.
- **Output** — the Architect monologue + the VIC line "IN CASE YOU MANAGE… THE PRIVATE KEYS BELONG TO HALF AND BETTER HALF…", plus an embedded trailing AES blob (`p32_trailing`) that remains undecoded.

</div>

<details class="wt-more"><summary>📖 Full walkthrough — the complete write-up, code, images and sources</summary>

**Plain-English overview.** Decrypting the Phase 3.2 blob (`phase32.txt`) does not hand you a clean message — it hands you a *workshop* full of separate puzzles wrapped in Matrix lore. You get: (1) some prose that quotes *The Matrix Reloaded* with two `...` blanks to fill in; (2) a wall of garbled "mojibake" bytes that must first be re-decoded through a specific IBM EBCDIC code page and then deciphered with a **Beaufort** cipher; (3) a long string of digits that decode through a **VIC straddling-checkerboard** cipher; (4) a one-line riddle that *gives you the alphabet* for that VIC cipher; and (5) a final trailing AES blob (`p32_trailing`) that, to this day, nobody has decoded.

The two big payoffs of this phase are the **full "Architect" monologue** (the Beaufort output) and the **plot twist** (the VIC output): the prize private key is **split** between "HALF and BETTER HALF."

> **Crypto recap.** Like every blob in this puzzle, `phase32.txt` is OpenSSL `aes-256-cbc` (base64, `Salted__` header, `EVP_BytesToKey` with SHA-256). The passphrase is the **SHA-256 of the Phase 3 answer**, computed in the previous phase:
> ```
> sha256("jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple")
>   = 250f37726d6862939f723edc4f993fde9d33c6004aab4f2203d9ee489d61ce4c
> ```
> Decrypt command:
> ```bash
> openssl enc -aes-256-cbc -d -a -A -md sha256 -in phase32.txt \
>   -pass pass:250f37726d6862939f723edc4f993fde9d33c6004aab4f2203d9ee489d61ce4c
> ```
> **Phase 3.2 salt** (read from the file header): `eefc4c5befc1656a`. ✅ CONFIRMED.

---

### 3.2.0 — The decrypted blob, as you first see it

![phase3.2 screenshot](assets/walkthrough/phase3.2-assets/phase3.2-screenshot-utf8.png)

The decryption produces (UTF-8 view, the garbled "blob" line shortened here for readability — the exact bytes are handled below):

> I've been waiting for you. You have many questions, and although the process has altered your consciousness, you remain irrevocably human. Ergo, some of my answers you will understand, and some of them you will not. Concordantly, while your first question may be the most pertinent, you may or may not realize it is also irrelevant.
>
> ... am I here? Wake up, you... I've designed you a beautiful strategic position. One for one, four for one.
>
> *(a long block of mojibake bytes — see §3.2.2)*
>
> 15165943121972409169171213758951813141543131412428154191312181219433121171617137149110916631213131281491109166131412199114371612126021664313711154112
>
> Raising the stakes without extra chances of winning. A fubcd-king & oracle-queen, thingky mvps, on a sad board but as wide as the first one seen.
>
> U2FsdGVkX1+0Wl49gnWTyiimluu7V3+vl7st0gUt9sWDzNLxDmlPMsDSiuW2a46z
> gKlIi8aaqY5gpJPPEzW1n9n3/26qs4zstWtPKF8Zs/BTNN4IiEh4qu18mdC0NAv4

**What's in front of us:**

* More prose, again quoting *The Matrix* — with two `...` blanks to fill in.
* A block of badly encoded bytes (the mojibake) to decode.
* A list of digits.
* A second riddle (the "fubcd-king..." sentence), which turns out to *define an alphabet*.
* A final AES-encrypted blob (`U2FsdGVkX1+0Wl49...`).

---

### 3.2.1 — Filling the two `...` blanks (the Matrix clues)

Googling the first sentences of the prose shows it is a quotation from **The Matrix Reloaded** — the **Architect** scene.

![google search confirming the Matrix Reloaded quote](assets/walkthrough/phase3.2-assets/google-1.png)

**First blank:** In the full quote, Neo's line that the Architect is paraphrasing is *"Why am I here?"* So `... am I here?` resolves to:

![Why am I here](assets/walkthrough/phase3.2-assets/why-am-i-here.png)

> **"why" am I here?**

**Second blank:** Now we know the theme is The Matrix, so the next `...` ("Wake up, you...") points at the famous opening-scene computer screen from the *first* movie: *"Wake up, Neo."* / *"The Matrix has you."* / *"Follow the white rabbit."* (In this puzzle "Neo" is consistently replaced with "you.")

![Wake up Neo](assets/walkthrough/phase3.2-assets/wake-up-neo.png)

So the filled-in line reads *"Wake up, you... The Matrix has you."* **This is the load-bearing clue** — it is literally the Beaufort key we will need in §3.2.2. (We arrived at it from the puzzle's own self-hint before we even reached the cipher.)

Two more phrases in the prose are *also* clues we'll use later:

* **"I've designed you a beautiful strategic position"** → *beautiful* → **Beaufort** cipher.
* **"One for one, four for one"** → `1 for 1, 4 for 1` → **1141** → IBM EBCDIC code page **1141** (the encoding for the mojibake block).

---

### 3.2.2 — The mojibake block: EBCDIC cp1141 → Beaufort

#### Step A — Find the right text encoding (the "one for one, four for one" hint)

The mojibake block looks like raw bytes viewed in the wrong character set. Depending on your editor you'll see `?` / box-drawing characters (`╬╚,╬°%_...`) — the classic sign of a bad encoding. Here is the block exactly as it appears in a CP437/box-drawing view (verbatim):

```
╬╚,╬°%_┴°°╟%═╧/╟╚:_Ў°├╤°═╠?╟/°╚═,::╚┼╤,├╧°═`/╚?╧`>%┴┬╚╔╧├├╬┼///╠Ў├%╩╠╬?,%╤┼??╠┴╤┴╠Ў`╧╧═,══[└%├╧°╧┴,?┼╦>┼┬╬╚:_>╚┴═%╟°═[╟_╩/┬╤╤┴Ў°╚╬[/╔┬╦°╔/═╟°_└Ў╔╟/╔╟═`└└╤╧┼╠╬╠┼°?├/╔╤:╦┴>╚`┴╦╔_┼[╟═/:_`╟_>╩┬:╤?`╟═[╬╔:[├_╧╠?╚?_?┬%├┴┬%[>┼°°╦┴%╦>%╧/┴╟[>╧╠:>/`>/[┴/:╟├:┴═>°┴┴╧Ў╬╟Ў`╦╔Ў°°?╦/%/┬:═/°%°°°╚┴/├╬╬>:°╩`╟╦>,Ў═╠╦_,═┬>>╤_?°═,?Ў┴>╦>%├╠├/┬┼┴═Ў_`╔┬╔╧╚>_:╤╚┬╚╔╧═,═╧├>╠_├°┴°╠═╤╧═╠╔╔╬┼╧┼°:°°╚>┼═`/%?/╬╦>,°°═╟?╟,[/:╩┼╟_╩°┬╟╤[┴┼╦Ў└>╚╚╚┴°╔└_:╩,└┬╦╚╤/┬>/╦Ў_`╚┼╟╔╟╤_[/└┼Ў╬%╟═╬╔///┬/┬`╚╠╔╟┴╚╬>°╦,>┬╤>°╠╠╧:╩,├[:Ў_╟°╟┴:Ў_`└,╔╚╔╩╤╠%`╟└?%╟═?[°?┴[╧/,/├?_%═?└/?╠_╟╠,╤┴╟┴,┼,╤╚═┴%_`>┬°═╟?╬?┬%°╤`Ў/,┬└═╠┬═%°├>>╚[├_°╔└╦├└,[/╬/:╟/,╤┴°┴%`╬/┬┬,?╤╚`[├╬═╦╟,┬[Ў╧:═/└╤╬├_┼Ў└_┬/╧:╟_>┴,┴%╟═?[°`,═╟_>╠╤>╤╩┴┼Ў╔:%┴>┬`┴╠┴_>°═[/%┴┴╤/Ў╬╩Ў_`╟└_?└%┴?°╔,╔>>:╔┬??╚>╔_[`┬_└╤/Ў╠_╩└__>╔`┬┼╚%%╔,[╤:═╤╟_Ў╔°╬╤┴╟╠╧/╚%╤°╤╚═└?╚╦├╔┼:_/,_╟>°╔:╤>`╠╚:?┼`┼╤┼╬╚_╧┬╚┼╟%°╠╚╚°┼╤├?╟╦┼┴_°,°╤`/╚═└?_/`╔╚:╧╚═╚%`_╚╧°°═┬_╚╧╧═╟_>╧Ў°╟└╟,╩%├%_:╤>═╦╟°╟╩═╤╚═>╤╤┴└╬├└╤╩┴╬└°°%_╤┬╠╩╚┴╟%╔╧`%╧╚:_/╔┴┴/╧╟`╧┬/:╦╤╦_╩>╚┴╧/├╠┼╬└┬_Ў°:°_└╤/┼//╤╟╩Ў╦_╩>╚┼╧╔,[╔°,[╤╧╔Ў╬╩╧[?╚Ў_╩:/:╟╚`/┴?╚?╚═╟╩?╧`>├_°╔└[┴┴┼[┼╚╤╚_[>°└╔>:,╬>°°╔╦Ў╩>┼Ў┴╧/`└Ў├%╧:═╚`┴%╦_┬`╠╧╔:_═╧╟Ў╬╠?╦┴%/°///,_╔>,Ў>╚┴Ў,°:╧╚?`╚/╩:╔╧,%╧╔[?╧:═/,┴╤╔╦┼═>═┬:[═/?`┴┼%╚,╧╟╧├>╤┴°╤╔┴┼└,`╔╠╔╔?╔═╧╤>┼┴[Ў┴_/:°╔%╔╧┼`,┴/Ў?═__┴//╬╤┬Ў%┴└╧├═┬╦[Ў°╚╦├┴╔╠═╠┴╟╧╔`└╩┴>/>╩┴%╦├═%├╚°_╔_[?╔┴╚╬,%%┬_└┴,╟:╩╠╤╔╦╠`╬╔Ў└┼:_/>°╔╟╟╦>╧┼╦╔,╚╧?└╩╬:>__┼?_?└╤Ў°┬?°╔╧°╚?_╤>>╤╟├°═%╦°═[┼┬_?╠┴╤┴/═╬└╤/[┼Ў╤╔/═┼╤`/,╟`╦├?╦╤Ў_/╦╩:,├?╧┼╧╠═┬/═┴°╤Ў╬╩Ў_`╟╦_╤╧°`┴°/_╔:`%╧//┴╧/Ў┴%`┬┴/╧?┬╬╔[╬╧://Ў═,╚╬═,═└╠:╚┬╟├┼/[└/├╬╦_╤╧,┬╟%├╤┴└°═╟,[:╧%┴>/,┴╚,╟,%_┬%╚╩`╬/,┴╚═╟,╟,╟°°_`╬╬└?┼°╧╟╚╧╔╤[``_╔┼?╬╠>?└,└///┬╧┬:/┼└/╟>╔>├╦/?_:/┴┴/╧┴%,╦%╟╔%╧╤┼╤Ў
```

The trick: this text was *saved* in a Latin (ISO-8859-1) encoding, but the underlying bytes were actually meant to be read as **EBCDIC cp1141** (IBM EBCDIC Germany 20273 + Euro symbol — code page 1141). The hint "**one** for **one**, **four** for **one**" → **1-1-4-1** points straight at it.

**Python approach** (brute-force every codec, keep the one that decodes to the most printable ASCII):

```python
import ebcdic  # registers the extended EBCDIC code pages, including cp1141

# `blob` is the raw mojibake bytes pulled from the file.
# We undo the latin "save" step, then re-encode through each codec.
print(blob.decode('iso-8859-1').encode('cp1141').decode())
```

`cp1141` comes out on top with **100% printable output** — confirming the "1141" hint. (Naddiseo's notebook offsets the blob with: `blob_start = file_as_bytes.find(b'four for one.\r\n\r\n') + len(...)`, `blob_end = file_as_bytes.find(b'\r\n\r\n151659')`. A frequency-count showed exactly **26 distinct byte values**, which is why a naïve substitution was tried first — and failed — before the encoding route worked.)

**CyberChef alternative.** Hex-encode the bytes, then use `From Hex` → `Text Encoding Brute Force (Encode)`. Scrolling the results, the **IBM EBCDIC** family produces mostly ASCII, and **"IBM EBCDIC Germany (20273 + Euro symbol) (1141)"** produces complete ASCII — again the "1141" hint. ([Brute-force recipe](https://gchq.github.io/CyberChef/#recipe=From_Hex%28'Auto'%29Text_Encoding_Brute_Force%28'Encode'%29) · the [final recipe](https://gchq.github.io/CyberChef/#recipe=From_Hex%28'Auto'%29Encode_text%28'IBM%20EBCDIC%20Germany%20%2820273%20%2B%20Euro%20symbol%29%20%281141%29'%29) hard-codes cp1141.)

The EBCDIC cp1141 decode yields this letter string (verbatim, lowercase):

```
vtkvplmepphluwahtzmjpfipuxohaptukzztgikfwpuyatowynlebtqwffvgaaaxjflrxvokligooxeiexjywwukuucdlfwpwekogsngbvtzmnteulhpuchmrabiiejptvcaqbspqauhpmdjqhaqhuyddiwgxvxgpofaqizsentyesqmgchuazmyhmnrbzioyhucvqzcfmwxotomoblfeblcngppselsnlwaehcnwxznaynaceazhfzeunpeewjvhjysqjpposalabzuaplpppteafvvnzpryhsnkjuxsmkubnnimopukojensnlfxfabgeujmyqbqwtnmzitbtqwukuwfnxmfpepxuiwuxqqvgwgpzpptnguyaloavsnkppuhohkcazrghmrpbhicegsjdntttepqdmzrkdbstiabnasjmytghqhimcadgjvlhuvqaaababytxqhetvnpsknbinpxxwzrkfczjmhphezjmydkqtqrixlyhdolhuocpoecwakafomluodaoxmhxkiehekgkituelmynbpuhovoblpiyjakbduxbulpfnntcfmpqdsfdkcavazhakiepelyvabbkoitycfvushkbcjwzuadivfmgjdmbawzhmnekelhuocpykuhmnxiniregjqzlenbyexemnpucaleeiajvrjmyhdmodleopqkqnnzqbootnqmcybmdiajxmrdmmnqybgtllqkcizuihmjqpviehxwatlipitudotsfqgzmakmhnpqzinyxtzogygigvtmwbtghlpxttpgifohsgempkpiyatudomayqtzwtutlymtwppubmtwwuhmnwjphdhkrlflmzinushphruituniiedvfdirevdpplmibxrtehlqwylwtzmaqeeawhywbazsismrntewafxgvdbmjpzpmdiagaaihrjsmrntgwqkcqpkciwqjvrwcotjmrzazhtyaeototuhrowynfmpqdceegcgtitmcnpdqnzkvnppqsjrngjewaydjflwzutyelsmbyxwqzmuwhjvxoselapaaakmqnkjntejkpzwtoytarzqwklwqcowzuakeiqsgunubzcuaoyegltkwhwfniepiqegdkyqxqqoquwingecjemazpqlqwgykeajoummeaavibjledwfubscjptsfeqxuxehwqydrenanrelsfulftpmqmcoqetvkllbmdekhzrxiqsxyvqjdgzmanpqhhsnwgsqktwodrvznmmgomodijpbopqwptominnihfpulspucgbmoxeieauvdiacgjiqaugiyakhysfosijmasrzkfowgwxubauepijvrjmyhsmiwpyepamqzylwaaewajelybeawobvqcvwzaajuktvukudxztbhfgacdafvsmiwkbhlfiedpuhkczwlenaketkhklmbltryvaketuhkhkhppmyvvdogpwhtwqicyymqgovxnodkdaaabwbzagdahnqnfsaomzaeeawelkslhqlwigij
```

#### Step B — Beaufort cipher, key `THEMATRIXHASYOU`

The unused hint **"I've designed you a beautiful strategic position"** → **Beaufort** cipher. (Beaufort is a Vigenère-family cipher; usefully, **Beaufort encryption and decryption are the same operation**.)

First, a brute-force/auto-solve of the Beaufort cipher (e.g. dCode or ciphertools) on the EBCDIC string suggests keys beginning **`THEMAT`** / **`THEMATRI`**:

![Beaufort brute-force setup showing keys starting THEMAT](assets/walkthrough/phase3.2-assets/beaufort1.png)

We already independently derived this in §3.2.1: the Matrix screen says *"the matrix has you."* Using **`THEMATRIXHASYOU`** as the Beaufort key succeeds:

![Beaufort success](assets/walkthrough/phase3.2-assets/beaufort-success.png)

> **Beaufort key: `THEMATRIXHASYOU`** ✅ CONFIRMED (3 sources). You can reproduce this on [ciphertools.co.uk/decode.php](https://ciphertools.co.uk/decode.php) (choose Beaufort) or dCode.

**Raw Beaufort output** (continuous, verbatim):

```
yourlifeisthesumofaremainderofanunbalancedequationinherenttotheprogrammingofthispuzzleyouaretheeventualityofananomalywhichdespitemysinceresteffortsihavebeenunabletoeliminatefromwhatisotherwiseaharmonyofmathematicalprecisionwhileitremainsaburdentosedulouslyavoidititisnotunexpectedandthusnotbeyondameasureofcontrolwhichhasledyouinexorablyhereyouyouhaventansweredmyquestionmequiterightinterestingthatwasquickerthantheotherspleaseifyoufindawaytocompletethelastpartofthepuzzletaketheprivatekeyyouveearneditbutpleasetakethistoheartthatwhatawisemanabovehintedatisworthhundredfourtyoftheinvestmentthatswhatusguysatgsmgaretryingtoaccomplishintheendpleasejusthelpusbuilditinsteadofjustwaistingyourlifetimebyhuntingforworthlesspricesandthrophieslikethisimsorrytotellyouthatyouvecomethisfarbutyoullneverfinishthelasttaskiexpectyoutosaybullshitwelldenialisthemostpredictableofallhumanresponsesbutrestassuredthiswillnotbethelasttimeihavedestroyedarestlesssoulandihavebecomeexceedinglyefficientatitthefunctionoftheyouisnowtoreturntothesourcecodesallowingatemporarydisseminationofthecodeyouhopefullycarryreinsertingtheprimebasicsafterwhichyouwillberequiredtoselectfromovertwentythreecipherssixteenencryptionsandorsevenintertwinedpasswordstofindtheactualprivatekeynotethatalsobruteforcingmightberequiredfailuretocomplywiththisprocesswillresultinacataclysmicsystemcrashkillingyourwillpowerwhichcoupledwiththeexterminationofyourwilltoliveandwillultimatelyresultintheextinctionoftheentirenessofyourselfselfgoodluckneverthelessireallyhopeyouretheoneciaobellao
```

#### The full Architect speech (word-split, readable)

This is the continuation of the Architect's monologue after *"Why am I here?"* — quoted in full (lightly word-split; the puzzle text contains some intentional/typo spellings such as "WAISTING", "THROPHIES", "FOURTY", which are preserved):

> YOUR LIFE IS THE SUM OF A REMAINDER OF AN UNBALANCED EQUATION INHERENT TO THE PROGRAMMING OF THIS PUZZLE. YOU ARE THE EVENTUALITY OF AN ANOMALY, WHICH DESPITE MY SINCEREST EFFORTS I HAVE BEEN UNABLE TO ELIMINATE FROM WHAT IS OTHERWISE A HARMONY OF MATHEMATICAL PRECISION. WHILE IT REMAINS A BURDEN TO SEDULOUSLY AVOID IT, IT IS NOT UNEXPECTED, AND THUS NOT BEYOND A MEASURE OF CONTROL, WHICH HAS LED YOU INEXORABLY HERE.
>
> YOU. — YOU HAVEN'T ANSWERED MY QUESTION. — ME, QUITE RIGHT. INTERESTING. THAT WAS QUICKER THAN THE OTHERS.
>
> PLEASE, IF YOU FIND A WAY TO COMPLETE THE LAST PART OF THE PUZZLE, TAKE THE PRIVATE KEY — YOU'VE EARNED IT. BUT PLEASE TAKE THIS TO HEART: THAT WHAT A WISE MAN ABOVE HINTED AT IS WORTH HUNDRED FOURTY OF THE INVESTMENT. THAT'S WHAT US GUYS AT GSMG ARE TRYING TO ACCOMPLISH IN THE END. PLEASE JUST HELP US BUILD IT INSTEAD OF JUST WAISTING YOUR LIFETIME BY HUNTING FOR WORTHLESS PRICES AND THROPHIES LIKE THIS.
>
> I'M SORRY TO TELL YOU THAT YOU'VE COME THIS FAR, BUT YOU'LL NEVER FINISH THE LAST TASK. I EXPECT YOU TO SAY "BULLSHIT". WELL, DENIAL IS THE MOST PREDICTABLE OF ALL HUMAN RESPONSES. BUT REST ASSURED, THIS WILL NOT BE THE LAST TIME I HAVE DESTROYED A RESTLESS SOUL, AND I HAVE BECOME EXCEEDINGLY EFFICIENT AT IT.
>
> THE FUNCTION OF THE YOU IS NOW TO RETURN TO THE SOURCE CODES, ALLOWING A TEMPORARY DISSEMINATION OF THE CODE YOU HOPEFULLY CARRY, REINSERTING THE PRIME BASICS, AFTER WHICH YOU WILL BE REQUIRED TO SELECT FROM OVER TWENTY-THREE CIPHERS, SIXTEEN ENCRYPTIONS AND/OR SEVEN INTERTWINED PASSWORDS TO FIND THE ACTUAL PRIVATE KEY. NOTE THAT ALSO BRUTE FORCING MIGHT BE REQUIRED.
>
> FAILURE TO COMPLY WITH THIS PROCESS WILL RESULT IN A CATACLYSMIC SYSTEM CRASH KILLING YOUR WILLPOWER, WHICH COUPLED WITH THE EXTERMINATION OF YOUR WILL TO LIVE, AND WILL ULTIMATELY RESULT IN THE EXTINCTION OF THE ENTIRENESS OF YOURSELF, SELF.
>
> GOOD LUCK. NEVERTHELESS, I REALLY HOPE YOU'RE THE ONE. CIAO BELLA. O

**Why this matters (it is more than flavour text).** Buried in the monologue are the puzzle's own endgame instructions, which the later phases confirm:

* **"REINSERTING THE PRIME BASICS"** → foreshadows the later **"prime part"** of SalPhaseIon.
* **"OVER TWENTY-THREE CIPHERS, SIXTEEN ENCRYPTIONS AND/OR SEVEN INTERTWINED PASSWORDS ... BRUTE FORCING MIGHT BE REQUIRED"** → the literal scale of the Cosmic Duality endgame, and the reason it has no partial-progress oracle.
* **"WORTH HUNDRED FOURTY (140) OF THE INVESTMENT"** → re-appears as a creator hint about the true value of solving it.
* **"RETURN TO THE SOURCE CODES"** → the SalPhaseIon "return to source" theme.

> ⚠️ **Sourcing note.** The opening line and overall theme are ✅ CONFIRMED across all sources; the *exact ending* (`...CIAO BELLA O`) is single-sourced (Naddiseo's notebook + puzzlehunt agree, but it has not been triple-verified). The speech contains **no embedded sub-puzzle** of its own — it is lore + future instructions, "maybe useful later."

---

### 3.2.3 — The digit string: the VIC straddling-checkerboard cipher

The remaining numeric line is:

```
15165943121972409169171213758951813141543131412428154191312181219433121171617137149110916631213131281491109166131412199114371612126021664313711154112
```

✅ CONFIRMED verbatim (2 sources).

**Observations:**

* Lots of `1`s, and the previous block used a classical cipher — so this is likely another classical cipher.
* A classical cipher that uses digits with one digit appearing very frequently, and that needs a custom alphabet, is the **VIC cipher** (a straddling-checkerboard system). It needs **two "marker"/straddle digits** and **an alphabet**.

**The marker digits** are `1` and `4` — the very same numbers the "one for one, four for one" hint gave us (which also unlocked cp1141).

**The alphabet** is hidden in the second riddle:

> Raising the stakes without extra chances of winning. A **fubcd-king & oracle-queen, thingky mvps**, on a sad board but as wide as the first one seen.

To turn that phrase into a 28-cell straddling-checkerboard alphabet (26 letters + two punctuation cells), strip punctuation, remove repeated letters, then pad with the missing letters plus `.` and `/`. This derivation involved real trial-and-error — there are two documented paths to essentially the same board:

**Path 1 (Naddiseo's derivation):**
1. `fubcd-king & oracle-queen, thingky mvps`
2. → `FUBCD ORACLE THINGKY MVPS`
3. → remove the repeated `C` in oracle: `FUBCD ORA.LE THINGKY MVPS`
4. → append the rest of the alphabet: **`FUBCDORA.LETHINGKYMVPS/JQZXW`**

**Path 2 (puzzlehunt / local, the dominant audited form):** the same letters arrive at the board **`FUBCDORA.LETHINGKYMVPS.JQZXW`** with **digit 1 = `1`** and **digit 2 = `4`**.

The grind to get there (preserved for reproduction): early attempts that removed `king`/`queen` or kept the second `c` produced near-English garbage like `IN5ASEYOUMANAGETO5RA5KTHIS...` (with `5` where letters should be), signalling that the `C`/punctuation placement in `oracle` was the lever to adjust. Moving the `C` and treating the leftover slot as punctuation finally produced clean English.

> ⚠️ **Source disagreement (note for reproducers).** The two boards differ only in the trailing tail and a `/` vs `.`:
> * **`FUBCDORA.LETHINGKYMVPS.JQZXW`** (puzzlehunt / local / VERIFIED — the dominant form)
> * **`fubcdora/lethingkymvpszjqwx.`** (Naddiseo — same letters, different trailing order, `/` instead of one `.`)
>
> Depending on which board a solver enters into a VIC solver, intermediate output can differ. Both derivations were reported to reach the same final plaintext.

Plug into a [VIC-cipher solver](https://www.dcode.fr/vic-cipher) with:

```
alphabet : FUBCDORA.LETHINGKYMVPS.JQZXW
digit 1  : 1
digit 2  : 4
```

![In case you manage — VIC decode success](assets/walkthrough/phase3.2-assets/in-case.png)

**VIC output (continuous):**

```
INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE
```

**Readable:**

> **IN CASE YOU MANAGE TO CRACK THIS, THE PRIVATE KEYS BELONG TO HALF AND BETTER HALF, AND THEY ALSO NEED FUNDS TO LIVE.**

✅ CONFIRMED. **This is the phase's plot twist:** the prize private key is described as **split** between "HALF and BETTER HALF" — foreshadowing the two unsolved SalPhaseIon halves (`dbbi`/`faed`) and the later "reverse-binary" master hint. (It also explains the donation requests: "they also need funds to live.")

---

### 3.2.4 — The trailing AES blob (`p32_trailing`) — OPEN / UNSOLVED

The very last item in the decrypted Phase 3.2 text is another OpenSSL `Salted__` AES blob, in the same base64 format as every other blob in the puzzle:

```
U2FsdGVkX1+0Wl49gnWTyiimluu7V3+vl7st0gUt9sWDzNLxDmlPMsDSiuW2a46z
gKlIi8aaqY5gpJPPEzW1n9n3/26qs4zstWtPKF8Zs/BTNN4IiEh4qu18mdC0NAv4
```

**Status: ❌ NOT SOLVED — and largely *un-noticed* by the wider community.** Internal analysis (the repo's endgame ledger) nicknames it **`p32_trailing`**:

* It is an 80-byte ciphertext with **salt `b45a5e3d827593ca`**. A correct key would be instantly obvious (≤79 readable plaintext bytes).
* The chess-flavoured clue immediately preceding it — *"A fubcd-king & oracle-queen, thingky mvps, on a sad board but as wide as the first one seen"* — was investigated as a possible **board/coordinate construction** that builds this blob's key. The phrase's only *confirmed* purpose, however, is to supply the **VIC alphabet** (§3.2.3); no concrete board position is given from which to derive a key.
* **The lead is currently CLOSED as a dead end:** `p32_trailing` resisted ~288 Phase-3.2-derived candidate answer strings, the raw pre-Beaufort EBCDIC letters string, the VIC digit string (forward and reversed), the Phase-2 chess FEN, reused chain keys, and a full ~370,000-word dictionary (tested both as a literal passphrase and as `sha256hex(word)`). None produced a valid decrypt.

> ⚠️ This trailing blob is **genuinely open**. It is one of the few small, instantly-verifiable concrete leads left in the puzzle, but every documented attempt has failed. It is distinct from the SalPhaseIon `salph_inner` blob and the final Cosmic Duality blob.

---

### 3.2.5 — Summary of canonical values (Phase 3.2)

| Item | Value | Status |
|---|---|---|
| Phase 3.2 decrypt key | `sha256("jacquefresco…principle")` = `250f37726d6862939f723edc4f993fde9d33c6004aab4f2203d9ee489d61ce4c` | ✅ CONFIRMED |
| Phase 3.2 salt | `eefc4c5befc1656a` | ✅ CONFIRMED (extracted) |
| First `...` blank | `"why" am I here?` | ✅ CONFIRMED |
| Second `...` blank | `Wake up, you… The Matrix has you` | ✅ CONFIRMED |
| Mojibake encoding | IBM **EBCDIC cp1141** (hint "one for one, four for one" → 1141) | ✅ CONFIRMED |
| Letter cipher | **Beaufort** (hint "beautiful strategic position") | ✅ CONFIRMED |
| Beaufort key | **`THEMATRIXHASYOU`** | ✅ CONFIRMED (3 sources) |
| Beaufort output | the full **Architect speech** (`YOURLIFE…CIAOBELLAO`) | ✅ CONFIRMED (exact ending single-sourced) |
| Digit string | `15165943121972409169171213758951813141543131412428154191312181219433121171617137149110916631213131281491109166131412199114371612126021664313711154112` | ✅ CONFIRMED (verbatim, 2 sources) |
| Number cipher | **VIC** (straddling checkerboard) | ✅ CONFIRMED |
| VIC alphabet | `FUBCDORA.LETHINGKYMVPS.JQZXW` (Naddiseo variant: `fubcdora/lethingkymvpszjqwx.`) | ✅ CONFIRMED (dominant form; ⚠️ source variant noted) |
| VIC marker digits | `1` and `4` | ✅ CONFIRMED |
| VIC output | **"IN CASE YOU MANAGE TO CRACK THIS THE PRIVATE KEYS BELONG TO HALF AND BETTER HALF AND THEY ALSO NEED FUNDS TO LIVE"** | ✅ CONFIRMED |
| Trailing AES blob `p32_trailing` | `U2FsdGVkX1+0Wl49gnWTyiimluu7V3+vl7st0gUt9sWDzNLxDmlPMsDSiuW2a46z` `gKlIi8aaqY5gpJPPEzW1n9n3/26qs4zstWtPKF8Zs/BTNN4IiEh4qu18mdC0NAv4` (salt `b45a5e3d827593ca`) | ❌ UNSOLVED |

> **Where Phase 3.2 leaves us.** Phase 3.2 was the publicly-solved frontier by the **end of 2019** — no one had cracked past the trailing AES blob and the speech's "rest of this phase" interpretation at that point. The path *forward* did not come from this blob at all: it came from the parallel **Decentraland → SalPhaseIon** route (the "HASHTHETEXT" audio hint + the "Roses are White" poem), covered in the next section. The Architect's speech and the "HALF and BETTER HALF" twist are the conceptual keys to that endgame; `p32_trailing` itself remains an open, unexplained loose end.

**From-zero concepts introduced here:** EBCDIC / IBM code page 1141 · mojibake (wrong-encoding garble) · text-encoding brute force · the Beaufort cipher (a Vigenère-family cipher where encrypt = decrypt) · the VIC cipher and straddling-checkerboard (digits → letters using two "marker" rows) · how a riddle can *define a cipher alphabet*.

</details>


---


---

## BLOQUE 3: TABLAS ÍNTEGRAS DE `hj_docs_CREATOR-INTEL.md`

*(Volcado completo de C1..C27, B1..B8, H1..H9 y O1..O19)*


# The Three Books — Creator Intel

Everything the puzzle's creator (**@SoWut / "Jrk Bgrt"**) has *directly* handed solvers, sieved from all **445** of his Telegram messages (2019–2026) and cross-checked against the confirmed walkthrough. It is split into three books:

- **📕 The Rulebook** — his *direct, logical* statements about the puzzle and how to solve it (the hard constraints), with the **irony/banter quarantined** so you don't chase jokes.
- **📗 The Hintbook** — every hint he delivered in *code* (binary, cipher, audio, image, a released hash) and its **verified decode**.
- **📘 The Openbook** — every piece of the whole walkthrough that is **decoded but still unused** — the inventory of unspent ammunition for the open endgame.

> **Why this matters.** The endgame (Cosmic Duality) is genuinely unsolved. The creator has repeatedly said the answer is *"in front of your eyes"* and that *no internet is needed to solve* — i.e. everything required is already in these pages. These books collect exactly that: the constraints your solution **must** satisfy, the hints already given, and the pieces not yet spent. Provenance is the creator unless noted; confidence is tagged. Nothing here claims a private key — the prize is unclaimed.

---

<details open><summary><b>📕 BOOK I — THE RULEBOOK</b> · the creator's direct logical constraints (click any group)</summary>

The creator rarely gives away values, but he *has* stated many hard rules about the puzzle's **shape, mechanics, and output**. Any correct solution must be consistent with every rule below. Each cites the source; jokes are separated into the **Banter graveyard** at the end so nobody wastes time on them.

<details><summary><b>§A · Hard constraints</b> — a solution MUST satisfy these</summary>

| # | The rule | Source | What it means for the search |
|---|---|---|---|
| **C1** | The final output is a **regular Bitcoin private key**. | 2024-01-26 | Produce a **WIF** (`5…` / `K` / `L…`) controlling `1GSMG1JC9…`. A "solve" is ONLY a key that moves the coins on-chain. |
| **C2** | The final step is a **decrypt**; the key is **stored online, encrypted**. | 2021-08 (#7830/32/34) | The cosmic blob is the hosted encrypted key; solving = deriving its passphrase (same AES chain as every phase). |
| **C3** | It **is solvable** — "might appear unsolvable, but it's not." | msg 8360 | Never conclude unsolvable. |
| **C4** | **No internet is needed to solve** — everything is already in hand (internet only to *claim*). | 2023-11-24; #9607/#9639 | The answer is **derivable from material already decoded** — don't look for external data. Strongest evidence it's a *lens/operation* on what we hold. |
| **C5** | **Primes are required** to proceed — but the *set* is not creator-given (`{2,3,5,7}` is a community guess). | 2021-12, 2023-01 (#8000/#8330) | A prime operation is part of the endgame; define the prime set from the puzzle's own structure, not assumptions. |
| **C6** | **Some characters must be "zeroed out."** | 2021-12-25 (#8000) | A delete/nullify step on a string, tied to C5. The Architect's *"reinserting the prime basics"* is the flip side — test insert *and* remove. |
| **C7** | **`yinyang` is a DECODE OUTPUT, not a guess-word — and it is THE gate.** | msg 39237/39224 | Don't test `yinyang` as a key. Find the (ciphertext, key) whose **plaintext contains "ying yang."** Reaching it = same-day solve. As of 2025, **nobody has**. |
| **C8** | The endgame is **select-from-many, not one hash** — "over 23 ciphers, 16 encryptions and/or 7 intertwined passwords; brute forcing might be required." | Architect speech (confirmed) | A select/pipeline/7-part process; a *bounded, logic-pinned* brute-force is sanctioned. |
| **C20** | The private key **is stored online, encrypted**; the solver "will find a way to decrypt it." | #7830/32/34 | Reinforces C2 — the hosted cosmic blob is the target. |
| **C21** | **On-chain / OP_RETURN messages are NOT his** and NOT part of the puzzle. | #12653 | **Discard** the `FromN0E…BellaCiao…1_1…Pi…` OP_RETURN and any blockchain text as a hint — it's dust, already tested null. |
| **C22** | Breaking SalPhaseIon should give **"the feeling of the phase's name"** (SalPhaseIon ≈ **salvation**). | #6497 | A correct `salph_inner` decrypt should read **salvation-themed** — a discriminator beyond mere valid padding. |
| **C23** | The key is retrievable **without** the 2020 hint. | #881 | The 2020 "Roses" poem is convenience, not a dependency. |
| **C24** | **All hints must be interpreted together.** | #8491 | A single hint underdetermines the solve; combine them. |
| **C25** | **Typos are mostly NOT clues** (except the one confirmed `giveit` fix). | #1806/#3345 | Don't over-read spelling artifacts. |
| **C26** | Shape: **~7 parts**; Part III has sub-stages; 3.2 is "the last part." | #1465/#887/#2026 | Consistent with the "7 intertwined passwords." |
| **C27** | The key is recoverable by his **friends/family working together**. | #9595 | It derives from knowable/shareable information — not solver-guessed entropy. Reinforces C4 (derivable). |

</details>

<details><summary><b>§B · Structural leads</b> — real, creator-stated, but partly explored</summary>

| # | The lead | Source | Status |
|---|---|---|---|
| **C9** | There is **"another door"** (a 3rd door / extra piece), still unfound at last check. | 2021-12-02 (#7914); #4590/#1487 | An un-found entry may exist. |
| **C10** | The "another door" index triple = **`{1},{4},{21}`** → a1z26 `A,D,U` (`R=18 A=1 B=2`). | #6884/#6913 | Standalone readings refuted; the letters may only matter *inside* the combine. |
| **C11** | **`#fefefe` = 104 = `101 010`**, the zero-out anchor. | 2021-03-01 | The genesis `#fefefe` cell is the zero-out/select anchor. |
| **C12** | **"Theory of everything" is a valid path** to the key. | 2023-01-12 (#8354) | A grand-unified/physics angle is legitimate, not flavour. |
| **C13** | An **imaginary-number** nudge: "higher than sqrt(-1)"; "an imaginary puzzle would." | 2023-01-12 (#8353/#8356) | `i` / complex numbers may be involved (Phase 2 already used `sqrt(-1)`). |
| **C14** | **Duality / colour thread**: yellow/blue → infrared → "the purple pill" → purple/orange. | 2023-12-26; #6250 | Paired-opposite colour dualities recur; a *second* duality beside yellow/blue. |
| **C15** | Late nudge — **ASCII 127 / DEL**: "I think I'll be going for ASCII 127 myself." | 2024-11-29 (#32613) | DEL (127) as the delete/"zero-out" character (ties C6). |

</details>

<details><summary><b>§C · Status &amp; calibration</b> — where we are (not operations)</summary>

- **C16 · "The hardest part is done."** (2023-08-03) — the remaining step is comparatively small.
- **C17 · "One microstep further → solved the same day."** (2024-11-29) — solvers are very close to the gate.
- **C18 · Still UNSOLVED and VALID** — "Did anyone find yingyang? I don't think so" (2025-04-28); "The puzzle is still valid!" (2026-05-28).
- **C19 · Value framing** — the Architect: "worth **hundred fourty (140)** of the investment." Possibly the number **140** matters; possibly motivation.

</details>

<details><summary>🗑️ <b>§D · The Banter graveyard</b> — creator jokes &amp; teases; DO NOT treat as rules or chase as values</summary>

Some of the most-quoted "hints" are jokes. Each of these was tried anyway and produced **nothing** — they are listed so nobody re-walks them.

- **B1 · "The only date I give away is the expiry date of neo's passport"** (2021-12-31) — a New-Year Matrix joke. (Tested: 09/11/2001 and every ordering → null.)
- **B2 · "You only need the last number of pi"** (2024-11-29) — pi has no last digit → banter. (Tested: pi-digit forms → null.)
- **B3 · `{30},{2},{77}`** — a **Cyberpunk-2077** joke, not an index triple.
- **B4 · "Only -41,-17 matters"** — a **Decentraland parcel coordinate**, not a cosmic hint.
- **B5 · "42"** — Hitchhiker's banter (theory-of-everything-adjacent at most; the literal key is null).
- **B6 · The 2026-01-01 "tiny hint"** — the binary decodes to *"Happy new year … here's a 'tiny hint' <3"* — the "tiny hint" is itself the tease. No payload.
- **B7 · Purple carrots / Dutch orange** — a colour-theme aside, not an operation.
- **B8 · Emotional / logistics chatter** — "it was nice knowing you all," "16$ fee," "see you in 4 years," the killswitch musing.

> ⚠️ "Banter" ≠ "meaningless": some jokes are *thematic* (passport→Matrix, 42→ToE, purple→duality) and so reinforce §B themes — but **none is a literal value to test.**

</details>

</details>

---

<details open><summary><b>📗 BOOK II — THE HINTBOOK</b> · the creator's coded hints &amp; their verified decodes</summary>

The creator likes to deliver a hint *in code* and let solvers crack it. Here is every coded hint, how it decodes, and the verified plaintext. Notice the recurring encoding families — **spiral-binary→ASCII, stereo phase-invert spectrogram, reversed-binary→ASCII, a1z26, EBCDIC/Beaufort/VIC** — all classical + encoding, never modern crypto. Expect them again in the endgame.

<details><summary><b>The nine coded hints</b> (click to expand each decode)</summary>

| # | When | The code (as posted) | Decode method | ✅ Verified plaintext / meaning |
|---|---|---|---|---|
| **H1** | 2019 | the 14×14 colour genesis grid | black/blue=1, white/yellow=0; **CCW inward spiral**; 8 bits/byte → ASCII | `gsmg.io/theseedisplanted` + the row/col 1-counts → `matrixsumlist`. |
| **H2** | 2019-04-22 | `5ac40783…0b746f75` | it's `sha256(the Phase-1 answer)` | A **checkpoint** — `sha256("theflowerblossoms…concretesurface")` reproduces it. He hands you a hash to test answers **offline** (the origin of "no internet to solve"). |
| **H3** | 2019-05-17 | `giveit = givetit` | a typo-fix instruction | Fixes a Phase-3 mistake. The hash-confirmed answer is `giveitjustonesecond`; `givetit` was later called "the biggest blunder." Use `giveit`. |
| **H4** | 2020-01-14 | *"Roses are White but often Red. **Yellow has a number and so does Blue.** Go back to the first puzzle piece…"* | read as instruction | Points to the genesis **blue/yellow numeric payload** (`matrixsumlist`) and that the first image hides **more than one door**. |
| **H5** | 2020-02-20 | a Decentraland screenshot | read the location | LAND parcel **-41,-17** — where the audio clue lives. |
| **H6** | (asset) | `puzzlepiece.mp3` — stereo audio | **split stereo, phase-invert one channel, mix to mono, spectrogram** | The word **`HASHTHETEXT`** → instruction: SHA-256 the opening-image text. |
| **H7** | 2021-12-02 | `There is Another D O O R` | letters, one per line | **"Another DOOR"** — a further, still-unfound path exists. |
| **H8** | 2023-02-23 | a 161-byte binary string | **reverse the bits within each byte, then reverse the whole byte sequence**, read ASCII | **`yellowblueprimes matrixsumlist lastwordsbeforearchichoice yinyang wewontgiveawaythepassword itsinfrontofyoureyesbutyourenotseeingit verylaststepisatruegiveaway promised`** — THE master hint: the four Cosmic ingredients, then the taunt. |
| **H9** | 2026-01-01 | a 152-byte binary (standard ASCII this time) | 8-bit groups → ASCII | *"Happy new year! Make the best of everything. Oh, and here's a 'tiny hint' <3."* — the "tiny hint" is a tease (see B6). |

</details>

<details><summary>Why <b>H8</b> is the load-bearing hint</summary>

**H8** (2023-02-23) is the *only* source that names the four Cosmic-Duality ingredients — `yellowblueprimes · matrixsumlist · lastwordsbeforearchichoice · yinyang` — and it deliberately **withholds how to combine them**: *"we won't give away the password; it's in front of your eyes but you're not seeing it; the very last step is a true give-away; promised."*

Its own encoding is telling: **reverse the bits in each byte, then reverse the order of the bytes** — a self-inverse ("involution") transform. That the creator chose a bit/byte-reversal to *deliver* the ingredient list is a strong hint that the **endgame combine may itself use reversal** at the bit or byte level. And "it's in front of your eyes" (with "no internet needed to solve," C4) says the missing combine is a **lens/operation on material already in hand** — not a new decrypt.

</details>

</details>

---

<details open><summary><b>📘 BOOK III — THE OPENBOOK</b> · every decoded-but-unused piece (unspent ammunition)</summary>

The walkthrough is fully solved through Phase 3.2, and along the way it produced many **confirmed** values, tokens, and blobs that have **never been spent** toward the endgame. This is the inventory — each with its value, why it's still unused, and whether it's been tried. When picking a next move, prefer an item marked **UNTOUCHED**.

<details><summary><b>A · Decoded tokens &amp; values not yet spent</b></summary>

| # | Piece | Confirmed value | Why still unused |
|---|---|---|---|
| **O1** | `matrixsumlist` byte-form | rows `610876654997879`, cols `8108108736759668` (both total 101) | The exact byte-form the combine wants is **ambiguous** (the `10`s parse ≥4 ways). Ingredient #2. |
| **O2** | `enter` | the word (spliced *into* salph_inner's base64) | Decoded but **unused**; its splice POSITION may be a byte-offset / delimiter marker; may pair with `thispassword`. |
| **O3** | `thispassword` | the word | Decoded but **unused**; self-referential — may be the `salph_inner` key ("enter this password"). |
| **O4** | `lastwordsbeforearchichoice` (#3) | the literal token | The *name* implies a **value never substituted** — the actual last speech lines before the Architect's choice. Literal-vs-span **unresolved**. |
| **O5** | `shabef` / `anstoo` | `shabef`=sha256; `anstoo` (="ans too"?) | `anstoo`'s exact role is unresolved (a second answer? a suffix?). |
| **O6** | `#fefefe` cell | genesis cell at spiral index ~103/104 | The zero-out **anchor** — the specific zero-out use is unexploited. |
| **O7** | Phase-2 coordinates | 51°52'28"N 4°24'23"E | A consistency check (SafeNet HQ) — never reused as endgame material. **UNTOUCHED** (low odds). |

</details>

<details><summary><b>B · Undecoded ciphertexts</b> — the self-verifying oracles (any right key is instantly obvious)</summary>

| # | Blob | salt · size | Note |
|---|---|---|---|
| **O8** | `salph_inner` | `3ab585348552415d` · 80 B | Its plaintext should read **salvation-themed** (C22) — a discriminator for a hit. |
| **O9** | `p32_trailing` | `b45a5e3d827593ca` · 80 B | An oracle at the end of Phase 3.2, largely un-noticed. |
| **O10** | 4th orphaned blob | `74c974e3f92e64b5` · 96 B | A fourth oracle, barely explored — the **least-explored** of the four. |
| **O11** | `dbbi` (91) / `faed` (570) | a–i base-9 blocks | The hoped sources of `yellowblueprimes` / `yinyang`. `faed` looks near-random (index of coincidence ≈ 0.118). |
| **O12** | `cosmic` | `2d3f6fe06dc950e6` · 1344 B | The prize blob (no partial-progress oracle). |

</details>

<details><summary><b>C · Decoded instructions not yet operationalised</b></summary>

- **O13 · The Architect's endgame phrases** — *"return to the source codes · reinserting the prime basics · select from 23 ciphers, 16 encryptions and/or 7 intertwined passwords · worth 140."* Decoded, but the operational meaning is unused (the pipeline is blind without the `yinyang` value; the number **140** is never placed).
- **O14 · The chess board-construction** — *"a fubcd-king &amp; oracle-queen, thingky mvps, on a sad board but as wide as the first one seen."* Only the VIC **alphabet** is confirmed used; the "board → a key for `p32_trailing`" reading is unexploited.

</details>

<details><summary><b>D · Creator leads still un-cashed</b> — flag for a test</summary>

| # | Lead | Note | Status |
|---|---|---|---|
| **O15** | **"Infrared"** (2021-03-05) | a one-word lead in the colour thread; note infrared = **invisible** light (↔ "in front of your eyes"). | **Tested null** as a direct key (`infrared` + colour-thread variants → nothing). The "invisible/stego" reading folds into the (already-exhausted) genesis image forensics. |
| **O16** | `{1},{4},{21}` → `A,D,U` | the "another door" a1z26. | Standalone refuted; open only as a combine element. |
| **O17** | theory of everything / imaginary numbers | ToE is "a valid path"; "higher than sqrt(-1)." | The literal keys are null; the **concept** is un-cashed. |
| **O18** | *"Are you really looking for JUST the btc…?"* | implies MORE than the BTC (obscure intel / a second layer). | **UNTOUCHED** (soft). |
| **O19** | Jacque Fresco / Venus Project (2026) | a Phase-3 "Free Will" thematic re-nod. | **UNTOUCHED** (soft). |

</details>

<details><summary>How to use the Openbook</summary>

Shop the **UNTOUCHED** rows first (**O10** the 4th orphaned blob is the least-explored oracle; O15 "Infrared" was tested → null). But note: everything in §B/§C ultimately needs the **`yinyang`** value (a decode output) or the **combine** pinned — so the single highest-leverage act remains **making a self-verifying oracle's plaintext readable** (salvation-themed for `salph_inner`, per C22). The prize address is a *vanity* address, which proves its key is **random and only lives inside the cosmic blob** — so no shortcut from `dbbi`/`faed` can produce the key directly; the combine is unavoidable.

</details>

</details>

---

> These books are living documents, maintained as the creator posts new hints and as more of the walkthrough is decoded. They are analysis of **public** creator statements — no private key, no partial solution, nothing that isn't already on the puzzle's own pages. The 5 BTC bounty (now ~1.25 BTC after two halvings) remains **unclaimed**.

---

## BLOQUE 4: INVENTARIO DE HTMLs ORIGINALES ('SOURCE CODES') DEL REPOSITORIO

Contexto de la pista en Fase 3.2 (Zona B):  

> *"the function of the you is now to return to the source codes..."*  

A continuación se auditan todos los archivos HTML del puzzle en `puzzles/gsmg_5btc` (excluyendo `MAPA_GSMG*.html`).


### 4.1 Archivo: `theseedisplanted.html`

- **Ruta:** `c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\theseedisplanted.html`
- **Tamaño:** 832 bytes (25 líneas)
- **SHA-256:** `7cb766d406008a397f8ae32b3a38ca68b42724bb07b3481deb84baad5c725183`
- **Menciones clave:** `{'gsmg': 2}`
- **Comentarios HTML (`<!-- ... -->`):** 1
  - **Comentario 1:**
    ```html
    <!-- Nice to see you around! Good luck little bunny hunter ;) -->
    ```
- **Atributos `data-*`:** 0
  - *(Ningún atributo data-* detectado)*
- **Etiquetas `<script>`:** 0
- **Bloques de Scripts en Línea:** 0

  **Transcripción completa de `theseedisplanted.html`:**
  ```html
<!doctype html>
<html class="no-js" lang="en">
<head>
<title>GSMG Puzzle</title>
<meta charset="utf-8">
<link rel="icon" href="/img/favicon.png">
<meta name="robots" content="noindex, nofollow">
<meta name="description" content="GSMG Puzzle">
<meta name="viewport" content="width=device-width, initial-scale=1">
</head>

<!-- Nice to see you around! Good luck little bunny hunter ;) -->

<body>
<img src="/img/black_banking - war.png">
<img src="/img/blue_ca.png">
<img src="/img/blue_dig_i.png">
<img src="/img/blue_lock_lo.png">
<img src="/img/red_crypto_gic.png">
<img src="/img/red_n_you.png">
<img src="/img/red_open_lock_n_ing.png">
<img src="/img/red_t.png">
<div style="display: none"><form method="post" action="/phase1verification"><input type="password" name="password"> <input type="submit"></form></div>
</body>
</html>
  ```

### 4.2 Archivo: `gsmg_home.html`

- **Ruta:** `c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\gsmg_home.html`
- **Tamaño:** 35,785 bytes (943 líneas)
- **SHA-256:** `2f896807a859e2f71a2f6e1e8277986af73b80dc0dd79a685a67c7f7f8c3303b`
- **Menciones clave:** `{'matrix': 9, 'fefefe': 1, 'gsmg': 16}`
- **Comentarios HTML (`<!-- ... -->`):** 0
  - *(Ningún comentario detectado)*
- **Atributos `data-*`:** 3
  - `data-command="Trace program: running "`
  - `data-command="WARNING: carrier anomaly "`
  - `data-text="A fully automated crypto trading bot"`
- **Etiquetas `<script>`:** 1
  - `<script >`
- **Bloques de Scripts en Línea:** 1
  - **Script en línea 1 (8523 caracteres):**
    ```javascript
    const stage = document.querySelector("#stage");
        const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)");

        const rain = document.querySelector("#matrix-rain");
        const context = rain.getContext("2d", {alpha: false});
        const terminalLines = [...document.querySelectorAll(".terminal__line")];
        const particleField = document.querySelector("#particle-field");
        const glyphs = "01010101010101010101010101010101010101010101010101010101GSMG.IO5
    // ... [truncado en vista preliminar, total 8523 caracteres] ...
    ```

### 4.3 Archivo: `gsmg_puzzle.html`

- **Ruta:** `c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\gsmg_puzzle.html`
- **Tamaño:** 18,983 bytes (587 líneas)
- **SHA-256:** `372b9de1000dcc363558aa67996c25cc114e57f077d4907616165890b54b9408`
- **Menciones clave:** `{}`
- **Comentarios HTML (`<!-- ... -->`):** 0
  - *(Ningún comentario detectado)*
- **Atributos `data-*`:** 0
  - *(Ningún atributo data-* detectado)*
- **Etiquetas `<script>`:** 0
- **Bloques de Scripts en Línea:** 0

### 4.4 Archivo: `sowut.html`

- **Ruta:** `c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\sowut.html`
- **Tamaño:** 16,900 bytes (158 líneas)
- **SHA-256:** `92e0b1dbbf9ef8e25c94d2ee58f209ffa60b0c33097572af502b98015e93cbbd`
- **Menciones clave:** `{'source': 2, 'matrix': 3, 'architect': 1, 'prime': 3, 'salph': 1, 'gsmg': 4, 'jrk': 1, 'sowut': 7}`
- **Comentarios HTML (`<!-- ... -->`):** 0
  - *(Ningún comentario detectado)*
- **Atributos `data-*`:** 4
  - `data-all="1"`
  - `data-tag="${t}"`
  - `data-cat="${c}"`
  - `data-year="${y}"`
- **Etiquetas `<script>`:** 2
  - `<script src="content/sowut-data.js">`
  - `<script >`
- **Bloques de Scripts en Línea:** 1
  - **Script en línea 1 (6004 caracteres):**
    ```javascript
    (function(){
const D=window.SOWUT,M=D.messages,CATS=['HINT','CONFIRM','META','LORE','ADMIN','BANTER','NOISE'];
const TAGN={P0:'Phase 0 · genesis image',P1:'Phase 1',P2:'Phase 2',P3:'Phase 3',P32:'Phase 3.2',SAL:'SalPhaseIon',COS:'Cosmic Duality',DOOR:'the other door',DCL:'Decentraland',PRIMES:'prime numbers',ZERO:'zeroed-out characters',PRIZE:'prize & halvings',ARCHI:'Architect / Matrix lore',HINT2020:'2020 hint (poem)',HINT2023:'2023 master hint',HINT2026:'2026 new-year hint',KEY:'key format / 
    // ... [truncado en vista preliminar, total 6004 caracteres] ...
    ```

### 4.5 Archivo: `index_walkthrough.html`

- **Ruta:** `c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\index_walkthrough.html`
- **Tamaño:** 5,110 bytes (74 líneas)
- **SHA-256:** `a0cf87db77a54fe153eb0358f80e69f3a10ec304d9586f38ad7da0a6cd5764d9`
- **Menciones clave:** `{'source': 5, 'code': 3, 'gsmg': 13, 'sowut': 1}`
- **Comentarios HTML (`<!-- ... -->`):** 2
  - **Comentario 1:**
    ```html
    <!-- routed views render here -->
    ```
  - **Comentario 2:**
    ```html
    <!-- offline QR generator (classic script → window.qrcode), used by the Donations view. No network at runtime. -->
    ```
- **Atributos `data-*`:** 0
  - *(Ningún atributo data-* detectado)*
- **Etiquetas `<script>`:** 2
  - `<script src="assets/js/lib/qrcode.js">`
  - `<script type="module" src="assets/js/main.js">`
- **Bloques de Scripts en Línea:** 0

### 4.6 Análisis Cruzado: 'Return to the Source Codes'

1. **¿A qué 'source codes' se refiere el autor?**

   - En Fase 3.2 Zona B, Jrk escribe: `the function of the you is now to return to the source codes...`.

   - Históricamente, los solvers interpretaron esto como volver al código fuente HTML original de las páginas del puzzle (`theseedisplanted.html`, `gsmg.io/puzzle`, o `gsmg_home.html`).

   - En `theseedisplanted.html` está la semilla de la Fase 1 (`puzzle.png`).

   - En `gsmg_puzzle.html` está el canvas interactivo con `matrix.js` y `grid.js` (la espiral 14x14 génesis y los 24 caracteres del hash de SalPhaseIon).

   - En `sowut.html` está la página personal del autor (@SoWut).

2. **Veredicto:**

   El retorno a los 'source codes' conecta directamente con la estructura de la génesis y la preimagen de SalPhaseIon, confirmando que la solución no requiere datos externos de internet (Regla C4) sino reutilizar los componentes originales del puzzle.