================================================================================
BLOQUE 1: TEXTO LITERAL §9.4 A §9.8 DE hj_docs_WALKTHROUGH.md (L1944–L2103)
================================================================================

### 9.4 The UNDECODED `dbbi` (91) and `faed` (570) blocks

Two large a–i blocks at the front of the soup have **never been decoded**. They are nicknamed by their first four symbols. **These are the doorway to the endgame** — the hoped-for sources of `yellowblueprimes` and `yinyang`.

**`dbbi` — 91 symbols** (91 = 7 × 13), the exact string:

```
dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe
```

**`faed` — 570 symbols** (570 = 2 · 3 · 5 · 19), the exact string:

```
faedggeedfcbdabhhggcadcfeddgfdgbgigaaedggiafaecghggcdaiheha hbahigceifgbfgefgaifabifagaegeacgbbeagfggeeggafbacgfcdbeiffaafcidahgdeefghhcggaegdebhhegeghcegadfbdiagefcicggifdcgaaggfbigaicfbhecaecbceiaiceb gbgiecdeggfgegaedggfiiciiififhggcgfgdcdggefcbeeigefibgibgggh hfbcgifdehedfdagicdbhicgaiedaeh ahghhcihdghfhbiicecbiichihiiigiddgehhdfdchcbafgfbhahe agegecafehgcfggggcagfhhghbaihidiehhfdeggdgcih gggggh adahigigbgecgedfcdggaccdehiicigfbffhggaeidbbeibbeiifdgfdhi eeeieeeci fdgdahdiggfhegfiaffigg bcbceh ceabfbed biibfbfdedee hgigfaaigg agbeiichiedifbehgbccahh biibibbib dcbaha idhfahiihic
```

> ⚠️ The `faed` string above is the same as the soup; whitespace within it here is incidental — the canonical contiguous symbol stream is 570 characters long. The repo keeps these in `dbbi.txt` / `faed.txt`.

**Why they resist decode (the exhaustion map):**
- The a–i/o **field-decode** method (the one that worked for `agda`/`cfob`) produces **garbage** for `dbbi`/`faed`. Crucially, `dbbi` and `faed` **lack the `o`(=0) symbol** entirely — so a straight field-decode can never produce decimal values that contain `0` (and `yellowblueprimes`/`yinyang` as decimals *do* contain zeros). This is read as a designed signal: the solver must **insert** the missing zeros at indexed positions *before* field-decoding.
- **All 362,880 (9!) symbol→digit permutations** of the field-decode → garbage (max printable ratio 0.74 for `dbbi`, 0.52 for `faed`).
- All 9! monoalphabetic substitutions; transposition×substitution (3.27M combos); Vigenère/Beaufort periods 1–6; grids; bifid; base-81; alternate base reads — **all garbage**.
- Treating `dbbi` as **binary** via the verified `fefefe is 101010` rule (per-symbol map `f→1, e→0`, prime-valued symbols zeroed) — flat 7/8-bit reads, subset bit-maps, both polarities, grid re-index (rows/cols/diag/boustrophedon/transpose/reverse), bitmap render — **all noise**. And it is **mathematically too small**: 91 bits → max ~13 chars, cannot hold the 16-char word "yellowblueprimes". So `dbbi` must encode a **computed number**, not the literal word.
- `faed`: **index of coincidence ≈ 0.118** (essentially random) → it is **not enciphered English**; not a `Salted__` blob, not block-aligned, not compressed, not a yin/yang self-complement (halves correlate ~0.10 = chance). The creator (2020-08-02) hinted "the second half will probably be used for **another puzzle**, or not at all" — so `faed` may not feed cosmic at all; it could itself be the unfound "other door" payload, or itself be keyed/encrypted data.

❌ **UNSOLVED.** The mapping `dbbi → yellowblueprimes` and `faed → yinyang` is a **community guess, not a result.** ⚠️ The repo's own dead-end ledger records the literal string `yellowblueprimes` is **absent from `dbbi` in every tested base**. (The citation of GitHub issue #56 for these nicknames is **mismatched** — issue #56 contains none of the terms `dbbi/faed/yellowblueprimes/yinyang/91/570`; the nicknames trace only to this repo's `index.html`.)

---

### 9.5 The `salph_inner` AES blob

Between the two `shabef` markers sits a standard OpenSSL `Salted__` AES base64 envelope, split by the `z` separator and by the embedded `enter` binary. Reassembled, the two halves are:

```
U2FsdGVkX186tYU0hVJBXXUnBUO7C0+X4KUWnWkCvoZSxbRD3wNsGWVHefvdrd9z
QvX0t8v3jPB4okpspxebRi6sE1BMl5HI8Rku+KejUqTvdWOX6nQjSpepXwGuN/jJ
```

