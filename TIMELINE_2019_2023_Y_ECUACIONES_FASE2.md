# TIMELINE `2019–2023` Y ECUACIONES DE FASE 2 (`EXP 642`)

## BLOQUE 1: `hj_docs_WALKTHROUGH.md` L750–L975 (`§2.3`–`§2.6`: Ecuaciones `Q, B, H, S`, `11110`, `0x736B...`)


---

### 2.3 Parts 2, 3, 4 — `Safenet` / `Luna` / `HSM`

> The ironic 2name of the keymakers trying to protect the current digital powers which are still in severe danger due to the keymaker's way of security by hiding, nearly unprotected, in plain sight

The "keymakers" make HSMs. Googling for the HSM in the Mr. Robot universe surfaces a real product:

![Mr Robot HSM](assets/walkthrough/phase2.1-assets/mr-robot-hsm.png)

The result is the **SafeNet Luna G5** (a real Thales/Gemalto Hardware Security Module). This solves three parts at once:

- **Part 2** ("2name", the manufacturer) = **`Safenet`**
- **Part 3** ("latin 3Moon" — *luna* is Latin for "moon") = **`Luna`**
- **Part 4** ("4How so mate?", re-read as **4H**ow **S**o **M**ate) = **`HSM`**

So parts 2–4 spell **SafeNet Luna HSM** — the device Angela tampers with. ✅ CONFIRMED.

> Reference: the Thales/SafeNet Luna HSM product page — `https://thalesdocs.com/gphsm/luna/10.1/docs/network/Content/Product_Overview/the_safenet_hsm/the_safenet_hsm.htm`.

---

### 2.4 The equation `# X 2 S H 4 Y 0 Q B 15 #`

```
# X 2 S H 4 Y 0 Q B 15 #
Q -> extend the name of a hackers' swordless fish, the I and W are below.
B -> ((BV80605001911AP)- (sqrt(-1)))^2
H -> (Answer to only this puzzle but nothing else) * -1
S -> cha' + (vagh * jav)
Ok kid, on the highway, let put it in the worst gear.
```

We see `X` and `Y` (could be variables — or **coordinates**), with four letters to solve.

#### S — Klingon numbers (Star Trek)

Googling `cha'`, `vagh`, `jav` reveals they are **Klingon numerals** (the "S" hints at *Star Trek*):

![Klingon numerals](assets/walkthrough/phase2.1-assets/klingon.png)

```
cha' = 2
vagh = 5
jav  = 6

S -> cha' + (vagh * jav)
S -> 2 + (5 * 6)
S -> 2 + 30
S -> 32
```

**S = 32.**

#### B — Intel i5 serial

`BV80605001911AP` looks like a serial number. Googling it returns an **Intel Core i5** processor:

![Intel i5](assets/walkthrough/phase2.1-assets/intel-i5.png)

```
BV80605001911AP = i5
B -> ((BV80605001911AP) - (sqrt(-1)))^2
B -> (i5 - i)^2
```

Because it's spelled "i5" (not "5i"), there are two readings:

- **B1** = `(4i)^2` = `(5i − 1i)^2` = **−16**
- **B2** = `(5)^2` = "i5 with the i removed, squared" = **25**

