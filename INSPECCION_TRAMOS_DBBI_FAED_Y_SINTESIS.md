================================================================================
BLOQUE 1: ULTIMAS 250 LINEAS DE WALKTHROUGH_SECCIONES_4_A_9.md (total=1443)
================================================================================
> **Jrk Bgrt** (admin): 42

### 2023-02-23 — Official Hint: binary string

A long binary string was posted. Each group is 8 bits, written **bit-reversed (LSB-first) within each byte** (the recurring trailing `…110` pattern), **and the byte order is reversed too**. The complete decode is therefore: reverse the bits in each byte, **then** reverse the whole sequence of bytes, then read as ASCII. The full binary exactly as posted (161 bytes, transcribed verbatim and verified to decode cleanly):

![Binary string hint, Telegram 2023-02-23](assets/walkthrough/hints/2023-02-23.png)

```
00100110 10100110 11001110 10010110 10110110
11110110 01001110 00001110 10011110 10000110
11101110 10000110 10100110 01101110 10010110
11100110 10100110 10101110 01001110 00101110
10000110 11001110 10010110 00001110 10100110
00101110 11001110 00101110 11001110 10000110
00110110 10011110 01001110 10100110 01101110
00101110 10010110 11100110 01110110 10010110
10100110 10100110 11001110 00101110 11110110
01110110 10100110 01001110 10101110 11110110
10011110 00101110 10101110 01000110 11001110
10100110 10011110 10100110 01001110 10101110
11110110 10011110 01100110 11110110 00101110
01110110 11110110 01001110 01100110 01110110
10010110 11001110 00101110 10010110 00100110
01001110 11110110 11101110 11001110 11001110
10000110 00001110 10100110 00010110 00101110
10011110 10000110 11101110 10000110 10100110
01101110 10010110 11100110 00101110 01110110
11110110 11101110 10100110 11101110 11100110
01110110 10000110 10011110 01110110 10010110
10011110 10100110 11000110 10010110 11110110
00010110 11000110 10010110 00010110 11000110
01001110 10000110 10100110 01001110 11110110
01100110 10100110 01000110 11001110 00100110
01001110 11110110 11101110 00101110 11001110
10000110 00110110 00101110 11001110 10010110
00110110 10110110 10101110 11001110 00011110
10010110 01001110 00101110 10000110 10110110
11001110 10100110 10110110 10010110 01001110
00001110 10100110 10101110 00110110 01000110
11101110 11110110 00110110 00110110 10100110
10011110
```

Decoding — reverse the bits in each byte, then reverse the whole sequence of bytes, then read as ASCII (**161 bytes → 161 characters, verified byte-exact**) — it reads:

```
yellowblueprimes matrixsumlist lastwordsbeforearchichoice yinyang
wewontgiveawaythepassword itsinfrontofyoureyesbutyourenotseeingit
verylaststepisatruegiveaway promised
```

The first four tokens are the believed Cosmic-Duality ingredients; the last four are the taunt ("we won't give away the password; it's in front of your eyes but you're not seeing it; the very last step is a true giveaway; promised").

### 2023-08-03 — Official Hint: "Are you really looking for just the btc…?"

In response to a plea to "shine us some light," Jrk gives two cryptic lines.

![Looking for just the btc hint, Telegram 2023-08-03 (1/2)](assets/walkthrough/hints/2023-08-03-1.png)

> **Jrk Bgrt** (admin) → *Zil ("@SoWut please shine us some 'light'")*:
> Ok ok ok ok. I can't hold this one any longer.
> **Jrk Bgrt** (admin): Are you really looking for just the btc…?

![Hardest part is done, Telegram 2023-08-03 (2/2)](assets/walkthrough/hints/2023-08-03-2.png)

> **Jrk Bgrt** (admin) → *Sid2408 ("But you can confirm if there is indeed a 3rd door that is yet to be foun…")*:
> I saw that you guys got really really far already.
> **Jrk Bgrt** (admin): Actually, the hardest part is done.

> **Community interpretation:** the recurring "…" in the puzzles may be a stand-in for the word **"key"**, so the sentence reads "Are you really looking for just the **btc key**…?" — i.e. *look for the key*.

### 2023-08-04 — "Globally supporting my generation" **[ENDGAME]**

A phrase hint posted the day after the "just the btc?" reveal — widely read as an acrostic for **G S M G**.

> **Jrk Bgrt** (admin): "Globally supporting my generation"

### 2023-08-06 — Official Hint: "The puzzle talks for me" + "ying yang" **[ENDGAME]**

A four-part exchange. Jrk gets uncharacteristically emotional ("it was nice knowing you all"), warns puzzlers to be careful, and — most importantly — gives what he calls "probably the last hint": once you reach a **"ying yang"** (yinyang), you'll solve it the same day.

![The puzzle talks for me, Telegram 2023-08-06 (1/4)](assets/walkthrough/hints/2023-08-06-1.png)

> **Jrk Bgrt** (admin): This may sound a little dramatic but if I suddenly can't answer you guys anymore, it was nice knowing you all ❤️.
> **Jrk Bgrt** (admin): Oh, and be careful of what you get yourselves into. 🫢
> **E:** ???
> **Jrk Bgrt** (admin): I'll not explain why.
> **Jrk Bgrt** (admin): The puzzle talks for me.
> **E:** ???
> **Jrk Bgrt** (admin): And don't worry, I'll just be here in the meanwhile 😘