> Note the soup *appears* to give unequal-length lines and a trailing `shabefanstoo`; once the framing tokens (`shabef`, `anstoo`) and the embedded `enter` are removed, the clean blob is the two 64-char base64 lines above. ⚠️ The `enter` binary is nested **inside** the inner blob's base64: it sits immediately **after** the `z` at position 64 of the first line — and that `z` is itself the blob's 64th base64 character (part of the ciphertext payload), **not** a soup `z`-separator. (Reassembling the blob means concatenating the base64 either side of the nested `enter`, not splitting on that `z`.)

- **salph_inner salt:** `3ab585348552415d` (✅ extracted from the artifact)
- **Size:** 80-byte ciphertext (so a correct key would yield ≤79 readable bytes — an **instant, self-verifying oracle**).

❌ **UNDECODED.** Thousands of candidate keys (all soup tokens, `enter`+`thispassword`, the 2020 "Roses" poem in many normalizations, etc.) → **0 PKCS7-valid hits**. The wrapping text literally states the recipe — `shabef` = **sha256** (see §9.6) of some value derived from "our first hint is your last command" / the 2020 poem — which **nobody has publicly decoded into a value**. The creator's hint "Breaking salphation should give the FEELING OF THE PHASE'S NAME" (SalPhaseIon ≈ *salvation*) suggests the correct plaintext reads salvation-themed.

---

### 9.6 `shabef` = SHA-256, and "four first hint is your last command"

Two soup features tell you the **combine operation** and give the master instruction:

**`shabef` = sha256.** Reading `shabef` as `sha` + `b,e,f`, and applying the a1z26 map (a=1 … z=26): **b=2, e=5, f=6** → `sha` + `256` → **`sha256`**. ✅ CONFIRMED. This is the puzzle telling you the final combine uses SHA-256 — consistent with every earlier phase (`answer → sha256 → AES key`).
- ⚠️ The **double** occurrence of `shabef` may signal `sha256(sha256(...))` (double-hash) or **two separate sha steps** (one per blob). Only single-sha has been seriously tried.
- (This `{2,5,6}` triple also appeared in Phase 2 as the Klingon clue `cha' + (vagh·jav) = 2 + 5·6 = 32`, an apparent deliberate cross-phase seed.)

**"four first hint is your last command".** The soup spells `s h a b e f o u r f i r s t h i n t…`. The two `shabef`s leave the plain English **`our first hint is your last command`**; on-chain OP_RETURN dust posted by solvers confirms the leading word is **`four`** (resolving the `our`/`four` ambiguity → it is **`fourfirsthintisyourlastcommand`**). ✅ The "first hint" is read as the **2020-01-14 "Roses are White" poem** (the genesis-image clue), and the instruction says that poem is "your last command" — i.e. the final recipe. That poem was **never publicly decoded into a value**, and is considered the unsolved heart of the endgame.

