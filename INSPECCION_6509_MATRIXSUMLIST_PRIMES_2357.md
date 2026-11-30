=== BLOQUE 1: CÓMO SE OBTENÍAN LAS PARTES 5, 6 Y 7 EN FASE 2 ===
Resumen verificado en hj_docs_WALKTHROUGH.md:
- `ct_phase2.txt` (648 B, descifrado con sha256('causality')) SOLO contiene las Partes 2, 3, 4
  y la ecuación `# X 2 S H 4 Y 0 Q B 15 #`, terminando en `Ok kid, on the highway, let put it in the worst gear.`
- Las Partes 5 (`11110`), 6 (`0x736B6E61...`) y 7 (`B5KR/1r5B/...`) estaban ya en texto plano
  en la página web de Fase 2 (`gsmg.io/choiceisanillusion...`, junto al blob `phase2.txt`).

--- Extracto hj_docs_WALKTHROUGH.md (L623-L638) ---
The page you land on is reached at:

`gsmg.io/choiceisanillusioncreatedbetweenthosewithpowerandthosewithoutaveryspecialdessertiwroteitmyself`

(That URL is itself two Merovingian quotes from *The Matrix Reloaded* stitched together — see Phase 1.)

![Phase 2 page](assets/walkthrough/phase2-assets/phase2.png)

> **Concepts a beginner needs here:** *hash* (SHA-256 — a one-way fingerprint of text) · *AES-256-CBC* (symmetric encryption) · *base64* (the `U2FsdGVkX18…` "envelope" — printable letters that wrap raw bytes) · the `Salted__` header + salt · *hex* and the `0x` prefix · the Bitcoin *genesis-block coinbase message* · *chess FEN* notation · *HSM / SafeNet Luna*.

---

### 2.1 Part 1 — `causality` (decrypting the first blob)

The first section of Phase 2 reads:


--- Extracto hj_docs_WALKTHROUGH.md (L891-L1075) ---
### 2.5 Part 5 — `11110`

The next part ("5binary code") is a long rambling paragraph. Working through it:

> There's a guy who theorised the idea that 'Any linear electrical network with voltage and current sources and only resistances can be replaced at terminals A–B by an equivalent current source Ino in parallel connection with an equivalent resistance Rno'.

This is **Norton's Theorem** (Edward Lawry Norton — and independently Hans Ferdinand Mayer).

> He might have been insecure. His competition might have been that as well. However, after enough belikins this competition tried to become a ruler of a piece of land that's technically the poorest of the entire planet.

(Not fully understood. Possibly "the USA" interpreted via foreign debt as "technically the poorest.")

> 4 rulers have shared the first name of the competition. 2 had the firstname in the surname.

The USA had **four presidents named "John"** (John Adams, John Quincy Adams, John Tyler, John F. Kennedy) and **two with the surname "Johnson"** (Andrew Johnson, Lyndon B. Johnson) — "John" appears inside "Johnson."

> One of the rulers had a number, and dirty too.

→ **JFK** = John **F**itzgerald **K**ennedy (the "number"/middle-initial ruler). (The "dirty" word is debated — one reading ties it to corruption-themed coverage of LBJ; the consensus solve treats the chain as pointing to JFK.)

> Another had a resemblance to Carrey, James Gates, also Simulacra and Simulation.

- **James (Jim) Gates** — American theoretical physicist.
- **Carrey** — actor **Jim** Carrey.
- **"Simulacra and Simulation"** — Baudrillard's philosophy book (a Matrix theme: *"The simulacrum is never that which conceals the truth—it is the truth which conceals that there is none. The simulacrum is true."*).
- (This sentence is otherwise unsolved.)

> Another ruler was at some point a floating zerg house while being under control of the dirty one.. too.

(Unsolved.)

> The one after died too soon.

→ JFK was assassinated; **Lyndon B. Johnson** took over after him.

> Moral: never execute an order that revokes the highest power or you might suddenly get killed. The 5binary code is a part of the piece of this puzzle.

"Execute an order" → JFK's **Executive Orders**. Several have five-digit numbers that look like binary:

1. `11000` — emergency preparedness, Secretary of Labor
2. `11001` — emergency preparedness, Secretary of Health, Education, and Welfare
3. `11010` — amending EO 10713 (Ryukyu Islands)
4. `11011` — emergency board, Trans World Airlines dispute
5. `11100` — President's Commission on Registration and Voting Participation
6. `11101` — emergency board, Eastern/Western/Southwestern Carriers
7. `11110` — amending EO 10289 re: Department of the Treasury
8. `11111` — assistance to remove obstructions of justice in Alabama

**Part 5 = `11110`.** ✅ CONFIRMED *(value)*.