![What Jrk wishes, Telegram 2023-08-06 (2/4)](assets/walkthrough/hints/2023-08-06-2.png)

> **Jrk Bgrt** (admin) → *Sid2408 ("Do you wish for puzzle to get solved or you would want it to stay as it…")*:
> I wish only for that the puzzle provided some exciting pieces of information. That others have learned something new and that for some it is simply entertaining. I hope that the person who connects the last pieces for the 'main price' will thus get its hands on the private key and hold or spend it wisely, but mostly enjoy it. And lastly, I hope to witness the day that the last scene of mr. Robot becomes a reality.

![Ying yang hint, Telegram 2023-08-06 (3/4)](assets/walkthrough/hints/2023-08-06-3.png)

> **Jrk Bgrt** (admin):
> Probably the last hint:
>
> Once you hit a "ying yang", you'll be able to solve it the same day.

![Salvation part exchange, Telegram 2023-08-06 (4/4)](assets/walkthrough/hints/2023-08-06-4.png)

> **Jrk Bgrt** (admin) → *Zil ("unless Jrk thinks we already know something, which we do not")*: Something was solved rather… remarkable.
> **RdfBbx** → *Jrk Bgrt ("Something was solved rather… remarkable.")*: Has anyone passed the salvation part?
> **Jrk Bgrt** (admin): Partly.
> **ArchOptic:** Don't give away too much. Especially if someone is close!
> **Jrk Bgrt** (admin): I won't!
> **Jrk Bgrt** (admin): Ok, although I somehow feel the need to have my eyes at this chat all of a sudden it's time for me to shut up again and see my little ones play in an obstacle parc here on France. Ciao!

### 2023-08-06 (more) — Endgame mechanics: the private key, the no-halving scenario, internet-to-claim **[ENDGAME]**

The same day as the "ying yang" hint, Jrk spelled out several endgame mechanics: whoever connects the last pieces gets the **private key**; his friends and family could together access his data (in which case "don't expect a halving"); he considered but rejected a **24-hour killswitch**; solvers already have **all the information needed**; and the **internet is required only to CLAIM** the prize, not to solve it.

> **Jrk Bgrt** (admin): the person who connects the last pieces … will thus get its hands on the private key …
> **Jrk Bgrt** (admin): my friends and family can get to all my data if they'd work together. In that scenario, don't expect a halving …
> **Jrk Bgrt** (admin): I thought of a 24h Killswitch, but nah. … you'll need the internet to claim the prize.

### 2023-11-24 — "Is internet still required to solve it?" → "Nope" **[ENDGAME]**

Resolves the long-running question: with the available knowledge, **solving needs no internet** (only claiming does).

> **[user]:** Given the available knowledge, is internet still required to solve it?
> **Jrk Bgrt** (admin): Nope

### 2023-12-26 — "The purple pill"

A Matrix red+blue → **purple** variant, tying into the recurring colour theme (infrared, yellow/blue, purple/orange).

> **Jrk Bgrt** (admin): Have you tried the purple pill already?

### 2024-01-26 — "Regular Bitcoin Private key" **[ENDGAME]**

Pins down the **output format** of the whole puzzle: a standard Bitcoin private key.

> **Jrk Bgrt** (admin): Regular Bitcoin Private key

### 2024-03-26 — "No more puzzle questions"

A policy change: Jrk stops answering puzzle questions; any future hint will only be **broadcast in the channel**.

> **Jrk Bgrt** (admin): I decided not to answer any puzzle questions anymore. If there will be a hint (ever). It will be here.

### 2024-04-10 — Halving countdown: "1357 blocks to go"

![1357 blocks to go, Telegram 2024-04-10](assets/walkthrough/hints/2024-04-10.png)

> **Jrk Bgrt** (admin):
> 1357 blocks to go 🔥

### 2024-04-19 — Second halving + "hold on to Bitcoin"

The second Bitcoin halving. The prize was halved again (now ~**1.25 BTC**). Jrk frames the puzzle's "obvious" reward as the lesson to **hold Bitcoin**, and signs off "see you in 4 years."

![Happy halving, Telegram 2024-04-19 (1/2)](assets/walkthrough/hints/2024-04-19-1.png)

> **Jrk Bgrt** (admin): Happy halving everyone! 🎉
> **Jrk Bgrt** (admin): For those that still haven't solved the puzzle. There are few prizes to win besides the banter in this chat. A private key, some 'obscure' intel, or what I hope most of you have discovered by now, the most obvious reason to make sure you hold on to Bitcoin 😉.

![See you in 4 years, Telegram 2024-04-19 (2/2)](assets/walkthrough/hints/2024-04-19-2.png)

> **gnomad:** you were right
> **Jrk Bgrt** (admin): 16$ fee. Damn.
> **Jrk Bgrt** (admin): Well, anyway, see you in 4 years! Good luck you all.
> **[user]:** Me? No. Don't know that guy. ❤️

### 2024-11-29 — "One microstep" / ASCII 127 / the last digit of pi **[ENDGAME]**

Three concrete late-stage hints: solvers are **one microstep** from a same-day solve; Jrk says he'd personally go for **ASCII 127** (the `DEL` control character — which dovetails with the "zeroed out" / character-deletion thread); and you **only need the last digit of pi** to progress.

> **Jrk Bgrt** (admin): If you guys got 1 microstep further, the puzzle will likely be solved the same day.
> **Jrk Bgrt** (admin): I think I'll be going for ASCII 127 myself. But not overly dramatic.
> **Jrk Bgrt** (admin): You only need the last number of pi and it might get you somewhere.