> The 2020-01-14 poem (sourced to the creator's Telegram):
> ```
> Roses are White but often Red.
> Yellow has a number and so does Blue.
> Go back to the first puzzle piece without further ado.
>
> It might have shown you only one door, beware that the rabbits nest may contain a whole lot more.
>
> Hush hush.
> ```
> "Yellow has a number and so does Blue" is read as the instruction to compute the two numbers behind **`yellowblueprimes`** from the genesis grid's yellow/blue cells; "rabbits nest may contain a whole lot more" hints the first image holds more than the URL. **Nobody publicly decoded it as a recipe.** ⚠️/❌

---

### 9.7 Cosmic Duality — the endgame (OPEN — unsolved)

**Plain English:** Cosmic Duality is the final, locked box: a large AES-256-CBC blob that, when correctly decrypted, yields the Bitcoin **private key** to the prize. The puzzle's own 2023 master hint **names** the four password ingredients but **deliberately withholds how to combine them** ("we won't give away the password"). **No one has ever decrypted it.**

The theme was first teased on **2022-12-10** with a photo of a real book titled **Cosmic Duality** (from the *Mysteries of the Unknown* series — its cover shows a yin-yang of two galaxies, one bright, one dark):

![2022 cosmic hint](assets/walkthrough/hints/2022-12-10-cosmic.png)

![Cosmic Duality book](assets/walkthrough/hints/cosmic-duality-book.png)

The two stars (bright/dark) map onto the recurring duality: genesis **blue ↔ yellow**, the Architect's **"HALF and BETTER HALF"**, **yin ↔ yang**. ⚠️ The book itself (title/subtitle/ISBN/a specific page) was floated as a possible literal `yinyang` value but never pursued to a result.

**The Cosmic AES blob:**
- **Cosmic salt:** `2d3f6fe06dc950e6` (✅ extracted)
- **Size:** 1328-byte ciphertext (1328 = 83 × 16)
- Wayback archaeology confirms the live SalPhaseIon page `89727c59…` (4592 bytes) contained exactly this soup **plus** the cosmic blob beginning `U2FsdGVkX18tP2/g…` — so the captured `cosmic.txt` is **authentic and complete**. ✅

**The 2023-02-23 official "reverse-binary" master hint.** A seemingly-binary string was posted; each byte is bit-reversed (LSB-first) and the whole string reversed. Decoded, it reads (tokens are self-labeling — the bits literally spell the *words*):

```
yellowblueprimes · matrixsumlist · lastwordsbeforearchichoice · yinyang ·
wewontgiveawaythepassword · itsinfrontofyoureyesbutyourenotseeingit ·
verylaststepisatruegiveaway · promised
```

In plain prose (as the puzzlehunt README renders it):
> yellow blue primes matrix sumlist last words before archichoice yinyang — we wont give away the password its in front of your eyes but youre not seeing it very last step is a true give away promised

✅ CONFIRMED decode (single-source Naddiseo). The **first four** tokens are the believed cosmic **ingredients**:
1. **`yellowblueprimes`** — VALUE must be **computed** from the genesis grid (yellow cells, blue cells, primes 2/3/5/7). **No verified value.** ❌ OPEN. Hoped to come from `dbbi`.
2. **`matrixsumlist`** — ✅ known label; value = genesis row-sums `610876654997879` + col-sums `8108108736759668` (exact byte-form ambiguous, §9.2).
3. **`lastwordsbeforearchichoice`** — ✅ known label (§9.3); the *value* it points to is debated.
4. **`yinyang`** — VALUE from the blue↔yellow / 0↔1 / black↔white duality (and/or the Cosmic Duality book). **No verified value.** ❌ OPEN. Hoped to come from `faed`.

The remaining four tokens are a **taunt**: *"we won't give away the password — it's in front of your eyes but you're not seeing it — the very last step is a true giveaway — promised."* ⚠️ These are **not proven to be only-taunt**; their lengths `[25,39,27,8]` (and the full `[16,13,26,7,25,39,27,8]`) have been floated as possible offsets/indices, but nothing has landed.

**The candidate endgame recipe (⚠️ UNVERIFIED HYPOTHESIS — NOT a solve):**

```
privkey = AES-256-CBC-decrypt(
            cosmic blob,            # salt 2d3f6fe06dc950e6
            key = sha256( "yellowblueprimes"
                        + "matrixsumlist"
                        + "lastwordsbeforearchichoice"
                        + "yinyang" )   # combine op + separators UNKNOWN
          )
```

This is **structurally consistent** with the puzzle's universal `answer → sha256 → AES` pattern and with `shabef` = sha256, but it has **never been shown to work** — every tested guess fails with AES **"invalid padding / bad decrypt"**. The recipe *shape* is itself disputed: GitHub issue #56 instead proposed an **XOR of SHA-256 hashes of seven tokens** (which don't even include `yellowblueprimes`/`yinyang`); issue #69's master key `818af53daa3028449f125a2e4f47259ddf9b9d86e59ce6c4993a67ffd76bb402` was tested directly against cosmic under EVP(hex), raw-key/IV=0, raw-key/IV=salt, and ECB — **all padding-fail**, and its "decrypted payload" was just the Phase 3.2 VIC text copy-pasted. **Both public "SOLVED" claims are fabricated/AI-generated.** ❌ REFUTED.

**Why the endgame is so hard (the structural wall).** There is **no partial-progress oracle**: AES only "fires" (valid PKCS7 + readable text) when the *entire* passphrase is correct. The final key needs **three unknowns simultaneously right** — the value of `yellowblueprimes`, the value of `yinyang`, AND the combine operation — and two-of-three perfect still yields pure random bytes with zero feedback. This is a feedback-free, multiplicative search, matching the Architect's own warning: *"twenty-three ciphers, sixteen encryptions… seven intertwined passwords… brute forcing might be required."*

**The vanity-address insight (rules out shortcuts).** The prize address `1GSMG1…` is a **vanity address** (the `1GSMG1` prefix was brute-forced), so its private key is **random** — NOT derived from any phrase. This definitively kills brainwallet / split-key / any address-derivation approach (86,310 brainwallet + 1,204 split-key derivations confirmed: **0 matches**). The key exists **only inside the cosmic blob**; the sole path is decrypting cosmic.

**What a real solve looks like.** A correct decryption produces a Bitcoin **WIF private key** — a ~51–52 char string starting with **`5`** (uncompressed) or **`K`/`L`** (compressed), since `1GSMG…` is a legacy P2PKH address. (The Architect text says "private key**S**" / "HALF and BETTER HALF," and a second funded address `17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa` (3.75 BTC) exists — so the target may even be a **pair** of keys.) **The only valid proof of a solve is the prize coins moving on-chain.** As of this writing the funds are unmoved.

---

### 9.8 Open frontier — honest status & the most promising loose ends