We resolve which one later (it's **B2 = 25**, see below).

#### Q — Elliot's fish (QWERTY)

> Q -> extend the name of a hackers' swordless fish, the I and W are below.

The Mr. Robot hacker is Elliot. Googling whether he has a fish:

![QWERTY](assets/walkthrough/phase2.1-assets/qwerty.png)

His fish is named **qwerty** (matching the variable "Q"). "Extend the name" → the full top keyboard row `qwertyuiop`. "The I and W are below" means: which **numbers** sit above those letters?

```
1234567890
qwertyuiop
```

`i` is below **8**, `w` is below **2**, so **Q = 82**.

#### H — Hitchhiker's Guide (42)

> H -> (Answer to only this puzzle but nothing else) * -1

Googling the phrase with the Mr. Robot context yields nothing useful (`H-nothing-useful.png`). Dropping the Mr. Robot context and treating **H** itself as a clue points to **"The Hitchhiker's Guide to the Galaxy"**:

![H guide](assets/walkthrough/phase2.1-assets/H-guide.png)

The famous question seeks the "Answer to the Ultimate Question of Life, The Universe, and Everything." The puzzle's phrasing — "Answer to only this puzzle but **nothing else**" — is the deliberate *opposite*. The `* -1` ("negate") flips "only this, nothing else" into "**everything**." The Answer to everything is **`42`**.

**H = 42.**

#### Putting it together — reverse to coordinates

> Ok kid, on the highway, let put it in the worst gear.

The worst gear for a highway is **reverse** — so after substituting we **reverse** the result.

Trying **B1 = −16** first:

```
# X 2 S H 4 Y 0 Q B 15 #   with S=32 H=42 Q=82 B=-16
# X 2 32 42 4 Y 0 82 -16 15 #
reversed:
# 51 61- 28 0 Y 4 24 23 2 X #
```

Four numbers, then `Y`, then five numbers, then `X` — that's a **geographic coordinate** (lat/long), with Y before X. But "61 minutes" is impossible (minutes max out at 59), so B1 is wrong. Using **B2 = 25**:

```
# X 2 S H 4 Y 0 Q B 15 #   with S=32 H=42 Q=82 B=25
# X 2 32 42 4 Y 0 82 25 15 #
reversed:
# 51 52 28 0 Y 4 24 23 2 X #
```

Coordinates: **51° 52' 28.0" N, 4° 24' 23.2" E**.

![coords](assets/walkthrough/phase2.1-assets/coords.png)

It isn't obvious what those point at on their own — but since this part is about a physical SafeNet Luna HSM, checking where SafeNet Technologies is located:

![SafeNet coords](assets/walkthrough/phase2.1-assets/safenet-coords.png)

SafeNet Technologies sits **very close** to the decoded coordinates — confirming that the parts-2/3/4 decoding (and B2) are correct.

> ⚠️ **What the equation is "for":** The equation/coordinates are a **consistency check** that confirms SafeNet/Luna/HSM — they are *not* themselves a password part. The seven password parts are listed in 2.7.

---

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

---

## BLOQUE 2: `hj_docs_WALKTHROUGH.md` L2104–L2596 (Apéndice Timeline 2019 a Enero 2023)

## Appendix — Creator Hint Timeline (2019–2026)

<details class="wt-more"><summary>📖 The full creator hint timeline (2019–2026) — every message &amp; hint, transcribed</summary>

From the puzzle's **April 2019 launch** onward, the creator — posting in the official **Telegram** group under the handle **"Jrk Bgrt"** (admin), and occasionally in the `#Crypto_Puzzles` **Discord** channel — posted a long stream of confirmations, corrections, jokes, and hints. The 2019 messages track the rapid fall of Phases 1–3 and the infamous Phase-III typo; from 2020 onward, with the endgame stalled, the hints became the hunt's main lifeline. This section reproduces every substantive one in chronological order, with a faithful transcription (and, where one exists, the original screenshot inline).

> **Reading guide.** Not everything Jrk posted is a real hint — he sometimes explicitly said he was "just fooling around," and at least one entry is an April Fools' joke. Each entry below is tagged accordingly. The hints that matter most for the still-**OPEN endgame** (Cosmic Duality / the final private key) cluster around a handful of recurring themes:
> - **Primes 2,3,5,7** — "the prime part," confirmed repeatedly as essential to proceed.
> - **"Zeroed out" characters** — some characters must be set to zero (`fefefe` / `101 010`).
> - **`fefefe`** — tied to the hex value `104` ("hundred FOUR = 104 is the fefefe square").
> - **"Theory of everything"** — confirmed as a valid path to the private key.
> - **"Another door" / "second door"** — an extra, possibly never-found stage beyond the known phases.
> - **"Ying yang" (yinyang)** — once reached, the puzzle is supposedly solvable the same day.
>
> These themes are flagged with **[ENDGAME]** below.

### Timeline at a glance

| Date | Channel | Type | One-line summary |
|------|---------|------|------------------|
| 2019-04-20 | Telegram | Event | First code cracked "way faster than expected"; confirms the puzzle has **multiple stages** |
| 2019-04-22 | Telegram | Hint | Releases the **stage-1 SHA-256 hash** (`5ac4078…746f75`) so solvers can test answers offline — this hash **= `sha256(theflowerblossoms…concretesurface)`**, a creator confirmation of the **Phase-1 lyric answer**. (A "a sticker" aside got bundled with it in earlier write-ups; it does **not** hash to this value and is not the stage-1 answer.) |
| 2019-04-23 | Telegram | Event | **Ewout** is the first to crack the April-1st puzzle |
| 2019-05-08 | Telegram | Event | Somebody reaches **Phase 3** |
| 2019-05-14 | Telegram | Meta | The puzzle wasn't promoted and **is** solvable; unrelated "quests" may be scams |
| 2019-05-17 | Telegram | **Correction** | The famous Phase-III typo fix — add one character between the 3 answers: **`giveit = givetit`** |
| 2019-05-18 | Telegram | Meta | If unsolved in 2019, a **final "tiny hint"** comes at the start of 2020 — but the key is solvable without it; no hints after stage 2 except the "t" |
| 2019-05-26 | Telegram | Hint | Confirms a **song** must be found; voice-recognition could pass it |
| 2019-09-22 | Telegram | Hint | The puzzle has **"7 parts"**; a piece may be found **outside** the main puzzle |
| 2019-12-31 | Telegram | Meta | The final hint will land at the **start of 2020**, well before the halving |
| 2020-01-14 | Telegram | Official hint | "Roses are White but often Red" poem — points back to the first puzzle piece / a hidden second door |
| 2020-02-20 | Telegram | Official hint | Decentraland screenshot at (-41,-17) — leads toward SalPhaseIon |
| 2020-02-22 | Telegram | Clarification | Early-stage solutions are online; **typos hide no clues**; **only -41,-17 matters** |
| 2020-02-25 | Telegram | Hint | **"3.2 is a thing"** — most see 3.2 as the last part; maybe nobody found the **direction** |
| 2020-04-08 | Telegram | **Not a hint** ("just fooling around") | Matrix "Hope… human delusion" quote |
| 2020-05-11 | Telegram | Event + hint | First halving; prize halved; the **2nd door**; "the price is in half, but what does it mean"; next halving block 209999 |
| 2020-05-20 | Telegram | Hint | "The answer is there"; indexing hint **"First or zero"** (0- vs 1-based) |
| 2020-06-07 | Discord | Community | First public mention of **SalPhaseIon**; "combine the last 2 hints, understand the first door" |
| 2020-08-02 | Telegram | Hint | "Really nobody managed to find the extra door" |
| 2020-08-09 | Telegram | Answer | What you're after is "**a private key**" |
| 2020-08-12 | Telegram | Meta | The hints make the path "pretty obvious" yet it's unsolved; one club passed but is stuck |
| 2020-10-27 | Telegram | Event | Prize **still at** `1GSMG1…` (unclaimed); solver #2 reached the next stage |
| 2020-11-24 | Telegram | Event | Prize money is **halved at every Bitcoin halving** (maybe in the same block) |
| 2021-01-21 | Telegram | Hint | "A few might not require the internet anymore" |
| 2021-02-12 | Telegram | Community summary | Open questions about `#..#`, the 2nd way, mp3 blobs, "salphaselon" origin |
| 2021-03-01 (primes) | Telegram | Hint **[ENDGAME]** | "You are at the prime part already???" — primes 2,3,5,7 |
| 2021-03-01 (spelling) | Telegram | Hint **[ENDGAME]** | Spelling errors are just typos; `fefefe = 104 = 101 010`; "ancient spelling" |
| 2021-03-05 | Telegram | Hint | One-word clue: **"Infrared"** |
| 2021-03-14 | Telegram | Hint | "Breaking salphation should be giving the feeling of the phase's name"; another team reaches salph |
| 2021-03-27 | Telegram | Hint | Psychedelic aside (psilocybe / 5-MeO-DMT) — "breaking salphation" is about a **feeling** |
| 2021-03-31 | Telegram | Hint **[ENDGAME]** | "another door might be found on **{1},{4},{21}**" |
| 2021-04-01 | Telegram | **April Fools** | "R=18, A=1, B=2 … could also be 21 or 1812 bit" |
| 2021-04-16 | Telegram | Leak | Full SalPhaseIon blob posted for verification |
| 2021-05-06 | Telegram | Official instruction | "SHA-256(GSMGIO5BTCPUZZLECHALLENGE…)" — how to enter SalPhaseIon |
| 2021-08-11 | Telegram | Hint **[ENDGAME]** | The address is **found by solving**; the solver will find a way to **"decrypt"** it |
| 2021-12-02 | Telegram | Official hint | "There is Another DOOR" |
| 2021-12-25/26 | Telegram | Official hint **[ENDGAME]** | Prime numbers required; some characters must be **"zeroed out"** |
| 2021-12-31 | Telegram | Hint | Joke: "the only date I give away is the expiry date of **Neo's passport**" (Matrix) |
| 2022-12-10 | Telegram | Hint | Photo of a book, *Cosmic Duality* |
| 2023-01-09 | Telegram | Hint **[ENDGAME]** | "At least prime number is very important to get any further" |
| 2023-01-12 | Telegram | Semi-official hint **[ENDGAME]** | "Theory of everything is a valid path"; "higher than **sqrt(-1)**"; remaining 2.5 BTC "or 5" |
| 2023-01-25 | Telegram | Hint **[ENDGAME]** | Posts "**42**" (theory-of-everything theme) |
| 2023-02-23 | Telegram | Official hint | Binary string decoding to "yellow blue primes matrix sumlist…" |
| 2023-08-03 | Telegram | Official hint | "Are you really looking for just the btc…?" / "the hardest part is done" |
| 2023-08-04 | Telegram | Hint **[ENDGAME]** | Phrase: **"Globally supporting my generation"** (G S M G) |
| 2023-08-06 | Telegram | Official hint **[ENDGAME]** | "Once you hit a 'ying yang', you'll solve it the same day"; private key; internet only to **claim** |
| 2023-11-24 | Telegram | Clarification **[ENDGAME]** | Internet is **NOT required to solve** (only to claim) |
| 2023-12-26 | Telegram | Hint | "Have you tried the **purple pill**?" (red + blue) |
| 2024-01-26 | Telegram | Hint **[ENDGAME]** | Final answer format is a **"Regular Bitcoin Private key"** |
| 2024-03-26 | Telegram | Meta | Will **no longer answer** puzzle questions; future hints go to the channel only |
| 2024-04-10 | Telegram | Countdown | "1357 blocks to go" |
| 2024-04-19 | Telegram | Event + hint | Second halving; prize halved again; "the most obvious reason to hold Bitcoin" |
| 2024-11-29 | Telegram | Hint **[ENDGAME]** | One "**microstep**" from a same-day solve; he'd try **ASCII 127** (DEL); you only need the **last digit of pi** |
| 2025-04-28 | Telegram | Endgame **[ENDGAME]** | **Nobody has reached "yingyang"** yet; once reached, **≤2 hours** to solve |
| 2025-09-15 | Telegram | Hint | Trivia: carrots were **purple** until the Dutch made them orange (colour theme) |
| 2026-01-01 | Telegram | New Year's hint | Binary → "Happy new year! … here's a 'tiny hint' <3" |
| 2026-03-03 | Telegram | Hint **[ENDGAME]** | "No hints, only **free will**"; cites **Jacque** (Fresco); reaching the next phase = **instant claim** |
| 2026-05-28 | Telegram | Meta | Confirms the puzzle is **still valid** / unsolved |
| 2026-07-12 | Telegram | Hint **[ENDGAME]** | @SoWut live session: the key is **personal/knowable** ("my close friends have the best chance … NOTE: that is a hint"); **SalPhaseIon "100% solvable"**, offline, prize still available |

---

### 2019 — Launch year: Phases 1–3 fall fast, and the infamous typo

The puzzle went live on **20 April 2019**. These early Telegram messages — absent from earlier versions of this timeline — track how quickly the first phases fell, the workaround for the site's token errors, the famous Phase-III typo, and the promise of a single "final" hint for 2020.

### 2019-04-20 — First code cracked; "the puzzle has multiple stages"

Within hours of launch the first code fell — far faster than expected — and Jrk confirmed the multi-stage structure.

> **Jrk Bgrt** (admin): Ok.. somebody has cracked the first code. … that was way faster than expected.
> **Jrk Bgrt** (admin): The first part. Maybe the puzzle has multiple stages.
> **Jrk Bgrt** (admin) *(asked whether it really does)*: It is.

### 2019-04-22 — The stage-1 SHA-256 hash (= SHA-256 of the Phase-1 answer)

Because the site threw token/CSRF errors on repeated tries (the load-balancer "is a bitch on multiple tries"), Jrk released the **SHA-256 of the stage-1 answer** so solvers could test candidates offline, and pointed them at an online generator. **This hash is a creator confirmation of the Phase-1 answer:** `sha256("theflowerblossomsthroughwhatseemstobeaconcretesurface")` = `5ac407837447fba24ba2802e4d1e9aecb4580aa29fef1088cc387c180b746f75` (✅ recomputed independently). ⚠️ The trailing "**a sticker**" remark — which some write-ups paired with this hash as if it were the answer — does **not** hash to this value and is unrelated to the stage-1 answer; treat it as a separate aside, not the Phase-1 solution.

> **Jrk Bgrt** (admin): 5ac407837447fba24ba2802e4d1e9aecb4580aa29fef1088cc387c180b746f75
> **Jrk Bgrt** (admin): just try hit your options against that hash.
> **Jrk Bgrt** (admin): https://passwordsgenerator.net/sha256-hash-generator/ … a sticker

### 2019-04-23 — Ewout cracks the April-1st puzzle first

> **Jrk Bgrt** (admin): Ewout managed to crack the april 1st puzzle. He was the first to solve it.

### 2019-05-08 — Phase 3 reached

> **Jrk Bgrt** (admin): Apparently somebody managed to get into Phase 3.

### 2019-05-14 — "We didn't promote this puzzle nor is it unsolvable"

> **Jrk Bgrt** (admin): Quests might* be scams. We didn't promote this puzzle nor is it unsolvable. Please enjoy the puzzle or continue your journey.

### 2019-05-17 — The infamous Phase-III typo: `giveit = givetit`

The single most important early correction. Jrk admitted a mistake **inside Phase III** that makes it "nearly impossible to solve unless you'd know where to add 1 extra character between the 3 answers," then gave the fix. He later clarified the issue is within Phase 3 (not the 2→3 transition) and confessed he had tested the whole puzzle three times with the typo'd string.

> **Jrk Bgrt** (admin): …there might be a mistake in phase III … it makes it nearly impossible to solve unless you'd know where to add 1 extra character between the 3 answers.
> **Jrk Bgrt** (admin): Here's the hint in order to bypass the mistake: **giveit = givetit**
> **Jrk Bgrt** (admin): Once you have to work with give(t)it you'll know.

*(Historical note only — ⚠️ **no `givetit` correction is applied in Phase 3 above, and none can be**: the working Phase-3.2 answer is `jacquefresco` + `giveitjustonesecond` + `heisenberguncertaintyprinciple`, and only that `giveit` spelling hashes to `250f3772…ce4c`, the key that actually decrypts `phase32.txt`. Verified by recomputation. The 2019 hint fixed a typo in the on-page text of the era, not the final answer string.)*

### 2019-05-18 — The 2020 "final tiny hint" promise; no hints after stage 2

After the typo fix, a team made "an unbelievable amount of progress in just one day." Jrk set the hint policy that would govern the next seven years: one **final tiny hint at the start of 2020** if the key wasn't found in 2019 — but the key is retrievable **without** it — and **no hints after stage 2** beyond the "t" fix.

> **Jrk Bgrt** (admin): In case the private key hasn't been found in 2019 we'll release a tiny hint at the start of 2020, that will be the final hint. Can the private key be retrieved without that hint? Yes.
> **Jrk Bgrt** (admin): No hints after stage 2 (except the 't' to fix my stupid mistake).

### 2019-05-26 — "Ok you found a song"

Confirms a stage hinges on identifying a **song**; voice recognition might even pass it.

> **Jrk Bgrt** (admin): Ok you found a song. Do have a clue on how to proceed on the webpage? … voice recognition might even work to pass although I'd copy paste the answer as it's faster.

### 2019-09-22 — "7 parts" + a piece outside the main puzzle

Two structural confirmations: the puzzle is framed as **"7 parts,"** and a piece may be found **outside** the main puzzle line.

> **Jrk Bgrt** (admin): 7 parts right?
> **Jrk Bgrt** (admin): There may indeed a piece be found outside the main puzzle.

### 2019-12-31 — The final hint will land "start of 2020"

> **Jrk Bgrt** (admin): It's at the start of 2020 indeed, way before the halving.

### 2020-01-14 — Official Hint: "Roses are Red" poem

The creator posted this poem in the Telegram group. It points back to the very first puzzle piece (the bunny/QR image) and warns that the "rabbit's nest" hides more than one door. Despite much effort, no one publicly decoded it at the time.

![Roses are red poem hint, Telegram 2020-01-14](assets/walkthrough/hints/2020-01-14-roses-are-red.png)

> **Jrk Bgrt** (admin):
> Roses are White but often Red.
> Yellow has a number and so does Blue.
> Go back to the first puzzle piece without further ado.
>
> It might have shown you only one door, beware that the rabbits nest may contain a whole lot more.
>
> Hush hush.
>
> Good luck 👍

*(The colour/number references — "Yellow has a number and so does Blue" — foreshadow the later `yellow blue primes` material; see 2023-02-23.)*

### 2020-02-20 — Official Hint: Decentraland

A second official hint: a screenshot taken inside [Decentraland](https://decentraland.org/) at coordinates **-41,-17**. Solving it (click the box, download the sound, split the stereo tracks, invert one, mix back together) reveals the message **`HASHTHETEXT`** — the key instruction that, combined with the 2020-01-14 poem, eventually unlocked SalPhaseIon.

![Decentraland in-world hint screenshot, Telegram 2020-02-20](assets/walkthrough/hints/decentraland-tg.png)

### 2020-02-22 — "Only -41,-17 matters"; typos hide no clues

A clarification alongside the Decentraland hint: solutions for the first stages are already online, the many typos are just rushed mistakes with **no hidden clues**, and of the Decentraland material **only the coordinates -41,-17 matter**.

> **Jrk Bgrt** (admin): Typos: Horrible mistakes due to rushed work. No clues to be found in those typos might you wonder. … Only -41,-17 matters.

### 2020-02-25 — "3.2 is a thing"

First appearance of the **"3.2"** stage label, with the suggestion that nobody had yet found the right **direction**.

> **Jrk Bgrt** (admin): 3.2 is a thing btw … Or nobody found the direction … most see 3.2 as the last part.

### 2020-04-08 — "Hope is the quintessential human delusion" *(NOT a hint)*

A *Matrix* (Agent Smith) quote. The creator explicitly disclaimed it in the same breath, so it is most likely Jrk just trolling.

![Matrix Hope quote, Telegram 2020-04-08](assets/walkthrough/hints/2020-04-08.png)

> **Jrk Bgrt** (admin):
> Humph. Hope, it is the quintessential human delusion, simultaneously the source of your greatest strength, and your greatest weakness.
>
> (not a hint btw, just fooling around)

### 2020-05-11 — Bitcoin halving + the "2nd door"

The first Bitcoin halving. Per the creator's stated plan to halve the prize at each Bitcoin halving, half of the prize (2.5 BTC) was moved to [`17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa`](https://www.blockchain.com/explorer/addresses/BTC/17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa). Jrk used the occasion to tease the **second door**.

![Halving / 2nd door hint, Telegram 2020-05-11](assets/walkthrough/hints/2020-05-11.png)

> **Jrk Bgrt** (admin):
> Let's see what bitcoin is worth the next halving and who knows what you'll find after opening the **2nd door**. The price is in half, but what does it mean 🤔.

### 2020-05-20 — "First or zero"

An indexing / off-by-one hint — the answer is already present in the material, and the question is whether to count from **first (1) or zero (0)**.

> **Jrk Bgrt** (admin): …answer is there … First or zero.

### 2020-06-07 — First public mention of SalPhaseIon (Discord)

In the `#Crypto_Puzzles` Discord channel, user **VrsN** publicly named **SalPhaseIon** for the first time and hinted at the method.

![SalPhaseIon first mention, Discord 2020-06-07](assets/walkthrough/hints/2020-06-07-salph-discord.png)

> **VrsN** — 07/06/2020 09:53:
> SalPhaseIon. Anybody there by now? We're stuck for over 2 months now. Just combine the last 2 hints and understand what the first door is, then you know what to look for.

### 2020-08-02 — The "extra door" still unfound

A community member notes the second half of the prize might fund another puzzle; Jrk responds that nobody has found the extra door.

![Extra door discussion, Telegram 2020-08-02](assets/walkthrough/hints/2020-08-02.png)

> **senape:** I know, but they said that the second half will probably be used for another puzzle
> **Jrk Bgrt** (admin): Or the same puzzle, or just not at all 🧙‍♂️🔮
> **Jrk Bgrt** (admin): Really nobody managed to find the extra door, didn't expect that after the earlier pace of cracking things.

### 2020-08-09 — "A private key"

Asked what the puzzle ultimately yields, Jrk answers plainly.

> **Jrk Bgrt** (admin): a private key

### 2020-08-12 — "The hints state the path pretty obvious… yet"

> **Jrk Bgrt** (admin): Indeed remarkable with the hints stating the path pretty obvious… There's 1 club that passed but they are stuck in the next phase.

### 2020-10-27 — Prize still unclaimed; solver #2 advances

Jrk confirmed the prize was still sitting at the GSMG address, and that a second solver had reached the next stage.

> **Jrk Bgrt** (admin): https://www.blockchain.com/btc/address/1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe — price is indeed still there.

### 2020-11-24 — Why the prize halves

The first clear statement of the **prize-halving mechanic**: the bounty is cut in half at every Bitcoin halving (possibly in the same block) — the on-chain "spends" later mistaken for a solve.

> **Jrk Bgrt** (admin): We have our reasons halving the price money at every bitcoin halving event :-). Who knows, maybe even in the same block.

### 2021-01-21 — "A few might not require the internet anymore"

Jrk confirms that at least one team had, by this point, reached the final stage. In retrospect the Telegram/Discord logs suggest some groups had quietly reached it in late 2020 without announcing it; this was the first public confirmation.

![No-internet hint, Telegram 2021-01-21](assets/walkthrough/hints/2021-01-21.png)

> **Jrk Bgrt** (admin):
> Not to give any hint but a few might not require the internet anymore.

### 2021-02-12 — Community status summary (first SalPhaseIon mention in Telegram)

A (since-deleted) account posted an open-questions summary of where the community stood.

![SalPhaseIon summary, Telegram 2021-02-12](assets/walkthrough/hints/2021-02-12-salph-mention.png)

> **Deleted Account:**
> summary:
> #..# wasnt used.
> 2nd way from start wasnt founded (shared).
> blobs in mp3 didnt recovered.
> "salphaselon" is unknown from where was taken and didnt confirmed.
>
> more?

### 2021-03-01 — "You are at the prime part already???" **[ENDGAME]**

A user fishes for confirmation about which primes are used. Jrk's surprised reply ("You are at the prime part already???") effectively confirms that **primes 2, 3, 5, 7** are part of the endgame — then he realises he gave too much away.

![Primes hint, Telegram 2021-03-01](assets/walkthrough/hints/2021-03-01-primes.png)

> **Janusz Baran:** o thx you for answer :D
> **Janusz Baran:** this is a hint !
> **Janusz Baran:** just say which primes 2,3,5,7 we need use
> **Janusz Baran:** :D
> **Janusz Baran:** and will be fine :D
> **Jrk Bgrt** (admin): You are at the prime part already???
> **Janusz Baran:** there are too many combinations :(
> **Janusz Baran:** yes
> **Jrk Bgrt** (admin): Oh wait, shouldn't have said that. That might have been a hint 🤔.

### 2021-03-01 — Spelling/typos + `fefefe = 104 = 101 010` **[ENDGAME]**

Same day: confirmation that the puzzle's spelling errors are merely typos and not meaningful, plus a community member's claim tying **`fefefe`** to the number **104** and the bit pattern **`101 010`**.

![Spelling and fefefe hint, Telegram 2021-03-01](assets/walkthrough/hints/2021-03-01-spelling-hint.png)

> *(partially obscured banner reads "RED FO… FOUR")*
> **[user]:** someone from england or america is here? this is old talk, now is FORTY but hundred FOUR = 104 is the fefefe square fefefe is 101 010
> **[user]:** if you know how the array is indexed ofc
> **Jrk Bgrt** (admin) → *Janusz Baran ("someone from england or america is here? this is old talk, now…")*: Ancient spelling 😄. One of the many many typos.

### 2021-03-05 — "Infrared"

A one-word thematic clue, dropped without elaboration — part of the recurring colour thread (later: purple pill, purple carrots).

> **Jrk Bgrt** (admin): Infrared

### 2021-03-14 — "Breaking salphation should give the feeling of the phase's name"

Jrk gives a long, reflective message confirming SalPhaseIon is effectively the last phase and that breaking it should evoke the feeling of the phase's name ("salphation" / salvation).

![Salphation hint, Telegram 2021-03-14](assets/walkthrough/hints/2021-03-14.png)

> **Jrk Bgrt** (admin) → *Zil ("I always wonder how when you tell us that someone (or a team) has …")*:
> I don't check the website logs. There aren't any tracking scripts either. People somehow now how to reach me on telegram and PM me, that's how I know :-). Although I can't prove it, we don't monitor the puzzlers progress in any way. I just read the chat and when I notice the address is empty I'll know how they did it. After the first stage was cracked within no-time I was afraid the entire puzzle would have been solved not too long after that. When people progress in salphation it might be cracked pretty soon. Breaking salphation, should be giving the feeling of the phase's name. Won't be easy but I've noticed how clever most of you are so I assume it will be cracked at some point, probably before next halving.

### 2021-03-27 — The "feeling" of salphation (a psychedelic aside)

Reinforcing that "breaking salphation" is about reaching a particular **altered-perception feeling** matching the phase's name, Jrk joked about how one might get there.

> **Jrk Bgrt** (admin): Maybe combine it with some psilocybe azurescens and mao inhibitors or go all the way with some 5-MeO-DMT.

### 2021-03-31 — "Another door might be found on {1},{4},{21}" **[ENDGAME]**

A concrete index/coordinate clue for locating the recurring **"another door."** The `{1},{4},{21}` set foreshadows the next day's April-Fools `R=18, A=1, B=2` letter-to-number game.

> **Jrk Bgrt** (admin): another door might be found on {1},{4},{21}

### 2021-04-01 — April Fools' Day *(likely NOT a real hint)*

Posted on April 1st; treat with suspicion.

![April Fools hint, Telegram 2021-04-01](assets/walkthrough/hints/2021-04-01-april-fool.png)

> **Jrk Bgrt** (admin):
> R=18
> A=1
> B=2
>
> Could also be 21 or 1812 bit 🙄. Sometimes I'm glad I don't have to solve this puzzle myself.

### 2021-04-16 — SalPhaseIon contents leak to Telegram

A user ("Hii") who claimed to have reached SalPhaseIon posted the full blob "for anyone who wants to verify in the future." Transcribed below **as a historical record of that Telegram post** — *not* as a source to work from:

> ⚠️ **Do not solve from this transcription.** It is a reading of a low-resolution screenshot and it contains
> character errors versus the archived SalPhaseIon page. Verified against the artifacts: its `a`/`b` binary runs are
> **87 and 41 symbols** instead of **104 and 40**, so they are not even byte-aligned and do **not** decode to
> `matrixsumlist` and `enter`; and its base64 reads `E1BM**I**5HI8` (capital i) where the real blob has
> `E1BM**l**5HI8` (lowercase L), so the reassembled ciphertext is **not** equal to `ciphertexts/salph_inner.txt`.
> (The two glyphs are genuinely indistinguishable in that font — which is exactly why the archive, not a screenshot,
> is the source of truth.) **The authoritative soup is in [§9.1](#91-the-salphaseion-soup); the authoritative blob is
> `ciphertexts/salph_inner.txt`.** Only the `dbbi` block survives the transcription unscathed.

![SalPhaseIon blob leak, Telegram 2021-04-16](assets/walkthrough/hints/2021-04-16-salph.png)

> **Hii:**
> Nvm ive reched SalPhaseIon!
> This is the correct formatting if anyone wants to verify in the future for the SalPhaseIon part
> You can even try a stab at it !

```
dbbibfbhccbegbihabebeihbeggegebebbge
hhebhhfbabfdhbeffcdbbfcccgbfbeeggecbe
dcibfbffgigbeeeabeabbabbbaabbbaaaababh
bbabaaabbbaababbaababbabbbbaaaabbba
abbabbbabababbabbbabaabbbaaabbabaab
abbbaabbabbbbabaafaedggeedfcbdabhhgg
cadcfeddgfdgbgigaaedggiafaecggegdaih
ehahbahigceifgbfgefgaifabifagaegeacgbb
eagfggeeggafbacgfcdbeiffaafcidahgdeefg
hhcggaegdebhhegeghcegadfbdiagefcicggi
fdcgaaggfbigaicfbhecaecbceiaicebgbgiec
deggfgegaedggfiiciiiffhhggcgfgcdggefcb
eeigefibgibgggbhhfbcgifdehedfdagicdbhic
gaiedaehahghcihdghfhbiicecbiichihiiigi
ddgehhdfdchcbafgfbhaheagegecafehgcfg
gggcagfhhghbaihidiehhfdeggdgcihggggh
adahigigbgecgedfcdggaccdehiicigfbffhgg
aeidbbeibbeiifdgfdhieeeieeecifdgdahdigg
fhegfiaffiggbcbcehceabfbedbiibfbfdedee
hgigfaaiggagbeiichiedifbehgbccahhbiibib
bibdcbahaidhfahiihiczagdafaoaheiecggch
gicbbhcgbehcfcoabicfdhhcdbbcagbdaiobb
gbeadeddezcfobfdhgdobdgooiigdocdaoofi
dhzshabefourfirsthintisyourlastcommand
U2FsdGVkX186tYU0hVJBXXUnBUO7C0+X4
KUWnWkCvoZSxbRD3wNsGWVHefvdrd9zab
baabababbbaabbabbbaababbbaababaabbba
abaQvX0t8v3jPB4okpspxebRi6sE1BMI5HI8
Rku+KejUqTvdWOX6nQjSpepXwGuN/jJsha
befanstoo
```

*(The plaintext giveaways embedded in the blob — `…shabefourfirsthintisyourlastcommand` ("…sha be four; first hint is your last command") and the trailing Base64 — are the SalPhaseIon entry material.)*

### 2021-05-06 — Official instruction: how to enter SalPhaseIon

A (since-deleted) account posted the exact instruction. It reveals that you take **all the text on the initial puzzle image — including the Bitcoin address — and SHA-256 it** to get the URL for SalPhaseIon.

![SalPhaseIon SHA-256 instruction, Telegram 2021-05-06](assets/walkthrough/hints/2021-05-06-salph-instructions.png)

> **Deleted Account:**
> SHA-256(GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe)

```python
>>> import hashlib
>>> h = hashlib.sha256()
>>> h.update('GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe'.encode())
>>> h.hexdigest()
'89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32'
```

So the SalPhaseIon URL is:
`gsmg.io/89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32` — mirrored at [gsmg-archive.org → SalPhaseIon](https://gsmg-archive.org/#section-salphaseion)

### 2021-08-11 — "The solver will find a way to 'decrypt' it" **[ENDGAME]**

Confirms the final address is **reached by solving** (not a pre-known address), and that the last step involves a **"decrypt."**

> **Jrk Bgrt** (admin): The one to be found by solving the puzzle yes … And the solver will find a way to 'decrypt' it.

### 2021-12-02 — Official Hint: "There is Another DOOR"

![Another door hint, Telegram 2021-12-02](assets/walkthrough/hints/2021-12-02-another-door-hint.png)

> **Jrk Bgrt** (admin) → *Deleted Account ("give a hint, pls, with the first day of winter 2021-2022 :) omikron colla…")*:
> There is
> Another
> D
> O
> O
> R

### 2021-12-25/26 — Official Christmas Hint: primes + "zeroed out" **[ENDGAME]**

One of the most load-bearing endgame hints. Jrk reconfirms the "another door" idea, confirms **prime numbers** are definitely required to proceed, and — crucially — states that some characters need to be **"zeroed out"**.

> **Note on date:** the README's index lists this as "2021-12-26"; the asset filename is `2021-12-25-hint.png`. Same message, minor date discrepancy noted.

![Christmas zeroed-out hint, Telegram 2021-12-25/26](assets/walkthrough/hints/2021-12-25-hint.png)

> **Jrk Bgrt** (admin):
> The previous "there is another door hint" is still a thing. We're not sure if anyone has found another door so far, and we can't check that… We've seen prime numbers being mentioned; well, that is definitely an aspect which is required to proceed. Furthermore, along the way, some characters need to be 'zeroed out'.. Best of luck and happy holidays! 🙌

### 2021-12-31 — "Neo's passport"

A New Year's joke that doubles as a Matrix nod — the first of several Neo/Matrix references (see the 2023-12-26 "purple pill").

> **Jrk Bgrt** (admin): The only date I give away is the expiry date of neo's passport.

### 2022-12-10 — *Cosmic Duality* book photo

A photo of a book titled **Cosmic Duality** — the namesake of the final, still-unsolved stage.

![Cosmic Duality book photo, Telegram 2022-12-10](assets/walkthrough/hints/2022-12-10-cosmic.png)

The book cover itself:

![Cosmic Duality book cover](assets/walkthrough/hints/cosmic-duality-book.png)

### 2023-01-09 — "Prime number is very important" **[ENDGAME]**

![Prime number importance hint, Telegram 2023-01-09](assets/walkthrough/hints/2023-01-09-prime-number.png)

> **Jrk Bgrt** (admin):
> At least prime number is very important to get any further.

### 2023-01-12 — Semi-official: "Theory of everything is a valid path" **[ENDGAME]**

A pivotal hint: focusing on the **theory of everything** is a legitimate route to the private key.

![Theory of everything hint, Telegram 2023-01-12](assets/walkthrough/hints/2023-01-12-theory-of-everything.png)

> **Jrk Bgrt** (admin):
> Focussing on the theory of everything is also still a valid path to reaching the private key.

### 2023-01-12 (more) — "Higher than sqrt(-1)" / "an imaginary puzzle would" **[ENDGAME]**

The same exchange that produced "theory of everything is a valid path" also carried an explicit **imaginary-number** hint, and confirmation that solvers were close — Jrk had checked a community GitHub.

> **Jrk Bgrt** (admin): I checked a certain GitHub yesterday … You guys are really getting close.
> **Jrk Bgrt** (admin): At least higher than sqrt(-1).
> **Jrk Bgrt** (admin): An imaginary puzzle would. … the remaining 2.5 btc is well deserved… Or 5, who knows.

### 2023-01-25 — "42" **[ENDGAME]**

A single message reinforcing the **theory-of-everything / answer-to-everything** thread.

> **Jrk Bgrt** (admin): 42


---

## BLOQUE 3: ECUACIONES FASE 2 (`sqrt(-1)`, `42`, MARCHA ATRÁS) + `O7` EN `gsmg_oracle.py`

- **Valores base:** `Q=32`, `B=((i5 - i))^2 = (4i)^2 = -16`, `H=42*-1=-42`, `S=2+5*6=32`
- **Plantilla sustituida directa:** `# X 2 32 -42 4 Y 0 32 -16 15 #`
- **Plantilla en reversa (coordenadas):** `# 51 52 28 0 Y 4 24 23 2 X #`
- **Ramas / potencias superiores a `sqrt(-1)`:** `i^1=i`, `i^2=-1`, `i^3=-i`, `i^4=1`; `(5i-i)^2=-16`, `(5i+i)^2=-36`, `|(4i)^2|=16`, `(5-1)^2=16`, `25` (`i5` sin restar).
  [PASS] ct_phase2.txt: ASCII_TEXT racha=648
  [PASS] ct_phase32.txt: ASCII_TEXT racha=447
- **Cadenas base:** `1,424` | **Claves únicas (`raw`/`sha256`/`dsha256`):** `4,272`
- **Evaluaciones totales (4 candados × 2 KDFs):** `34,176`
- **Paddings PKCS#7 válidos:** `137` (esperado por azar `~133.5`)
- **Hits del Oráculo:** **0**


*(Completado en 42.73s)*