### 2025-04-28 — "Did anyone find yingyang? I don't think so" **[ENDGAME]**

A status update on the key milestone: as of 2025, **nobody has reached "yingyang."** Once someone does, Jrk reiterates it is **~2 hours, max** to a full solve.

> **Jrk Bgrt** (admin): Did anyone found yingyang? I don't think so … when yingyang is reached, 2 hours max. It's the next phase, but I await the day someone finally gets there.

### 2025-09-15 — Purple carrots (a colour-theme aside)

Trivia that fits the colour thread (purple → orange; the Dutch House of Orange).

> **Jrk Bgrt** (admin): Carrots were originally purple, until the Dutch turned them orange in the 1600s to kiss up to their royal family.

### 2026-01-01 — New Year's Hint ("a tiny hint")

Five messages posted exactly one minute apart (`8:15`–`8:19 PM`), the last carrying a long binary block.

![New Year binary hint, Telegram 2026-01-01](assets/walkthrough/hints/2026-01-01-new-year-hint.png)

The binary (8-bit groups, standard MSB ASCII this time), copyable:

```
01001000 01100001 01110000 01110000 01111001 00100000 01101110 01100101 01110111 00100000 01111001 01100101 01100001 01110010 00100001 00100000 01001101 01100001 01101011 01100101 00100000 01110100 01101000 01100101 00100000 01100010 01100101 01110011 01110100 00100000 01101111 01100110 00100000 01100101 01110110 01100101 01110010 01111001 01110100 01101000 01101001 01101110 01100111 00101110 00100000 01001111 01101000 00101100 00100000 01100001 01101110 01100100 00100000 01101000 01100101 01110010 01100101 00100111 01110011 00100000 01100001 00100000 00100010 01110100 01101001 01101110 01111001 00100000 01101000 01101001 01101110 01110100 00100010 00100000 00111100 00110011 00101110
```

Decoded:

> Happy new year! Make the best of everything. Oh, and here's a "tiny hint" <3.

**Observations:**
- Each of the five messages is purposely **1 minute apart** (8:15–8:19 PM).
- The hint is again delivered as binary text.
- The "tiny hint" is deliberately ambiguous — it is unclear whether the timing, the wording, the `<3`, or something else is the actual hint.

### 2026-03-03 — "No hints, only free will" + Jacque Fresco **[ENDGAME]**