> ⚠️ **Why `11110` (disputed/partly brute-forced).** Both community walkthroughs admit the on-page logic for landing on `11110` over the other seven candidates is a stretch — the value was effectively confirmed by **trying all eight** until the final hash matched. The *thematic* justification offered is **EO 11110** (which directed Treasury actions affecting the Federal Reserve and is sometimes — disputedly — linked to JFK's assassination, matching "never execute an order that revokes the highest power or you might suddenly get killed"). The **value** is confirmed; the **"why"** is ⚠️ UNVERIFIED. The brute-force loop simply iterates `part5 ∈ {11000…11111}` against the Phase-3 blob.

---

### 2.6 Part 6 — the genesis-block hex

> Years later the idea of this _green_ came _back_. Looking at the current state of nature not quickly enough. Afraid for random magic pieces of metal, that moved in directions that science couldn't and still can't explain, coming from places where inspiring papers used to be deposited, a chancellor awaiting banks to be bailed out decided to write an anarchist digital answer to this worlds' misery. Its' raw data after 4 on row 1616 to be one of the last pieces of this part required in order to continue this riddle.
>
> /(aBa, connected enf)

Decoding:

- "banks to be bailed out" / "a chancellor awaiting banks to be bailed out" → the **2008 financial crash**.
- "an anarchist digital answer to this worlds' misery" → **Bitcoin** (created in response to 2008).
- Bitcoin's **genesis block** embeds *The Times* headline *"Chancellor on brink of second bailout for banks."*
- "row 1616" → **line 1616** of the original Bitcoin source code (`main.cpp`), which contains the coinbase scriptSig:

```c
// line 1616 of main.cpp
// txNew.vin[0].scriptSig = 486604799 4 0x736B6E616220726F662074756F6C69616220646E6F63657320666F206B6E697262206E6F20726F6C6C65636E61684320393030322F6E614A2F33302073656D695420656854
```

Part 6 is the hex string **after the `4`**:

**Part 6 = `0x736B6E616220726F662074756F6C69616220646E6F63657320666F206B6E697262206E6F20726F6C6C65636E61684320393030322F6E614A2F33302073656D695420656854`**

This hex decodes to the **reversed** genesis message — "*…sknab rof tuoliab dnoces… ehT*" = "The Times 03/Jan/2009 Chancellor on brink of second bailout for banks" written backwards. ✅ CONFIRMED.

> ⚠️ **Gotcha:** the literal **`0x`** prefix must be kept in the password. Dropping it breaks the final hash.

(Reference source line: `https://sourceforge.net/p/bitcoin/code/133/tree/trunk/main.cpp#l1616`.)

---

### 2.7 Part 7 — the chess FEN

> B5KR/1r5B/6R1/2b1p1p1/2P1k1P1/1p2P2p/1P2P2P/3N1N2 w - - 0 1
>
> And now a buddhist is forced to move. What will be the next situation?
>
> /(aBa, connected not enf)

This is **algebraic chess notation (FEN)**. A "buddhist" (non-violent) move = a move that doesn't take a piece **and** doesn't deliver checkmate. The question asks for the position *after* that move ("the next situation").

![Chess position](assets/walkthrough/phase2-assets/chess.png)

Using a tool like [nextchessmove.com](https://nextchessmove.com/): White is to move and must make the **only** move that does **not** cause checkmate. Methodically testing each white piece, the unique non-mating move is the **white rook to c6**. The resulting position (now Black to move) is:

**Part 7 = `B5KR/1r5B/2R5/2b1p1p1/2P1k1P1/1p2P2p/1P2P2P/3N1N2 b - - 0 1`**

✅ CONFIRMED. (This is a well-known chess problem — it also appears solved on `chess.stackexchange.com/questions/27130/uniquely-satisfying-puzzle` — but you still need to read the FEN. Note the trailing piece-placement change `6R1` → `2R5` and the side-to-move flip `w` → `b`.)

> ⚠️ **Third trap — do not let an engine write the FEN for you.** Rc6 is neither a capture nor a pawn move, so the
> halfmove clock **increments**: any engine or FEN tool will emit `… b - - **1 1**`. The puzzle's password requires the
> author's hand-written `… b - - **0 1**`. We checked both: `0 1` → `1a57c572caf3…`, which decrypts Phase 3 (*"What if
> the merovingian is wrong…"*); the engine-correct `1 1` → `53b27a4e9763…`, which fails with **bad decrypt**. Type the
> FEN exactly as written above.

---

### 2.8 The casing/spacing legend (the `/(aaa…)` clues)

The strings sprinkled through Phase 2 are formatting instructions for how each part must be typed:

| Marker | Where it appeared | Meaning |
|---|---|---|
| `/(aaa, connected enf)` | Part 1 (causality) | **all lowercase**, **no spaces** (`connected enf` = "no spaces") |
| `/(aBa, connected enf)` | Part 6 (genesis hex) | **mixed case — keep as-is**, **no spaces** |
| `/(aBa, connected not enf)` | Part 7 (chess FEN) | **mixed case — keep as-is**, **keep the spaces** |

Decoded: `aaa` = all lowercase · `aBa` = mixed/keep original casing · `connected enf` = no spaces · `connected not enf` = leave the spaces in.

Because parts 2–4 didn't come with an explicit casing marker, their case must be tried (lowercase / UPPERCASE / Title) until the final hash matches. The casing that works in the canonical password is **`Safenet`** (capital S, lowercase rest), **`Luna`**, **`HSM`**.

A reproduction that sweeps casings and the eight EO candidates:

```python
def case_variations(s):
    yield s.lower(); yield s.upper(); yield s.title()

p1 = 'causality'                       # lowercase
part2 = list(case_variations('SafeNet'))
part3 = list(case_variations('Luna'))
part4 = list(case_variations('HSM'))
part5 = ['11000','11001','11010','11011','11100','11101','11110','11111']
p6 = '0x736B6E616220726F662074756F6C69616220646E6F63657320666F206B6E697262206E6F20726F6C6C65636E61684320393030322F6E614A2F33302073656D695420656854'
p7 = 'B5KR/1r5B/2R5/2b1p1p1/2P1k1P1/1p2P2p/1P2P2P/3N1N2 b - - 0 1'

for p2 in part2:
  for p3 in part3:
    for p4 in part4:
      for p5 in part5:
        password = f"{p1}{p2}{p3}{p4}{p5}{p6}{p7}"
        if decrypt_file(password):
          ...   # match: p2=Safenet, p3=Luna, p4=HSM, p5=11110
```

---

### 2.9 The seven parts → Phase 3 key

| # | Part | Value | Status |
|---|---|---|---|
| 1 | causality | `causality` | ✅ CONFIRMED |
| 2 | name (manufacturer) | `Safenet` | ✅ CONFIRMED |
| 3 | latin moon | `Luna` | ✅ CONFIRMED |
| 4 | how so mate | `HSM` | ✅ CONFIRMED |
| 5 | binary code (EO) | `11110` | ✅ CONFIRMED *(value; "why" ⚠️)* |
| 6 | genesis-block hex | `0x736B6E616220726F662074756F6C69616220646E6F63657320666F206B6E697262206E6F20726F6C6C65636E61684320393030322F6E614A2F33302073656D695420656854` | ✅ CONFIRMED |
| 7 | chess FEN | `B5KR/1r5B/2R5/2b1p1p1/2P1k1P1/1p2P2p/1P2P2P/3N1N2 b - - 0 1` | ✅ CONFIRMED |

Concatenate all seven **with no separators** (parts 1–6 contain no spaces; part 7 keeps its spaces):

```
causalitySafenetLunaHSM111100x736B6E616220726F662074756F6C69616220646E6F63657320666F206B6E697262206E6F20726F6C6C65636E61684320393030322F6E614A2F33302073656D695420656854B5KR/1r5B/2R5/2b1p1p1/2P1k1P1/1p2P2p/1P2P2P/3N1N2 b - - 0 1
```

SHA-256 of that full string is the **Phase 3 key**:

**`1a57c572caf3cf722e41f5f9cf99ffacff06728a43032dd44c481c77d2ec30d5`**

✅ CONFIRMED (recomputed, and it chain-decrypts Phase 3).

```
openssl enc -aes-256-cbc -d -a -A -md sha256 -in phase3.txt \
  -pass pass:1a57c572caf3cf722e41f5f9cf99ffacff06728a43032dd44c481c77d2ec30d5
```

> ⚠️ **Two truncation/format traps — read this:**
> 1. **Keep the `0x` prefix** on part 6.
> 2. **Use the FULL chess FEN** for part 7 (`B5KR/1r5B/2R5/…  b - - 0 1`), **not just `B5KR`**. Naddiseo's README prose renders the concatenated password truncated at `…B5KR` — that truncated string does **not** hash to `1a57c572…`. The puzzlehunt README gives the complete, hash-matching string shown above; use it.

> **What this stage reveals:** no Bitcoin private key — Phase 2 is purely a password-building gate. The reward of solving it is the AES key into Phase 3.

**Lessons from Phase 2:** the URL itself is a clue; `...` can mean "replace with a word"; hints are sometimes metaphorical, not literal; and casing/spacing markers (`/(aBa, connected enf)`) are load-bearing for the final hash.

=== BLOQUE 2: INSPECCIÓN DE matrixsumlist + PRIMOS {2,3,5,7} + ZEROED OUT ===
Verificación matriz 14x14: K=86, W=85, F=1 en (7,4), B=15, Y=9
Filas canónicas: [6, 10, 8, 7, 6, 6, 5, 4, 9, 9, 7, 8, 7, 9] -> 610876654997879
Cols canónicas : [8, 10, 8, 10, 8, 7, 3, 6, 7, 5, 9, 6, 6, 8] -> 8108108736759668

--- 2.1 Filtrado y Zero-Out por {2, 3, 5, 7} sobre matrixsumlist ---
Solo primos (comp->0) : filas=[0, 0, 0, 7, 0, 0, 5, 0, 0, 0, 7, 0, 7, 0] | cols=[0, 0, 0, 0, 0, 7, 3, 0, 7, 5, 0, 0, 0, 0] | concat=0007005000707000000730750000
Solo primos (sin comp): filas=[7, 5, 7, 7] | cols=[7, 3, 7, 5] | concat=75777375 | sum=48
Solo comp (primos->0) : filas=[6, 10, 8, 0, 6, 6, 0, 4, 9, 9, 0, 8, 0, 9] | cols=[8, 10, 8, 10, 8, 0, 0, 6, 0, 0, 9, 6, 6, 8] | concat=6108066049908098108108006009668
Solo comp (sin primos): filas=[6, 10, 8, 6, 6, 4, 9, 9, 8, 9] | cols=[8, 10, 8, 10, 8, 6, 9, 6, 6, 8] | concat=61086649989810810869668 | sum=154
Dígitos primos de MSL : 75777375 (sum=48) | comp->0: 0000700500070700000000730750000
Dígitos comp de MSL   : 61086649989810810869668 (sum=127) | prim->0: 6108066049908098108108006009668
Índices primos (idx_1based): filas=[10, 8, 6, 5, 7, 7], cols=[10, 8, 8, 3, 9, 6] -> 10865771088396 | zero_out=010806050007070010808030009060 | solo_primos=5773
Índices primos (idx_0based): filas=[8, 7, 6, 4, 8, 9], cols=[8, 10, 7, 6, 6, 8] -> 8764898107668 | zero_out=00870604000809008100706000608 | solo_primos=77

--- 2.2A 12 parejas ordenadas (w_Y, w_B) en {2,3,5,7} ---
Mode           | (wY,wB) | RowSums (14)                          | ColSums (14)                          | Concat (Rows+Cols)
SoloColor(K=0) | (2,3)   | [5, 6, 3, 3, 5, 4, 5, 5, 6, 5, 2, 3, 5, 6] | [3, 6, 9, 3, 3, 6, 4, 5, 3, 4, 8, 2, 2, 5] | 5633545565235636933645348225
SoloColor(K=0) | (2,5)   | [7, 10, 5, 5, 7, 4, 7, 7, 10, 7, 2, 5, 7, 10] | [5, 10, 15, 5, 5, 10, 4, 7, 5, 4, 12, 2, 2, 7] | 71055747710725710510155510475412227
SoloColor(K=0) | (2,7)   | [9, 14, 7, 7, 9, 4, 9, 9, 14, 9, 2, 7, 9, 14] | [7, 14, 21, 7, 7, 14, 4, 9, 7, 4, 16, 2, 2, 9] | 91477949914927914714217714497416229
SoloColor(K=0) | (3,2)   | [5, 4, 2, 2, 5, 6, 5, 5, 4, 5, 3, 2, 5, 4] | [2, 4, 6, 2, 2, 4, 6, 5, 2, 6, 7, 3, 3, 5] | 5422565545325424622465267335
SoloColor(K=0) | (3,5)   | [8, 10, 5, 5, 8, 6, 8, 8, 10, 8, 3, 5, 8, 10] | [5, 10, 15, 5, 5, 10, 6, 8, 5, 6, 13, 3, 3, 8] | 81055868810835810510155510685613338
SoloColor(K=0) | (3,7)   | [10, 14, 7, 7, 10, 6, 10, 10, 14, 10, 3, 7, 10, 14] | [7, 14, 21, 7, 7, 14, 6, 10, 7, 6, 17, 3, 3, 10] | 1014771061010141037101471421771461076173310
SoloColor(K=0) | (5,2)   | [7, 4, 2, 2, 7, 10, 7, 7, 4, 7, 5, 2, 7, 4] | [2, 4, 6, 2, 2, 4, 10, 7, 2, 10, 9, 5, 5, 7] | 7422710774752742462241072109557
SoloColor(K=0) | (5,3)   | [8, 6, 3, 3, 8, 10, 8, 8, 6, 8, 5, 3, 8, 6] | [3, 6, 9, 3, 3, 6, 10, 8, 3, 10, 11, 5, 5, 8] | 86338108868538636933610831011558
SoloColor(K=0) | (5,7)   | [12, 14, 7, 7, 12, 10, 12, 12, 14, 12, 5, 7, 12, 14] | [7, 14, 21, 7, 7, 14, 10, 12, 7, 10, 19, 5, 5, 12] | 1214771210121214125712147142177141012710195512
SoloColor(K=0) | (7,2)   | [9, 4, 2, 2, 9, 14, 9, 9, 4, 9, 7, 2, 9, 4] | [2, 4, 6, 2, 2, 4, 14, 9, 2, 14, 11, 7, 7, 9] | 94229149949729424622414921411779
SoloColor(K=0) | (7,3)   | [10, 6, 3, 3, 10, 14, 10, 10, 6, 10, 7, 3, 10, 6] | [3, 6, 9, 3, 3, 6, 14, 10, 3, 14, 13, 7, 7, 10] | 1063310141010610731063693361410314137710
SoloColor(K=0) | (7,5)   | [12, 10, 5, 5, 12, 14, 12, 12, 10, 12, 7, 5, 12, 10] | [5, 10, 15, 5, 5, 10, 14, 12, 5, 14, 17, 7, 7, 12] | 1210551214121210127512105101555101412514177712
ConK=1,W=0     | (2,3)   | [10, 14, 10, 9, 10, 10, 9, 8, 13, 13, 9, 10, 11, 13] | [10, 14, 14, 12, 10, 11, 7, 10, 9, 9, 15, 8, 8, 12] | 10141091010981313910111310141412101171099158812
ConK=1,W=0     | (2,5)   | [12, 18, 12, 11, 12, 10, 11, 10, 17, 15, 9, 12, 13, 17] | [12, 18, 20, 14, 12, 15, 7, 12, 11, 9, 19, 8, 8, 14] | 121812111210111017159121317121820141215712119198814
ConK=1,W=0     | (2,7)   | [14, 22, 14, 13, 14, 10, 13, 12, 21, 17, 9, 14, 15, 21] | [14, 22, 26, 16, 14, 19, 7, 14, 13, 9, 23, 8, 8, 16] | 142214131410131221179141521142226161419714139238816
ConK=1,W=0     | (3,2)   | [10, 12, 9, 8, 10, 12, 9, 8, 11, 13, 10, 9, 11, 11] | [9, 12, 11, 11, 9, 9, 9, 10, 8, 11, 14, 9, 9, 12] | 10129810129811131091111912111199910811149912
ConK=1,W=0     | (3,5)   | [13, 18, 12, 11, 13, 12, 12, 11, 17, 16, 10, 12, 14, 17] | [12, 18, 20, 14, 12, 15, 9, 13, 11, 11, 20, 9, 9, 15] | 13181211131212111716101214171218201412159131111209915
ConK=1,W=0     | (3,7)   | [15, 22, 14, 13, 15, 12, 14, 13, 21, 18, 10, 14, 16, 21] | [14, 22, 26, 16, 14, 19, 9, 15, 13, 11, 24, 9, 9, 17] | 15221413151214132118101416211422261614199151311249917
ConK=1,W=0     | (5,2)   | [12, 12, 9, 8, 12, 16, 11, 10, 11, 15, 12, 9, 13, 11] | [9, 12, 11, 11, 9, 9, 13, 12, 8, 15, 16, 11, 11, 14] | 1212981216111011151291311912111199131281516111114
ConK=1,W=0     | (5,3)   | [13, 14, 10, 9, 13, 16, 12, 11, 13, 16, 12, 10, 14, 13] | [10, 14, 14, 12, 10, 11, 13, 13, 9, 15, 18, 11, 11, 15] | 131410913161211131612101413101414121011131391518111115
ConK=1,W=0     | (5,7)   | [17, 22, 14, 13, 17, 16, 16, 15, 21, 20, 12, 14, 18, 21] | [14, 22, 26, 16, 14, 19, 13, 17, 13, 15, 26, 11, 11, 19] | 17221413171616152120121418211422261614191317131526111119
ConK=1,W=0     | (7,2)   | [14, 12, 9, 8, 14, 20, 13, 12, 11, 17, 14, 9, 15, 11] | [9, 12, 11, 11, 9, 9, 17, 14, 8, 19, 18, 13, 13, 16] | 1412981420131211171491511912111199171481918131316
ConK=1,W=0     | (7,3)   | [15, 14, 10, 9, 15, 20, 14, 13, 13, 18, 14, 10, 16, 13] | [10, 14, 14, 12, 10, 11, 17, 15, 9, 19, 20, 13, 13, 17] | 151410915201413131814101613101414121011171591920131317
ConK=1,W=0     | (7,5)   | [17, 18, 12, 11, 17, 20, 16, 15, 17, 20, 14, 12, 18, 17] | [12, 18, 20, 14, 12, 15, 17, 17, 11, 19, 24, 13, 13, 19] | 17181211172016151720141218171218201412151717111924131319

--- 2.2B 24 permutaciones (W, K, Y, B) = perm({2,3,5,7}) ---
FEFEFE | (W,K,Y,B) | RowSums                                      | ColSums                                      | Concat (Rows+Cols)
F=W    | (2, 3, 5, 7) | [41, 46, 40, 39, 41, 40, 40, 39, 45, 44, 38, 40, 42, 45] | [40, 46, 48, 42, 40, 43, 37, 41, 39, 39, 48, 37, 37, 43] | 41464039414040394544384042454046484240433741393948373743
F=W    | (2, 3, 7, 5) | [41, 42, 38, 37, 41, 44, 40, 39, 41, 44, 40, 38, 42, 41] | [38, 42, 42, 40, 38, 39, 41, 41, 37, 43, 46, 39, 39, 43] | 41423837414440394144403842413842424038394141374346393943
F=W    | (2, 5, 3, 7) | [49, 62, 54, 51, 49, 48, 46, 43, 59, 58, 50, 54, 52, 59] | [54, 62, 58, 60, 54, 53, 39, 49, 51, 45, 60, 47, 47, 55] | 49625451494846435958505452595462586054533949514560474755
F=W    | (2, 5, 7, 3) | [49, 54, 50, 47, 49, 56, 46, 43, 51, 58, 54, 50, 52, 51] | [50, 54, 46, 56, 50, 45, 47, 49, 47, 53, 56, 51, 51, 55] | 49545047495646435158545052515054465650454749475356515155
F=W    | (2, 7, 3, 5) | [57, 74, 66, 61, 57, 60, 52, 47, 69, 72, 64, 66, 62, 69] | [66, 74, 62, 76, 66, 59, 45, 57, 61, 55, 70, 59, 59, 67] | 57746661576052476972646662696674627666594557615570595967
F=W    | (2, 7, 5, 3) | [57, 70, 64, 59, 57, 64, 52, 47, 65, 72, 66, 64, 62, 65] | [64, 70, 56, 74, 64, 55, 49, 57, 59, 59, 68, 61, 61, 67] | 57706459576452476572666462656470567464554957595968616167
F=W    | (3, 2, 5, 7) | [43, 42, 39, 40, 43, 40, 44, 45, 43, 40, 37, 39, 42, 43] | [39, 42, 49, 37, 39, 45, 43, 43, 40, 41, 45, 38, 38, 41] | 43423940434044454340373942433942493739454343404145383841
F=W    | (3, 2, 7, 5) | [43, 38, 37, 38, 43, 44, 44, 45, 39, 40, 39, 37, 42, 39] | [37, 38, 43, 35, 37, 41, 47, 43, 38, 45, 43, 40, 40, 41] | 43383738434444453940393742393738433537414743384543404041
F=W    | (3, 5, 2, 7) | [55, 66, 60, 58, 55, 52, 53, 51, 64, 61, 55, 60, 57, 64] | [60, 66, 64, 64, 60, 60, 46, 55, 58, 50, 63, 53, 53, 59] | 55666058555253516461556057646066646460604655585063535359
F=W    | (3, 5, 7, 2) | [55, 56, 55, 53, 55, 62, 53, 51, 54, 61, 60, 55, 57, 54] | [55, 56, 49, 59, 55, 50, 56, 55, 53, 60, 58, 58, 58, 59] | 55565553556253515461605557545556495955505655536058585859
F=W    | (3, 7, 2, 5) | [63, 78, 72, 68, 63, 64, 59, 55, 74, 75, 69, 72, 67, 74] | [72, 78, 68, 80, 72, 66, 52, 63, 68, 60, 73, 65, 65, 71] | 63787268636459557475697267747278688072665263686073656571
F=W    | (3, 7, 5, 2) | [63, 72, 69, 65, 63, 70, 59, 55, 68, 75, 72, 69, 67, 68] | [69, 72, 59, 77, 69, 60, 58, 63, 65, 66, 70, 68, 68, 71] | 63726965637059556875726967686972597769605863656670686871
F=W    | (5, 2, 3, 7) | [55, 50, 51, 54, 55, 48, 58, 61, 53, 46, 47, 51, 52, 53] | [51, 50, 61, 45, 51, 59, 57, 55, 54, 51, 51, 50, 50, 49] | 55505154554858615346475152535150614551595755545151505049
F=W    | (5, 2, 7, 3) | [55, 42, 47, 50, 55, 56, 58, 61, 45, 46, 51, 47, 52, 45] | [47, 42, 49, 41, 47, 51, 65, 55, 50, 59, 47, 54, 54, 49] | 55424750555658614546514752454742494147516555505947545449
F=W    | (5, 3, 2, 7) | [59, 58, 58, 60, 59, 52, 61, 63, 60, 53, 53, 58, 57, 60] | [58, 58, 66, 54, 58, 64, 58, 59, 60, 54, 57, 55, 55, 55] | 59585860595261636053535857605858665458645859605457555555
F=W    | (5, 3, 7, 2) | [59, 48, 53, 55, 59, 62, 61, 63, 50, 53, 58, 53, 57, 50] | [53, 48, 51, 49, 53, 54, 68, 59, 55, 64, 52, 60, 60, 55] | 59485355596261635053585357505348514953546859556452606055
F=W    | (5, 7, 2, 3) | [75, 82, 82, 80, 75, 76, 73, 71, 80, 81, 81, 82, 77, 80] | [82, 82, 74, 86, 82, 76, 70, 75, 80, 74, 77, 79, 79, 79] | 75828280757673718081818277808282748682767075807477797979
F=W    | (5, 7, 3, 2) | [75, 80, 81, 79, 75, 78, 73, 71, 78, 81, 82, 81, 77, 78] | [81, 80, 71, 85, 81, 74, 72, 75, 79, 76, 76, 80, 80, 79] | 75808179757873717881828177788180718581747275797676808079
F=W    | (7, 2, 3, 5) | [67, 54, 61, 66, 67, 60, 72, 77, 59, 52, 59, 61, 62, 59] | [61, 54, 67, 51, 61, 69, 75, 67, 66, 65, 55, 64, 64, 57] | 67546166676072775952596162596154675161697567666555646457
F=W    | (7, 2, 5, 3) | [67, 50, 59, 64, 67, 64, 72, 77, 55, 52, 61, 59, 62, 55] | [59, 50, 61, 49, 59, 65, 79, 67, 64, 69, 53, 66, 66, 57] | 67505964676472775552615962555950614959657967646953666657
F=W    | (7, 3, 2, 5) | [71, 62, 68, 72, 71, 64, 75, 79, 66, 59, 65, 68, 67, 66] | [68, 62, 72, 60, 68, 74, 76, 71, 72, 68, 61, 69, 69, 63] | 71626872716475796659656867666862726068747671726861696963
F=W    | (7, 3, 5, 2) | [71, 56, 65, 69, 71, 70, 75, 79, 60, 59, 68, 65, 67, 60] | [65, 56, 63, 57, 65, 68, 82, 71, 69, 74, 58, 72, 72, 63] | 71566569717075796059686567606556635765688271697458727263
F=W    | (7, 5, 2, 3) | [79, 74, 80, 82, 79, 76, 81, 83, 76, 73, 79, 80, 77, 76] | [80, 74, 76, 76, 80, 80, 82, 79, 82, 78, 71, 81, 81, 75] | 79748082797681837673798077768074767680808279827871818175
F=W    | (7, 5, 3, 2) | [79, 72, 79, 81, 79, 78, 81, 83, 74, 73, 80, 79, 77, 74] | [79, 72, 73, 75, 79, 78, 84, 79, 81, 80, 70, 82, 82, 75] | 79727981797881837473807977747972737579788479818070828275
F=0    | (2, 3, 5, 7) | [41, 46, 40, 39, 41, 40, 40, 37, 45, 44, 38, 40, 42, 45] | [40, 46, 48, 42, 38, 43, 37, 41, 39, 39, 48, 37, 37, 43] | 41464039414040374544384042454046484238433741393948373743
F=0    | (2, 3, 7, 5) | [41, 42, 38, 37, 41, 44, 40, 37, 41, 44, 40, 38, 42, 41] | [38, 42, 42, 40, 36, 39, 41, 41, 37, 43, 46, 39, 39, 43] | 41423837414440374144403842413842424036394141374346393943
F=0    | (2, 5, 3, 7) | [49, 62, 54, 51, 49, 48, 46, 41, 59, 58, 50, 54, 52, 59] | [54, 62, 58, 60, 52, 53, 39, 49, 51, 45, 60, 47, 47, 55] | 49625451494846415958505452595462586052533949514560474755
F=0    | (2, 5, 7, 3) | [49, 54, 50, 47, 49, 56, 46, 41, 51, 58, 54, 50, 52, 51] | [50, 54, 46, 56, 48, 45, 47, 49, 47, 53, 56, 51, 51, 55] | 49545047495646415158545052515054465648454749475356515155
F=0    | (2, 7, 3, 5) | [57, 74, 66, 61, 57, 60, 52, 45, 69, 72, 64, 66, 62, 69] | [66, 74, 62, 76, 64, 59, 45, 57, 61, 55, 70, 59, 59, 67] | 57746661576052456972646662696674627664594557615570595967
F=0    | (2, 7, 5, 3) | [57, 70, 64, 59, 57, 64, 52, 45, 65, 72, 66, 64, 62, 65] | [64, 70, 56, 74, 62, 55, 49, 57, 59, 59, 68, 61, 61, 67] | 57706459576452456572666462656470567462554957595968616167
F=0    | (3, 2, 5, 7) | [43, 42, 39, 40, 43, 40, 44, 42, 43, 40, 37, 39, 42, 43] | [39, 42, 49, 37, 36, 45, 43, 43, 40, 41, 45, 38, 38, 41] | 43423940434044424340373942433942493736454343404145383841
F=0    | (3, 2, 7, 5) | [43, 38, 37, 38, 43, 44, 44, 42, 39, 40, 39, 37, 42, 39] | [37, 38, 43, 35, 34, 41, 47, 43, 38, 45, 43, 40, 40, 41] | 43383738434444423940393742393738433534414743384543404041
F=0    | (3, 5, 2, 7) | [55, 66, 60, 58, 55, 52, 53, 48, 64, 61, 55, 60, 57, 64] | [60, 66, 64, 64, 57, 60, 46, 55, 58, 50, 63, 53, 53, 59] | 55666058555253486461556057646066646457604655585063535359
F=0    | (3, 5, 7, 2) | [55, 56, 55, 53, 55, 62, 53, 48, 54, 61, 60, 55, 57, 54] | [55, 56, 49, 59, 52, 50, 56, 55, 53, 60, 58, 58, 58, 59] | 55565553556253485461605557545556495952505655536058585859
F=0    | (3, 7, 2, 5) | [63, 78, 72, 68, 63, 64, 59, 52, 74, 75, 69, 72, 67, 74] | [72, 78, 68, 80, 69, 66, 52, 63, 68, 60, 73, 65, 65, 71] | 63787268636459527475697267747278688069665263686073656571
F=0    | (3, 7, 5, 2) | [63, 72, 69, 65, 63, 70, 59, 52, 68, 75, 72, 69, 67, 68] | [69, 72, 59, 77, 66, 60, 58, 63, 65, 66, 70, 68, 68, 71] | 63726965637059526875726967686972597766605863656670686871
F=0    | (5, 2, 3, 7) | [55, 50, 51, 54, 55, 48, 58, 56, 53, 46, 47, 51, 52, 53] | [51, 50, 61, 45, 46, 59, 57, 55, 54, 51, 51, 50, 50, 49] | 55505154554858565346475152535150614546595755545151505049
F=0    | (5, 2, 7, 3) | [55, 42, 47, 50, 55, 56, 58, 56, 45, 46, 51, 47, 52, 45] | [47, 42, 49, 41, 42, 51, 65, 55, 50, 59, 47, 54, 54, 49] | 55424750555658564546514752454742494142516555505947545449
F=0    | (5, 3, 2, 7) | [59, 58, 58, 60, 59, 52, 61, 58, 60, 53, 53, 58, 57, 60] | [58, 58, 66, 54, 53, 64, 58, 59, 60, 54, 57, 55, 55, 55] | 59585860595261586053535857605858665453645859605457555555
F=0    | (5, 3, 7, 2) | [59, 48, 53, 55, 59, 62, 61, 58, 50, 53, 58, 53, 57, 50] | [53, 48, 51, 49, 48, 54, 68, 59, 55, 64, 52, 60, 60, 55] | 59485355596261585053585357505348514948546859556452606055
F=0    | (5, 7, 2, 3) | [75, 82, 82, 80, 75, 76, 73, 66, 80, 81, 81, 82, 77, 80] | [82, 82, 74, 86, 77, 76, 70, 75, 80, 74, 77, 79, 79, 79] | 75828280757673668081818277808282748677767075807477797979
F=0    | (5, 7, 3, 2) | [75, 80, 81, 79, 75, 78, 73, 66, 78, 81, 82, 81, 77, 78] | [81, 80, 71, 85, 76, 74, 72, 75, 79, 76, 76, 80, 80, 79] | 75808179757873667881828177788180718576747275797676808079
F=0    | (7, 2, 3, 5) | [67, 54, 61, 66, 67, 60, 72, 70, 59, 52, 59, 61, 62, 59] | [61, 54, 67, 51, 54, 69, 75, 67, 66, 65, 55, 64, 64, 57] | 67546166676072705952596162596154675154697567666555646457
F=0    | (7, 2, 5, 3) | [67, 50, 59, 64, 67, 64, 72, 70, 55, 52, 61, 59, 62, 55] | [59, 50, 61, 49, 52, 65, 79, 67, 64, 69, 53, 66, 66, 57] | 67505964676472705552615962555950614952657967646953666657
F=0    | (7, 3, 2, 5) | [71, 62, 68, 72, 71, 64, 75, 72, 66, 59, 65, 68, 67, 66] | [68, 62, 72, 60, 61, 74, 76, 71, 72, 68, 61, 69, 69, 63] | 71626872716475726659656867666862726061747671726861696963
F=0    | (7, 3, 5, 2) | [71, 56, 65, 69, 71, 70, 75, 72, 60, 59, 68, 65, 67, 60] | [65, 56, 63, 57, 58, 68, 82, 71, 69, 74, 58, 72, 72, 63] | 71566569717075726059686567606556635758688271697458727263
F=0    | (7, 5, 2, 3) | [79, 74, 80, 82, 79, 76, 81, 76, 76, 73, 79, 80, 77, 76] | [80, 74, 76, 76, 73, 80, 82, 79, 82, 78, 71, 81, 81, 75] | 79748082797681767673798077768074767673808279827871818175
F=0    | (7, 5, 3, 2) | [79, 72, 79, 81, 79, 78, 81, 76, 74, 73, 80, 79, 77, 74] | [79, 72, 73, 75, 72, 78, 84, 79, 81, 80, 70, 82, 82, 75] | 79727981797881767473807977747972737572788479818070828275

=== BLOQUE 3: CRUCE EN gsmg_oracle.py ===
Controles positivos:
  [PASS] ct_phase2.txt: ASCII_TEXT racha=648
  [PASS] ct_phase32.txt: ASCII_TEXT racha=447
- Candidatos base generados: 160
- Claves únicas evaluadas (directas + receta #8446, raw/sha256/dsha256): 11,127
- Evaluaciones totales (4 candados × 2 KDFs): 89,016
- Paddings PKCS#7 válidos: 337 (esperado por azar ~347.7)
- Hits del Oráculo: 0
- Muestra de paddings cortos (<=128B, máx 10 de 249):
  ('ct_p32_trailing.txt', 'md5', '8446_msl_comp_zero_yb479484_ciaobellao_[sha256]', 79, 'c53439203ce8052c1b16e83afa2d28f952f027c9e7fe7bb6')
  ('ct_p32_trailing.txt', 'md5', '8446_msl_comp_zero_yb479484_lastwordsbeforearchichoice_enter[sha256]', 79, 'b6252616b471e545116647df946bcabb4a23421ad4ef278f')
  ('ct_p32_trailing.txt', 'md5', '8446_msl_primes_del_rev_yb479484_ciaobellao_yinyang[sha256]', 79, '94ba4f8bbb20b9a20cab302937b2b38d727b576bcfcf56c8')
  ('ct_p32_trailing.txt', 'md5', '8446_msl_primes_del_rev_yb484479_lastwordsbeforearchichoice_enter[raw]', 79, 'b3b6b69581fab02ce755968e751b6220a13a2aed9c8ffb90')
  ('ct_p32_trailing.txt', 'md5', '8446_msl_p_digits_zero_yb484479_lastwordsbeforearchichoice_yinyang[dsha256]', 79, '395b264175db72877b66832bd582d191958bc588f5f0b30a')
  ('ct_p32_trailing.txt', 'md5', '8446_idx_1based_zero_yb484479_lastwordsbeforearchichoice_yinyang[raw]', 78, '1005da7b5e25dad1161ad3453dbd96befbfad6918373e87d')
  ('ct_p32_trailing.txt', 'sha256', '8446_idx_0based_all_yb484479_lastwordsbeforearchichoice_[raw]', 79, '0511747a228c1b00b801a13f528eb21937bf288c41659808')
  ('ct_p32_trailing.txt', 'md5', '8446_idx_0based_all_yb2357_ciaobellao_[dsha256]', 79, 'b33c55e60373449c64274ca5e7b0c85339fd113b84e4bbcf')
  ('ct_p32_trailing.txt', 'md5', '8446_idx_0based_only_primes_yb479484_ciaobellao_yinyang[raw]', 79, 'ae7820a5e09616403b12c7e96d512ce97fa5c0b5e4973a85')
  ('ct_p32_trailing.txt', 'sha256', '8446rev_pair_SoloColor(K=0)_2_5_cr_lastwordsbeforearchichoice_thispassword[dsha256]', 79, '0c14f3ab678ed91365f03c6735d7f8c353bce554bdc6d8cd')

(Completado en 44.68s)