| Item | Status |
|---|---|
| `matrixsumlist`, `enter`, `lastwordsbeforearchichoice`, `thispassword` (soup tokens) | ✅ SOLVED / reproduced |
| `shabef` = sha256 (combine hint) | ✅ SOLVED |
| `salph_inner` blob (80 B, salt `3ab585348552415d`) | ❌ UNDECODED |
| `dbbi` (91 symbols) → hoped `yellowblueprimes` | ❌ UNSOLVED (community guess) |
| `faed` (570 symbols) → hoped `yinyang` | ❌ UNSOLVED (community guess; may be a separate puzzle) |
| `yellowblueprimes` value | ❌ OPEN |
| `yinyang` value | ❌ OPEN |
| Cosmic combine operation | ❌ DISPUTED / UNPROVEN |
| Cosmic Duality blob (1328 B, salt `2d3f6fe06dc950e6`) | ❌ **OPEN — UNSOLVED** |

There is also a **third, never-noted 80-byte blob** at the **end of the Phase 3.2 plaintext** (`p32_trailing`, salt `b45a5e3d827593ca`, base64 `U2FsdGVkX1+0Wl49…mdC0NAv4`) and a **fourth orphaned** hex `Salted__` blob (salt `74c974e3f92e64b5`, 96-byte ct) — both self-verifying oracles that resist all tested keys. ❌ UNDECODED.