A cluster of 2026 messages: a determinism musing ("no hints, only free will"), a nod to **Jacque** (Fresco — the Venus Project / resource-based economy, echoing Phase 3's "Free Will" theme), a "Bingo" confirming a community guess, the restated mechanic that **reaching the next phase means the prize is claimed instantly**, and a mention of rewatching "episode 3.5."

> **Jrk Bgrt** (admin): No hints, only free will. … Jacque was quite an inspiring lad I'd say. … Bingo … If any of you reaches the next phase, the price is taken in no-time. … I'm going to rewatch episode 3.5 with the better half.

### 2026-05-28 — "The puzzle is still valid!"

The most recent confirmation that the puzzle remains **unsolved and active**.

> **Jrk Bgrt** (admin): Ah, ofcourse. The puzzle is still valid!

### 2026-07-12 — Live @SoWut session: "close friends have the best chance" **[ENDGAME]**

The creator (now posting as **@SoWut**) dropped into the SalPhaseIon group for a long, candid session. The one line he **explicitly tagged as a hint** says the winning element is **personal and knowable**: his close friends and family "have the best chance" of solving it because they *know* something — even though they lack the technical skills others have. It dovetails with the 2023-02-23 taunt that the password is "in front of your eyes." He also re-confirmed the endgame is intact: **SalPhaseIon is "100% solvable,"** still **offline-solvable**, the residual search is **small** ("still solvable with a few stable qubits" — hyperbole for *brute-forceable*, not that a quantum computer is required), and the **prize is still available** (unclaimed). A separate, mood-coloured aside — *"the 5 BTC was never the actual prize, only a tiny fraction"* / *"a secret I wanted to share with the planet"* — is **philosophical, not a cryptographic instruction** (he was openly drinking) and should not be read as an actionable value.

> **Jrk (@SoWut)**: My close friends have the best chance of solving it (a few tried). But they don't have the skills some of you do. **NOTE: that is a hint.** … "salphaseion is 100% solvable?" → **Yes.** … it's all still solvable with a few stable qubits. … (And yes, the btc is still available.)

*Community, not creator (same session):* a longtime member, **@Mikejones90212**, shared a structural observation — `len(dbbi) + len(faed) = 91 + 570 = 661` is **prime**, and extracting its prime-position characters leaves exactly **`121 = 11²`** — which this project independently **verified** in-harness (the arithmetic is exact; the grid's *meaning* is still open). The creator's only reply was a noncommittal *"I don't know right now."*

---

### Endgame hint synthesis (what's still OPEN)

Pulling together the **[ENDGAME]** hints, the community's working model of the unsolved Cosmic Duality / final-key stage rests on these confirmed creator statements:

1. **Primes 2, 3, 5, 7** are required ("the prime part," 2021-03-01; "prime number is very important," 2023-01-09; "definitely required to proceed," 2021-12-25).
2. **Some characters must be "zeroed out"** (2021-12-25), associated with **`fefefe` = 104 = `101 010`** (2021-03-01).
3. The **"theory of everything"** is a valid path to the private key (2023-01-12).
4. There is **"another door"** that, as of the creator's last checks, may never have been publicly found (2020-05-11, 2020-08-02, 2021-12-02).
5. Reaching a **"ying yang" (yinyang)** is the breakthrough — solvable the same day afterward (2023-08-06). This dovetails with the 2023-02-23 decode: `…yinyang … the password is in front of your eyes … very last step is a true give away`.
6. The final output is a **regular Bitcoin private key** (2024-01-26), reached by **solving and then "decrypting"** (2021-08-11). The **internet is needed only to claim it, not to solve** (2023-08-06, 2023-11-24) — everything required to solve is already in hand.
7. The **"theory of everything"** thread is reinforced by **"42"** (2023-01-25) and an explicit **imaginary-number** nudge — "higher than `sqrt(-1)`," "an imaginary puzzle would" (2023-01-12).
8. Late, concrete nudges: you are **"one microstep"** away (2024-11-29); try **ASCII 127** (`DEL`, dovetailing with "zeroed out") and **the last digit of pi** (2024-11-29); the **"another door"** sits at **{1},{4},{21}** (2021-03-31). A recurring **colour** thread runs through it all (yellow/blue → infrared → purple pill → purple carrots).
9. As of 2025, **nobody has reached "yingyang"** — the gating breakthrough — and reaching it means **~2 hours to a full solve** (2025-04-28). The puzzle is confirmed **still unsolved and valid**, most recently on **2026-07-12**, when the creator re-affirmed SalPhaseIon is **"100% solvable"** and offline-solvable.
10. The creator's one explicitly-tagged **2026-07-12** hint reframes the missing element as **personal and knowable**: his close friends/family "have the best chance" of solving it because they *know* something, even without the technical skills — i.e. the final element is a knowable datum **hidden in plain sight** (dovetailing with the 2023-02-23 "in front of your eyes" taunt), not fresh entropy.

**Status: OPEN.** No public, verified solution to the endgame exists. The puzzle is reproducibly solved through Phase 3.2 only; everything past SalPhaseIon / Cosmic Duality remains unsolved, and the prize address is **unclaimed** (the spent outputs are the creators' scheduled halving moves, not a solve).

</details>

================================================================================
BLOQUE 2: DECODIFICACION POR TRAMOS SEPARADOS EN dbbi (91) Y faed (570)
================================================================================

### 2.1 7 Filas de 13 chars (`F0..F6`)

**a) a=1..9 Base-10**
| Fila | Texto | Entero (dir) | Hex (dir) | ASCII (dir) | ASCII (rev) |
|---|---|---|---|---|---|
| F0 | `dbbibfbhccbeg` | `4229262833257` | `03d8b3b57669` | `....vi` | `.....h` |
| F1 | `bihabebeihbeg` | `2981252598257` | `02b6208089f1` | `.. ...` | `....d.` |
| F2 | `gegebebbgehhe` | `7575252275885` | `06e3c03892ad` | `...8..` | `.Z`f.=` |
| F3 | `bhhfbabfdhbef` | `2886212648256` | `029fffadfd40` | `.....@` | `....."` |
| F4 | `fcdbbfcccgbfb` | `6342263337262` | `05c4ac5a712e` | `...Zq.` | `.c.I..` |
| F5 | `eeggecbedcibf` | `5577532543926` | `05129ed893b6` | `......` | `..N..{` |
| F6 | `bffgigbeeeabe` | `2667972555125` | `026d2f8e7175` | `.m/.qu` | `..W+..` |
- *Concat dir (42B):* ratio=0.286, racha=3 | `....vi.. ......8.......@...Zq........m/.qu`
- *Concat rev (42B):* ratio=0.310, racha=3 | `.....h....d..Z`f.=.....".c.I....N..{..W+..`

**b) a=1..9 Base-9 biy**
| Fila | Texto | Entero (dir) | Hex (dir) | ASCII (dir) | ASCII (rev) |
|---|---|---|---|---|---|
| F0 | `dbbibfbhccbeg` | `1203056966959` | `01181bc87d2f` | `....}/` | `.... .` |
| F1 | `bihabebeihbeg` | `875681736649` | `cbe2b2e7c9` | `.....` | `..H...` |
| F2 | `gegebebbgehhe` | `2160367886228` | `01f6fff5df94` | `......` | `..B...` |
| F3 | `bhhfbabfdhbef` | `846218673852` | `c506903ebc` | `...>.` | `..yd..` |
| F4 | `fcdbbfcccgbfb` | `1803558964025` | `01a3ec7dcb39` | `...}.9` | `.....` |
| F5 | `eeggecbedcibf` | `1596403384503` | `0173b10e80b7` | `.s....` | `.....'` |
| F6 | `bffgigbeeeabe` | `777200376398` | `b4f4c09a4e` | `....N` | `.X...n` |
- *Concat dir (39B):* ratio=0.179, racha=2 | `....}/..............>....}.9.s........N`
- *Concat rev (41B):* ratio=0.195, racha=2 | `.... ...H.....B.....yd............'.X...n`

**c) a=0..8 Base-10**
| Fila | Texto | Entero (dir) | Hex (dir) | ASCII (dir) | ASCII (rev) |
|---|---|---|---|---|---|
| F0 | `dbbibfbhccbeg` | `3118151722146` | `02d6005364a2` | `...Sd.` | `...*..` |
| F1 | `bihabebeihbeg` | `1870141487146` | `01b36d1e782a` | `..m.x*` | `..E(R.` |
| F2 | `gegebebbgehhe` | `6464141164774` | `05e10cd680e6` | `......` | `.W..nv` |
| F3 | `bhhfbabfdhbef` | `1775101537145` | `019d4c4beb79` | `..LK.y` | `..SHm[` |
| F4 | `fcdbbfcccgbfb` | `5231152226151` | `04c1f8f85f67` | `...._g` | `.a..x.` |
| F5 | `eeggecbedcibf` | `4466421432815` | `040feb7681ef` | `...v..` | `......` |
| F6 | `bffgigbeeeabe` | `1556861444014` | `016a7c2c5fae` | `.j|,_.` | `......` |
- *Concat dir (42B):* ratio=0.357, racha=4 | `...Sd...m.x*........LK.y...._g...v...j|,_.`
- *Concat rev (42B):* ratio=0.310, racha=4 | `...*....E(R..W..nv..SHm[.a..x.............`

**d) a=0..8 Base-9**
| Fila | Texto | Entero (dir) | Hex (dir) | ASCII (dir) | ASCII (rev) |
|---|---|---|---|---|---|
| F0 | `dbbibfbhccbeg` | `885323738418` | `ce21682d32` | `.!h-2` | `......` |
| F1 | `bihabebeihbeg` | `557948508108` | `81e85297cc` | `..R..` | `..M...` |
| F2 | `gegebebbgehhe` | `1842634657687` | `01ad05958f97` | `......` | `.@H...` |
| F3 | `bhhfbabfdhbef` | `528485445311` | `7b0c2feebf` | `{./..` | `.g..F.` |
| F4 | `fcdbbfcccgbfb` | `1485825735484` | `0159f21d7b3c` | `.Y..{<` | `g....` |
| F5 | `eeggecbedcibf` | `1278670155962` | `0129b6ae30ba` | `.)..0.` | `.V..j*` |
| F6 | `bffgigbeeeabe` | `459467147857` | `6afa604a51` | `j.`JQ` | `.....q` |
- *Concat dir (38B):* ratio=0.421, racha=4 | `.!h-2..R........{./...Y..{<.)..0.j.`JQ`
- *Concat rev (41B):* ratio=0.244, racha=2 | `........M....@H....g..F.g.....V..j*.....q`


### 2.1 7 Filas de 12 chars alineados (sin single C12 / C10)

**a) a=1..9 Base-10**
| Fila | Texto | Entero (dir) | Hex (dir) | ASCII (dir) | ASCII (rev) |
|---|---|---|---|---|---|
| F0 | `dbbibfbhccbe` | `422926283325` | `62785ef23d` | `bx^.=` | `y..#h` |
| F1 | `bihabebeihbe` | `298125259825` | `4569a67431` | `Ei.t1` | `{(...` |
| F2 | `gegebebbgehh` | `757525227588` | `b06005a844` | `.`..D` | `.9-0=` |
| F3 | `bhhfbabfdhbe` | `288621264825` | `43332affb9` | `C3*..` | `{..."` |
| F4 | `fcdbbfcccgbf` | `634226333726` | `93aad5d81e` | `.....` | `...j.` |
| F5 | `eeggecbedcbf` | `557753254326` | `81dcaf41b6` | `...A.` | `.(..{` |
| F6 | `bffgigbeeebe` | `266797255525` | `3e1e5b0b65` | `>.[.e` | `z]cG.` |
- *Concat dir (35B):* ratio=0.486, racha=4 | `bx^.=Ei.t1.`..DC3*..........A.>.[.e`
- *Concat rev (35B):* ratio=0.514, racha=5 | `y..#h{(....9-0={..."...j..(..{z]cG.`

**b) a=1..9 Base-9 biy**
| Fila | Texto | Entero (dir) | Hex (dir) | ASCII (dir) | ASCII (rev) |
|---|---|---|---|---|---|
| F0 | `dbbibfbhccbe` | `133672996328` | `1f1f880de8` | `.....` | `&wH.x` |
| F1 | `bihabebeihbe` | `97297970738` | `16a7693632` | `..i62` | `&.G..` |
| F2 | `gegebebbgehh` | `240040876247` | `37e38d18d7` | `7....` | `Ax[J.` |
| F3 | `bhhfbabfdhbe` | `94024297094` | `15e448ea86` | `..H..` | `&..Av` |
| F4 | `fcdbbfcccgbf` | `200395440447` | `2ea87fc13f` | `....?` | `. .o.` |
| F5 | `eeggecbedcbf` | `177378153774` | `294c8fd52e` | `)L...` | `-.p.N` |
| F6 | `bffgigbeeebe` | `86355597389` | `141b31d84d` | `..1.M` | `&....` |
- *Concat dir (35B):* ratio=0.343, racha=4 | `.......i627......H......?)L.....1.M`
- *Concat rev (35B):* ratio=0.571, racha=4 | `&wH.x&.G..Ax[J.&..Av. .o.-.p.N&....`

**c) a=0..8 Base-10**
| Fila | Texto | Entero (dir) | Hex (dir) | ASCII (dir) | ASCII (rev) |
|---|---|---|---|---|---|
| F0 | `dbbibfbhccbe` | `311815172214` | `4899a1f076` | `H...v` | `_.L!.` |
| F1 | `bihabebeihbe` | `187014148714` | `2b8ae9726a` | `+..rj` | `aII..` |
| F2 | `gegebebbgehh` | `646414116477` | `968148a67d` | `..H.}` | `.Zp.v` |
| F3 | `bhhfbabfdhbe` | `177510153714` | `29546dfdf2` | `)Tm..` | `a,..[` |
| F4 | `fcdbbfcccgbf` | `523115222615` | `79cc18d657` | `y...W` | `x1Bh.` |
| F5 | `eeggecbedcbf` | `446642143215` | `67fdf23fef` | `g..?.` | `wI...` |
| F6 | `bffgigbeeebe` | `155686144414` | `243f9e099e` | `$?...` | ``~.F.` |
- *Concat dir (35B):* ratio=0.457, racha=4 | `H...v+..rj..H.})Tm..y...Wg..?.$?...`
- *Concat rev (35B):* ratio=0.629, racha=6 | `_.L!.aII...Zp.va,..[x1Bh.wI...`~.F.`

**d) a=0..8 Base-9**
| Fila | Texto | Entero (dir) | Hex (dir) | ASCII (dir) | ASCII (rev) |
|---|---|---|---|---|---|
| F0 | `dbbibfbhccbe` | `98369304268` | `16e74476cc` | `..Dv.` | `.?.{\` |
| F1 | `bihabebeihbe` | `61994278678` | `0e6f259f16` | `.o%..` | `...o.` |
| F2 | `gegebebbgehh` | `204737184187` | `2fab4981bb` | `/.I..` | `9@..s` |
| F3 | `bhhfbabfdhbe` | `58720605034` | `0dac05536a` | `...Sj` | `..t.Z` |
| F4 | `fcdbbfcccgbf` | `165091748387` | `26703c2a23` | `&p<*#` | `%.r..` |
| F5 | `eeggecbedcbf` | `142074461714` | `21144c3e12` | `!.L>.` | `%.,.2` |
| F6 | `bffgigbeeebe` | `51051905329` | `0be2ee4131` | `...A1` | `.q{..` |
- *Concat dir (35B):* ratio=0.514, racha=8 | `..Dv..o%../.I.....Sj&p<*#!.L>....A1`
- *Concat rev (35B):* ratio=0.457, racha=2 | `.?.{\...o.9@..s..t.Z%.r..%.,.2.q{..`