**The most promising untried threads** (each a self-verifying experiment, ranked):
1. **`p32_trailing` (80 B, fresh oracle):** build the chess clue *"a fubcd-king & oracle-queen, thingky mvps, on a sad board but as wide as the first one seen"* as an **actual board/coordinate construction** (14-wide), sha256 candidate FEN/coordinate forms, decrypt. No community history to repeat.
2. **Genesis spiral as the array-indexer** ("if you know how the ARRAY IS INDEXED"): re-index `dbbi` (7×13) and `faed` (19×30) with the exact `matrix.js` CCW spiral, apply the `f→1/e→0` prime-value binary rule, then field-decode.
3. **`yinyang` from the Cosmic Duality book / genesis blue↔yellow duality** (the creator's named gate — "once you hit a yin yang, you'll solve it the SAME DAY", 2023-08-06).
4. **`yellowblueprimes` from the colored-cell index sets ∩ primes** (2020 poem "Yellow has a number and so does Blue"): yellow-set `{5,9,10,15,18,19,21,22,24}`, blue-set `{1,2,3,4,6,7,8,11,12,13,14,16,17,20,23}` (positions counted **from 1**, over the 24 URL characters — counting from 0 these would each be one lower), intersected with prime positions, hashed and tested against the small oracle blobs first.
5. **`salph_inner` keyed by `enter`/`thispassword`/"first hint is your last command"** — recognize success via salvation-themed plaintext.
6. **Zero-INSERTION at prime-indexed positions** before field-decoding `dbbi`/`faed` (the "some characters need to be zeroed out" hint) — never combined with the array-indexing + primes-{2,3,5,7} rule.

> **Bottom line:** SalPhaseIon's four word-tokens are solid and reproducible; the `dbbi`/`faed` blocks, the `salph_inner` blob, and **Cosmic Duality** are **genuinely OPEN**. Treat any "I solved it" post that does not show the prize address `1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe` dropping to zero on-chain as **false**.

</details>


---


================================================================================
BLOQUE 2: INVENTARIO REAL DE OPENSSL (C:\Program Files\Git\usr\bin\openssl.exe) Y ENTRADAS 4-POR-1
================================================================================

--- 2.1 `openssl version -a` ---
OpenSSL 3.5.7 9 Jun 2026 (Library: OpenSSL 3.5.7 9 Jun 2026)
built on: Wed Jun 10 11:53:26 2026 UTC
platform: Msys-x86_64
options:  bn(64,64)
compiler: gcc  -march=nocona -msahf -mtune=generic -O2 -pipe -DTERMIOS -DL_ENDIAN -DOPENSSL_PIC -DOPENSSL_BUILDING_OPENSSL -DNDEBUG
OPENSSLDIR: "/usr/ssl"
ENGINESDIR: "/usr/lib/openssl/engines-3"
MODULESDIR: "/usr/lib/openssl/ossl-modules"
Seeding source: os-specific
CPUINFO: N/A

--- 2.2 `openssl list -commands` ---
asn1parse         ca                ciphers           cmp               
cms               crl               crl2pkcs7         dgst              
dhparam           dsa               dsaparam          ec                
ecparam           enc               engine            errstr            
fipsinstall       gendsa            genpkey           genrsa            
help              info              kdf               list              
mac               nseq              ocsp              passwd            
pkcs12            pkcs7             pkcs8             pkey              
pkeyparam         pkeyutl           prime             rand              
rehash            req               rsa               rsautl            
s_client          s_server          s_time            sess_id           
skeyutl           smime             speed             spkac             
srp               storeutl          ts                verify            
version           x509

--- 2.3 `openssl dgst -sha256` con 4 lineas en stdin ---
SHA2-256(stdin)= 4b40ec3af9889c8940be883b1fa96463b35016f19fd839fca7b0bc5c3090ed85

--- 2.4 `openssl dgst -sha256 v1.txt v2.txt v3.txt v4.txt` (4 argumentos -> 4 salidas) ---
SHA2-256(C:\Users\jahm1997\AppData\Local\Temp\tmpq1kt9l_m\v1.txt)= fb05c99dd329e4ff3245bf2802242f3738d7938cbd14b6fdd1483ca0398d838b
SHA2-256(C:\Users\jahm1997\AppData\Local\Temp\tmpq1kt9l_m\v2.txt)= ae8ece7383c722e7cf4545205a33c4aca6801153b7f892dc8ad7d99bfccce35c
SHA2-256(C:\Users\jahm1997\AppData\Local\Temp\tmpq1kt9l_m\v3.txt)= 771e9e05cc2923fdd2418d65b4f450bfaa3ad7423e87aa461a4ff50109cc1a7a
SHA2-256(C:\Users\jahm1997\AppData\Local\Temp\tmpq1kt9l_m\v4.txt)= c0824faf8af4de8b7d8f77ae08f0c8b62896adc68cefaee61c9fce45937ccebe

--- 2.5 Prueba real `openssl enc -pass file:cuatro_lineas.txt` ---
  Descifrar con `pass:primera` (solo linea 1): rc=1, salida='zc��V0>ˑjr����U�7�G��Rt1�����-\x0c', err='*** WARNING : deprecated key derivation used.\nUsing -iter or -pbkdf2 would be better.\nbad decrypt\n100000000A000000:error:1C800064:Provider routines:ossl_cipher_unpadblock:bad decrypt:providers/implementations/ciphers/ciphercommon_block.c:107:'
  Descifrar con las 4 lineas juntas:         rc=1, salida='', err='enc: Extra (unknown) options: "aes-256-cbc" "segunda"\nenc: Use -help for summary.'
  => Conclusion empirica: `openssl -pass file:` lee UNICAMENTE la primera linea hasta `\n`.

================================================================================
BLOQUE 3: HIPOTESIS 'shabefour first' <-> '1 POR 1 Y 4 POR 1' (GRUPOS A, B, C, D)
================================================================================

[Controles positivos gsmg_oracle.py]
  [PASS] ct_phase2.txt: ASCII_TEXT racha=648
  [PASS] ct_phase32.txt: ASCII_TEXT racha=447

--- 3.1 MODO 1 POR 1 (variables individuales -> sha256_hex) ---
  'theseedisplanted'                               -> sha256=6e3f5a7baf924d8546f5f7af94a43b8424e3c810983f9795eb8451ad4243d860
  'theflowerblossomsthroughwhatseemstobeaconc...'  -> sha256=5ac407837447fba24ba2802e4d1e9aecb4580aa29fef1088cc387c180b746f75
  'causality'                                      -> sha256=eb3efb5151e6255994711fe8f2264427ceeebf88109e1d7fad5b0a8b6d07e5bf
  'causalitySafenetLunaHSM111100x736B6E616220...'  -> sha256=1a57c572caf3cf722e41f5f9cf99ffacff06728a43032dd44c481c77d2ec30d5
  'GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwA...'  -> sha256=89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32
  'jacquefrescogiveitjustonesecondheisenbergs...'  -> sha256=250f37726d6862939f723edc4f993fde9d33c6004aab4f2203d9ee489d61ce4c
  'matrixsumlist'                                  -> sha256=e7546e3076294907ed2a0ecaa9c33062f6e602b7c74c5aa5cc865df0ff345507
  'lastwordsbeforearchichoice'                     -> sha256=77094e7a1591fb81379f1582cf88db5aa6ab8e77176a4d8428a1ff5decfd102d
  'thispassword'                                   -> sha256=74c1d7592daf4f89b0a7ba5e368bb59cc9e19c6a4ebb7f33cd8ccf8f3edacac0
  'enter'                                          -> sha256=e08d706b3e4ce964b632746cf568913cb93f1ed36476fbb0494b80ed17c5975c
  '6108766549978798108108736759668'                -> sha256=1026ee3c63581bc5f1e37ba57ef097cd245e92c601c4e7a210ba9c9cca9669a2
  'ciaobellao'                                     -> sha256=85234fb20c0cc0cfee751947bcd2cf1ecb774ff14a919f57e873273ee35b014e
  '\n'                                             -> sha256=01ba4719c80b6fe911b091a7c05124b64eeece964e09c058ef8f9805daca546b
  'why'                                            -> sha256=2be23c585f15e5fd3279d0663036dd9f6e634f4225ef326fc83fb874dbb81a0f
  'THEMATRIXHASYOU'                                -> sha256=b8de97f4752f353ae8f18bc20afff94c16fec87a230d14aead8572287c2f196c
  'INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBE...'  -> sha256=878b7afacc9e35412e76b8506cc8297fa5aeba5381e108dc421b71a0ab8993d8
  'Why'                                            -> sha256=d3ae14a50bfe463f804c73c9fd16e88c36bf5a0bf4a56f98ae696a91eb2de149
  'FUBCDORACLETHINGKYMVPS'                         -> sha256=18fc099b821badb43117e8fcbf4f6810479aad19305e98a8a9cc0a46bedaefa6
  '479484'                                         -> sha256=03f22da811e74bcd87b7d22b1705cf0f53d634a3e6f1308fe1be21b148000b4d
  'yinyang'                                        -> sha256=9f9d79ece6f5c956063beff2130631da40a37d050cb3813190b58abb17fec3db
  '8686'                                           -> sha256=821a317ba65d56d7ce4cd6124178f8a5497214a8383d4f6346736c3075d03194

--- 3.2 MODO 4 POR 1 (muestra exacta de claves generadas por grupo) ---

  [Grupo A1 (Fases 0..31)]
    4->1 concat(''):      len=305 sha256=8cb10c3c178a60b47cb7043156bb20161d81323b6242241780b020fdb5d97ef1
    a) h1+h2+h3+h4 (256c): 6e3f5a7baf924d8546f5f7af94a43b8424e3c810983f9795... -> sha256=82b429cd2051f6059a0ab9ddf6a799f1f5376409262bf84a43ee3effb901fe01
    b) b1+b2+b3+b4 (128B): sha256=04646f0bc82d5b983cd3e4a9ac3fd604fa8c13598cfb899e165380689029d02f
    c) XOR 4 digests:      c59263db40c05c0cb7679d90e4051ae3a1530fb0544db7b6c6af3b49f6dc627f
    d) pipe encadenado:    601569527a622438f239e389f3e62f66d70c83cecc39a1c7fc430fee9490afb3
    e) four first:         v[:4]='thesthefcauscaus' | h[:4]=6e3f5ac4eb3e1a57 | h[:8]=6e3f5a7b5ac40783eb3efb511a57c572

  [Grupo A2 (Fases 0..32 con URL y SALPH_ENTRY)]
    4->1 concat(''):      len=183 sha256=9fbd8a9f3ed4b28852b90b0800e2d6037c54d92897f267f21cf9422c028ecf19
    a) h1+h2+h3+h4 (256c): 89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a1... -> sha256=77221a7f00dbfcec927392ef93b8816d6dbeff6de4c0ba9d8113c5061de66713
    b) b1+b2+b3+b4 (128B): sha256=de662f4573d3a641ee89ede3d229e85e5f1b23924bb41ce5b7dc2da9e4bb52e4
    c) XOR 4 digests:      1d87b7f9c3556da7c8d2536647a49e10e1c0ae9c627b15747299021bee3d2eb4
    d) pipe encadenado:    3d8b2fd2347904339ff9572072d63a820bb66eee1e1e7ae0b2644385fef7dadc
    e) four first:         v[:4]='GSMGthefcausjacq' | h[:4]=89725ac4eb3e250f | h[:8]=89727c595ac40783eb3efb51250f3772

  [Grupo B1 (4 palabras de la sopa)]
    4->1 concat(''):      len=56 sha256=efc3b94e36ab60d199b39838fa22c41bb82ec0cba0866ee8ebac2f0da1206d3c
    a) h1+h2+h3+h4 (256c): e7546e3076294907ed2a0ecaa9c33062f6e602b7c74c5aa5... -> sha256=ebdd1f4ae8a93dd7b7af16ac2b5dbce7c3d105bd0296d8545742efcc677b4b94
    b) b1+b2+b3+b4 (128B): sha256=f85e2f8fb05adedd6a5c5cd293749c592b6dd3282c18e68e898161b211ac456b
    c) XOR 4 digests:      04118778705b146bdc20d57aa5a8cf9820930e79faeb93a260e0edcf3ad618b6
    d) pipe encadenado:    5c43da28c8f653f5cfca5f0a72d259c59581da355b5b8ba616c876085cf315bb
    e) four first:         v[:4]='matrlastthisente' | h[:4]=e754770974c1e08d | h[:8]=e7546e3077094e7a74c1d759e08d706b

  [Grupo B2 (4 valores sustituidos de la sopa)]
    4->1 concat(''):      len=54 sha256=da23f0718d6765d60d912db29715dae7602c16b637ae4d446045e39523f822fe
    a) h1+h2+h3+h4 (256c): 1026ee3c63581bc5f1e37ba57ef097cd245e92c601c4e7a2... -> sha256=0fc7f20dc79a89d05b010ae3018013232377c384a7a21b71653d04cb7ba0b630
    b) b1+b2+b3+b4 (128B): sha256=b00f0bc5648e96a018258aec543945ab393627cb1eb252076992bebbe42bfd3f
    c) XOR 4 digests:      e07e31ce8af0fb6abe81491b34f8c9f968268fcb4be7c79edacaec28cdddf647
    d) pipe encadenado:    5c4d898a09ce86195e19f94c8bb074f50e70da67e50ad46ea5ad4ec2a900b182
    e) four first:         v[:4]='6108ciaothis\n' | h[:4]=1026852374c101ba | h[:8]=1026ee3c85234fb274c1d75901ba4719

  [Grupo C1 (4 piezas Fase 3.2 con M91)]
    4->1 concat(''):      len=119 sha256=d51dd4bb64f0c1e25a9d9aedb02fdd66fc2da45522aee239d6384912cb112237
    a) h1+h2+h3+h4 (256c): 2be23c585f15e5fd3279d0663036dd9f6e634f4225ef326f... -> sha256=338cc40f7b9cc53a6571415cf5d1cc5c8a7b8566ece7b0ba1b8ce1bebbd0ebaf
    b) b1+b2+b3+b4 (128B): sha256=65a83a1967bd3c6ed9da8ecb237ccbd473b6d457137aeda68eaa2a18cd51f087
    c) XOR 4 digests:      91949ee4eaa825491a8bfab3ead3c2b21644729acd92b14acfd29cc2ef4591f5
    d) pipe encadenado:    3e4ef4e2c91b274369694cf7119e29a59c38f391849f36c38c91921d8be8e9e1
    e) four first:         v[:4]='whyTHEMciaoINCA' | h[:4]=2be2b8de8523878b | h[:8]=2be23c58b8de97f485234fb2878b7afa

  [Grupo C2 (4 piezas Fase 3.2 con VIC22)]
    4->1 concat(''):      len=50 sha256=6f1876b06b4f82f53b600ba338b3558b40f78f906578361b57ebb1a36ac9d8ec
    a) h1+h2+h3+h4 (256c): d3ae14a50bfe463f804c73c9fd16e88c36bf5a0bf4a56f98... -> sha256=ba198aa56b75bed2143449a58b6431ebeb18446ed77083109bc3bf137e1aed36
    b) b1+b2+b3+b4 (128B): sha256=ba1e5c8247ac933ba89347ff43de2c68f77d6fdbcd54410c2e7b9ff8716f81cf
    c) XOR 4 digests:      f6afc578f0c61e7eb7df09b0f474b6ceacac7099ad677cc9425335c1ca8316cd
    d) pipe encadenado:    56a290f9150204c738e1b12c32592a00dff3944cffe3ffc7136020c82d1f34ed
    e) four first:         v[:4]='WhyTHEMciaoFUBC' | h[:4]=d3aeb8de852318fc | h[:8]=d3ae14a5b8de97f485234fb218fc099b

  [Grupo D1 (4 ingredientes #8446)]
    4->1 concat(''):      len=54 sha256=67e733b9253f3607e3a30bd0f0c517e71a9c056566f20fc640aa0330cd576ae7
    a) h1+h2+h3+h4 (256c): 03f22da811e74bcd87b7d22b1705cf0f53d634a3e6f1308f... -> sha256=4314bae64ddd6aa626e895d22ad9f1b10347e1fb37d6530454c02fc9c8352fd1
    b) b1+b2+b3+b4 (128B): sha256=917d3515841962a7c8f8f7e1166123bf2324e00fd21d184b9c8c8714da77faf5
    c) XOR 4 digests:      096af5ca984659919e1a5f3bc621a606fc5c9491a117c94b89c210a87633a07a
    d) pipe encadenado:    4223f2e4e087b77f091279e02417f75eac2c67201e7e6010e8b6528946ec9fdc
    e) four first:         v[:4]='47946108ciaoyiny' | h[:4]=03f2102685239f9d | h[:8]=03f22da81026ee3c85234fb29f9d79ec

  [Grupo D2 (4 ingredientes #8446 con 8686)]
    4->1 concat(''):      len=51 sha256=e22cdb2d52d31552cb0b40d3b3100771edd29c3eb42dd27a4b20dfe02c9b1d81
    a) h1+h2+h3+h4 (256c): 03f22da811e74bcd87b7d22b1705cf0f53d634a3e6f1308f... -> sha256=22949a9b0881c26e6b962b7dbe63bd3afdedd834640c2089aced5f18c5cc6573
    b) b1+b2+b3+b4 (128B): sha256=fa9f5f6bceb2d9571f47c9cb4f3992334c4dc678d21bc93fc4fd1ead8b2eec3d
    c) XOR 4 digests:      14edbd5dd8eec610566d66db945f6f79f58dfd3c959907195f04f623141d5235
    d) pipe encadenado:    612033ae14f4bad0acd9e3c136e068c1e4ee98cfcd924513f4f13d5ef1d8e911
    e) four first:         v[:4]='47946108ciao8686' | h[:4]=03f210268523821a | h[:8]=03f22da81026ee3c85234fb2821a317b