### 2.2 Ventanas fijas `k` y delimitadores `a..i` — Top 15 en `dbbi` y `faed`

**Top 15 en `dbbi`:**
| # | Configuracion | Racha | Ratio | ASCII / Texto (primeros 64) | Hex (20B) |
|---:|---|---:|---:|---|---|
| 1 | `k=7 B9_08 bytes_cat` | 8 | 0.513 | `.kd:..G2QGUL4g.'}.)v..E....).f...*...(.` | `196b643ac87f47325147554c3467af277dc52976` |
| 2 | `k=15 B9_08 bytes_cat` | 7 | 0.459 | `A8..L...,Rq..\....!W02zg7.K......4V..` | `413891f64ce392052c5271971e5c171ffcd02157` |
| 3 | `k=2 B10_19 bytes_cat` | 6 | 0.652 | `*...!.Hb.4;R9KK..KX4X>.@R8?*.!%..9K 6'..Ca.7..` | `2a1d1a1c211948620c343b52394b4b19164b5834` |
| 4 | `k=2 B10_19 mod256` | 6 | 0.652 | `*...!.Hb.4;R9KK..KX4X>.@R8?*.!%..9K 6'..Ca.7..` | `2a1d1a1c211948620c343b52394b4b19164b5834` |
| 5 | `k=4 B9_08 mod256` | 6 | 0.652 | `.~a.v,.gdKT.i...Gmq|qE.` | `ed7e61b6762c8467644b548169fb82a6476d717c` |
| 6 | `split('d') B10_19 bytes_cat` | 6 | 0.595 | `f.."9I.W..i.!.a..s...?.$.S**~].}0Ap1u` | `66ce15223949ce579fe769aa218761afd373ae0c` |
| 7 | `k=2 B9_biy bytes_cat` | 6 | 0.587 | `&.....AY./6J4DD..DP/P8.:J39&.."..4D.1$..=X.2..` | `261b181a1e1741590b2f364a344444171444502f` |
| 8 | `k=2 B9_biy mod256` | 6 | 0.587 | `&.....AY./6J4DD..DP/P8.:J39&.."..4D.1$..=X.2..` | `261b181a1e1741590b2f364a344444171444502f` |
| 9 | `k=2 B10_08 bytes_cat` | 6 | 0.500 | `......=W.)0G.@@..@M)M3.5G-4.......@.+...8V.,..` | `1f120f11160e3d57012930472e40400e0b404d29` |
| 10 | `k=2 B10_08 mod256` | 6 | 0.500 | `......=W.)0G.@@..@M)M3.5G-4.......@.+...8V.,..` | `1f120f11160e3d57012930472e40400e0b404d29` |
| 11 | `k=2 B9_08 bytes_cat` | 6 | 0.500 | `......7O.%,@*::..:F%F..0@)/......*:.'...3N.(..` | `1c110e10140d374f01252c402a3a3a0d0a3a4625` |
| 12 | `k=2 B9_08 mod256` | 6 | 0.500 | `......7O.%,@*::..:F%F..0@)/......*:.'...3N.(..` | `1c110e10140d374f01252c402a3a3a0d0a3a4625` |
| 13 | `split('e') B10_19 bytes_cat` | 6 | 0.429 | `...Kl."....M...X..Q..<V..1.M fF.d..` | `09d8d64b6c0b22d40203d64d0702e35806b85119` |
| 14 | `k=12 B9_biy bytes_cat` | 6 | 0.368 | `.....5....*....Amn||<..."....V($..:.G.` | `1f1f880de835a993ceb42ae7b886cb416d6e7c7c` |
| 15 | `k=10 B10_08 bytes_cat` | 6 | 0.317 | `..8*W"^=."\..T$.........V.........k.R....` | `b9db382a57225e3d01225cade0542408fd01cdff` |