--- 3.3 TODOS LOS CASOS CON PADDING PKCS#7 VALIDO (de 1,552 evals) ---
  Total casos con padding PKCS#7 valido: 6 (esperado por azar ~6.1)
  - [ct_salphaseion.txt | md5] 1x1 sha 'jacquefrescogiveitjustonesecondheisenbergs...'
      len=79B | racha=4 | ratio=0.443 | hex=0643f69987e6ca547184251785cf5c224840fdfd4eebd3422efe82cdd237702f | ascii='.C.....Tq.%...\\"H@..N..B.....7p/.4pJ..G}!....*o..F.t..^...&._.9.'
  - [ct_urlblob.txt | md5] 1x1 sha 'jacquefrescogiveitjustonesecondheisenbergs...'
      len=95B | racha=5 | ratio=0.400 | hex=db12498f003d0719f2cc769fcea1d224ee754beacf78ccf9e2f8dec907765a0a | ascii='..I..=....v....$.uK..x.......vZ..H`| .....cmQhz.^...r.z...+..EN!'
  - [ct_urlblob.txt | md5] 1x1 raw 'ciaobellao'
      len=95B | racha=5 | ratio=0.421 | hex=1aca0722eaea707e3c40ff6041a158090c85218d8674b7f07da57174f5717295 | ascii='..."..p~<@.`A.X...!..t..}.qt.qr....p.@..!s........4...f9?i.A6d!M'
  - [ct_p32_trailing.txt | md5] Grupo A1 (Fases 0..31) 4->1(space) raw
      len=79B | racha=4 | ratio=0.456 | hex=175f887f62ce0f8f57eac5521134b2d4d0260721596797272b523bcfb0f8372f | ascii="._..b...W..R.4...&.!Yg.'+R;...7/....=V.{...r.%.MFx\\.X._....E17.."
  - [ct_cosmic.txt | sha256] Grupo B2 (4 valores sustituidos de la sopa) c) xor_hex
      len=1327B | racha=6 | ratio=0.360 | hex=c404ba5609138ab878b9fb5da9cbc5b84abaf9d94c4011410a02d2cce5971ca7 | ascii='...V....x..]....J...L@.A.........r..I.kYX?....t5"..#z*....zv.{T)'
  - [ct_cosmic.txt | md5] Grupo C1 (4 piezas Fase 3.2 con M91) 4->1(nl) sha
      len=1327B | racha=7 | ratio=0.376 | hex=fd05acee0635879831366c957cc17d07a22b82147334893086e269a6d0fd1053 | ascii='.....5..16l.|.}..+..s4.0..i....S..Vo..Ul.v.qm.......?U..F.......'