**Top 15 en `faed`:**
| # | Configuracion | Racha | Ratio | ASCII / Texto (primeros 64) | Hex (20B) |
|---:|---|---:|---:|---|---|
| 1 | `k=2 B10_19 bytes_cat` | 26 | 0.811 | `=6M7. ).WI.$6/@HOG./O..%WI)b:..YI;C.KC.=.=G93%.3LM7M..%?*;B.?^.J` | `3d364d372e20291c57490e24362f40484f470f2f` |
| 2 | `k=2 B10_19 mod256` | 26 | 0.811 | `=6M7. ).WI.$6/@HOG./O..%WI)b:..YI;C.KC.=.=G93%.3LM7M..%?*;B.?^.J` | `3d364d372e20291c57490e24362f40484f470f2f` |
| 3 | `k=2 B9_biy bytes_cat` | 21 | 0.772 | `71F2*.%.OB.!1+:AH@.+H.."OB%Y5..QB6=.D=.7.7@4."..EF2F.."9&6<.9U.C` | `373146322a1d251a4f420d21312b3a4148400e2b` |
| 4 | `k=2 B9_biy mod256` | 21 | 0.772 | `71F2*.%.OB.!1+:AH@.+H.."OB%Y5..QB6=.D=.7.7@4."..EF2F.."9&6<.9U.C` | `373146322a1d251a4f420d21312b3a4148400e2b` |
| 5 | `k=2 B10_08 bytes_cat` | 15 | 0.698 | `2+B,#...L>..+$5=D<.$D...L>.W/..N>08.@8.2.2<.(..(AB,B...4.07.4S.?` | `322b422c23151e114c3e03192b24353d443c0424` |
| 6 | `k=2 B10_08 mod256` | 15 | 0.698 | `2+B,#...L>..+$5=D<.$D...L>.W/..N>08.@8.2.2<.(..(AB,B...4.07.4S.?` | `322b422c23151e114c3e03192b24353d443c0424` |
| 7 | `k=2 B9_08 bytes_cat` | 15 | 0.681 | `-'<( ...E8..'!07>6.!>...E8.O+..G8,3.:3.-.-6*$..$;<(<.../.,2./K.9` | `2d273c2820131b1045380317272130373e360421` |
| 8 | `k=2 B9_08 mod256` | 15 | 0.681 | `-'<( ...E8..'!07>6.!>...E8.O+..G8,3.:3.-.-6*$..$;<(<.../.,2./K.9` | `2d273c2820131b1045380317272130373e360421` |
| 9 | `k=9 B10_08 bytes_cat` | 11 | 0.445 | `...k..o.$.j9&.f...RR.o..4"..3h|o&{452.2`....&l.....}..t.%...'].9` | `1e10056b1f126f1024f96a3926f566dc029a5252` |
| 10 | `k=7 B9_08 mod256` | 8 | 0.451 | `.....3....3c...%.Q[.hM..PX5.vA....,.LRzc8a(.s.......o.fFlbbF#3..` | `e40205c2833390b8aadf3363868fa0258a515bef` |
| 11 | `k=7 B9_08 bytes_cat` | 7 | 0.496 | `(..#...1....+..q3...6K.&..F...D3Efc1 .1..6..)z%.....Q3.[;;...h&.` | `28fce423aa020f31051aadc22bde837133048d90` |
| 12 | `k=7 B10_08 bytes_cat` | 7 | 0.463 | `L..Bh....1.@Q.......e.oG.#........Z\B.]K.ec.M.<0.....`.wn..4&.GK` | `4cf5d04268821b1bec31a84051d016aa9407b1cb` |
| 13 | `k=4 B9_08 mod256` | 7 | 0.406 | `d$3...xg.e.\... .1...@|N......*p.>@.mc6...z..`.....!........%+.W` | `6424339b0d0a7867d465a35c0ddaa220e4318db5` |
| 14 | `k=57 B9_biy bytes_cat` | 7 | 0.404 | `......$AG....i1.....z...|G.N=f..l...?.@'...'...d.kO.1.8-.c|j....` | `11abb98ae586244147af171f0769311301d5900e` |
| 15 | `split('d') B10_08 bytes_cat` | 7 | 0.371 | `..........A..@...m.s..d...G!....;.h..W.....in<X..pLg.od~...L@.3.` | `01f819f402091b1becfe4103ad40f406136d1573` |


================================================================================
BLOQUE 3: SEGMENTOS `dbbi.split('b')` (26) Y `faed.split('g')` (primeros 30 de 108)
================================================================================

### 3.1 `dbbi.split('b')` (total=26, mostrando 26)

| # | Segmento | Len | `a=1..9` (B10) | `a=0..8` (B10) | `A1Z26` (1..26) | `mod 256` char |
|---:|---|---:|---:|---:|---|---|
| 0 | `d` | 1 | 4 | 3 | `D` | `.` (4) |
| 1 | `(vacio)` | 0 | 0 | 0 | `_` | `.` (0) |
| 2 | `i` | 1 | 9 | 8 | `I` | `.` (9) |
| 3 | `f` | 1 | 6 | 5 | `F` | `.` (6) |
| 4 | `hcc` | 3 | 833 | 722 | `A` | `A` (65) |
| 5 | `eg` | 2 | 57 | 46 | `E` | `9` (57) |
| 6 | `iha` | 3 | 981 | 870 | `S` | `.` (213) |
| 7 | `e` | 1 | 5 | 4 | `E` | `.` (5) |
| 8 | `eih` | 3 | 598 | 487 | `Z` | `V` (86) |
| 9 | `eggege` | 6 | 577575 | 466464 | `K` | `'` (39) |
| 10 | `e` | 1 | 5 | 4 | `E` | `.` (5) |
| 11 | `(vacio)` | 0 | 0 | 0 | `_` | `.` (0) |
| 12 | `gehhe` | 5 | 75885 | 64774 | `Q` | `m` (109) |
| 13 | `hhf` | 3 | 886 | 775 | `B` | `v` (118) |
| 14 | `a` | 1 | 1 | 0 | `A` | `.` (1) |
| 15 | `fdh` | 3 | 648 | 537 | `X` | `.` (136) |
| 16 | `effcd` | 5 | 56634 | 45523 | `F` | `:` (58) |
| 17 | `(vacio)` | 0 | 0 | 0 | `_` | `.` (0) |
| 18 | `fcccg` | 5 | 63337 | 52226 | `A` | `i` (105) |
| 19 | `f` | 1 | 6 | 5 | `F` | `.` (6) |
| 20 | `eeggec` | 6 | 557753 | 446642 | `A` | `.` (185) |
| 21 | `edci` | 4 | 5439 | 4328 | `E` | `?` (63) |
| 22 | `f` | 1 | 6 | 5 | `F` | `.` (6) |
| 23 | `ffgig` | 5 | 66797 | 55686 | `C` | `.` (237) |
| 24 | `eeea` | 4 | 5551 | 4440 | `M` | `.` (175) |
| 25 | `e` | 1 | 5 | 4 | `E` | `.` (5) |

### 3.2 `faed.split('g')` (total=108, mostrando 30)

| # | Segmento | Len | `a=1..9` (B10) | `a=0..8` (B10) | `A1Z26` (1..26) | `mod 256` char |
|---:|---|---:|---:|---:|---|---|
| 0 | `faed` | 4 | 6154 | 5043 | `R` | `.` (10) |
| 1 | `(vacio)` | 0 | 0 | 0 | `_` | `.` (0) |
| 2 | `eedfcbdabhh` | 11 | 55463241288 | 44352130177 | `Z` | `H` (72) |
| 3 | `(vacio)` | 0 | 0 | 0 | `_` | `.` (0) |
| 4 | `cadcfedd` | 8 | 31436544 | 20325433 | `V` | `.` (0) |
| 5 | `fd` | 2 | 64 | 53 | `L` | `@` (64) |
| 6 | `b` | 1 | 2 | 1 | `B` | `.` (2) |
| 7 | `i` | 1 | 9 | 8 | `I` | `.` (9) |
| 8 | `aaed` | 4 | 1154 | 43 | `J` | `.` (130) |
| 9 | `(vacio)` | 0 | 0 | 0 | `_` | `.` (0) |
| 10 | `iafaec` | 6 | 916153 | 805042 | `Q` | `.` (185) |
| 11 | `h` | 1 | 8 | 7 | `H` | `.` (8) |
| 12 | `(vacio)` | 0 | 0 | 0 | `_` | `.` (0) |
| 13 | `cdaihehahbahi` | 13 | 3419858182189 | 2308747071078 | `G` | `-` (45) |
| 14 | `ceif` | 4 | 3596 | 2485 | `H` | `.` (12) |
| 15 | `bf` | 2 | 26 | 15 | `Z` | `.` (26) |
| 16 | `ef` | 2 | 56 | 45 | `D` | `8` (56) |
| 17 | `aifabifa` | 8 | 19612961 | 8501850 | `Q` | `!` (33) |
| 18 | `ae` | 2 | 15 | 4 | `O` | `.` (15) |
| 19 | `eac` | 3 | 513 | 402 | `S` | `.` (1) |
| 20 | `bbea` | 4 | 2251 | 1140 | `O` | `.` (203) |
| 21 | `f` | 1 | 6 | 5 | `F` | `.` (6) |
| 22 | `(vacio)` | 0 | 0 | 0 | `_` | `.` (0) |
| 23 | `ee` | 2 | 55 | 44 | `C` | `7` (55) |
| 24 | `(vacio)` | 0 | 0 | 0 | `_` | `.` (0) |
| 25 | `afbac` | 5 | 16213 | 5102 | `O` | `U` (85) |
| 26 | `fcdbeiffaafcidah` | 16 | 6342596611639418 | 5231485500528307 | `Z` | `z` (122) |
| 27 | `deef` | 4 | 4556 | 3445 | `F` | `.` (204) |
| 28 | `hhc` | 3 | 883 | 772 | `Y` | `s` (115) |
| 29 | `(vacio)` | 0 | 0 | 0 | `_` | `.` (0) |

*(Completado en 0.02s)*