================================================================================
BLOQUE 4: TRADUCCION DIRECTA '1 FOR 1, 4 FOR 1' EN dbbi (91) Y faed[:150]
================================================================================
--- dbbi (91 chars) ---
  Original letras:   dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe
  Original 1..9:     4229262833257298125259825775752522758852886212648256634226333726255775325439262667972555125
  d(4)->a(1) letras: abbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfahbeffcabbfcccgbfbeeggecbeacibfbffgigbeeeabe
  4->1 digitos:      1229262833257298125259825775752522758852886212618256631226333726255775325139262667972555125
  Escapes a/d (1/4): db b i b f b h c c b e g b i h ab e b e i h b e g g e g e b e b b g e h h e b h h f b ab f dh b e f f c db b f c c c g b f b e e g g e c b e dc i b f b f f g i g b e e e ab e  (total=84 tokens)

--- faed[:150] (150 chars) ---
  Original letras:   faedggeedfcbdabhhggcadcfeddgfdgbgigaaedggiafaecghggcdaihehahbahigceifgbfgefgaifabifagaegeacgbbeagfggeeggafbacgfcdbeiffaafcidahgdeefghhcggaegdebhhegegh
  Original 1..9:     615477554632412887731436544764727971154779161537877341985818218973596726756719612961715751372251767755771621376342596611639418745567883771574528857578
  d(4)->a(1) letras: faeaggeeafcbaabhhggcaacfeaagfagbgigaaeaggiafaecghggcaaihehahbahigceifgbfgefgaifabifagaegeacgbbeagfggeeggafbacgfcabeiffaafciaahgaeefghhcggaegaebhhegegh
  4->1 digitos:      615177551632112887731136511761727971151779161537877311985818218973596726756719612961715751372251767755771621376312596611639118715567883771571528857578
  Escapes a/d (1/4): f ae dg g e e df c b da b h h g g c ad c f e dd g f dg b g i g aa e dg g i af ae c g h g g c da i h e h ah b ah i g c e i f g b f g e f g ai f ab i f ag ae g e ac g b b e ag f g g e e g g af b ac g f c db e i f f aa f c i da h g de e f g h h c g g ae g de b h h e g e g h  (total=122 tokens)

[Completado en 3.77s]
