# CUERPO WALKTHROUGH `§4`–`§9.8` Y MICROPASO `ASCII 127` (`EXP 641`)

## BLOQUE 1: CUERPO `§4` A `§9.8` DE `WALKTHROUGH_SECCIONES_4_A_9.md`

# WALKTHROUGH SECCIONES 4 A 9 (`hj_docs_WALKTHROUGH.md` L1550–FIN)

**Archivo fuente:** `hj_docs_WALKTHROUGH.md` (2,845 líneas totales)

## 1. ÍNDICE COMPLETO DE ENCABEZADOS (`##`, `###`, `####`)

- **L21:** ## Phase 0 — Genesis Image / "The Seed Is Planted"
- **L35:** ### Where it lives
- **L58:** ### The core insight: the grid is binary
- **L73:** #### Naddiseo's color transcription (with `b`=blue, `y`=yellow placeholders kept un-resolved at first)
- **L94:** #### The plain 0/1 grid (puzzlehunt transcription, b/y already resolved)
- **L115:** ### Reading order: a counter-clockwise inward spiral
- **L125:** #### Reproduction code (Naddiseo)
- **L184:** ### Decoding the bytes to ASCII
- **L218:** #### Byte-by-byte ASCII table (puzzlehunt)
- **L247:** ### Result
- **L259:** ### The row/column sums → `matrixsumlist`
- **L274:** ### The blue/yellow cells
- **L280:** ### The rabbit & the QR code
- **L293:** ### The official "Roses are White" hint (retrospective, points back at this phase)
- **L311:** ### Summary of canonical Phase 0 values
- **L325:** ### From-zero concepts introduced in this phase
- **L334:** ## Phase 1 — "The Warning"
- **L352:** ### 1.1 Where you are
- **L362:** ### 1.2 The hidden POST form
- **L379:** ### 1.3 The scrambled images → the song "The Warning" by Logic
- **L402:** ### 1.4 The lyrics — finding the URL and the password
- **L453:** ### 1.5 Brute-checking variations (reproduction code)
- **L565:** ### 1.6 The redirect → entry to Phase 2
- **L582:** ### 1.7 What this phase teaches
- **L609:** ## Phase 2 — Mr. Robot (the 7-part password)
- **L635:** ### 2.1 Part 1 — `causality` (decrypting the first blob)
- **L721:** ### 2.2 The decrypted riddle (Phase 2.1)
- **L753:** ### 2.3 Parts 2, 3, 4 — `Safenet` / `Luna` / `HSM`
- **L773:** ### 2.4 The equation `# X 2 S H 4 Y 0 Q B 15 #`
- **L786:** #### S — Klingon numbers (Star Trek)
- **L805:** #### B — Intel i5 serial
- **L824:** #### Q — Elliot's fish (QWERTY)
- **L841:** #### H — Hitchhiker's Guide (42)
- **L853:** #### Putting it together — reverse to coordinates
- **L891:** ### 2.5 Part 5 — `11110`
- **L945:** ### 2.6 Part 6 — the genesis-block hex
- **L975:** ### 2.7 Part 7 — the chess FEN
- **L1001:** ### 2.8 The casing/spacing legend (the `/(aaa…)` clues)
- **L1040:** ### 2.9 The seven parts → Phase 3 key
- **L1082:** ## Phase 3 — "Free Will"
- **L1098:** ### 3.0 — Decrypt `phase3.txt`
- **L1126:** #### Reading the formatting hints
- **L1143:** ### 3.1 — Riddle 1: "the thinker behind free will" → `jacquefresco`
- **L1161:** ### 3.2 — Riddle 2: Cheshire Cat / "just one second" → `giveitjustonesecond`
- **L1173:** ### 3.3 — Riddle 3: physics definition → `heisenbergsuncertaintyprinciple`
- **L1185:** ### 3.4 — Concatenate → SHA-256 → the Phase 3.2 key
- **L1275:** ## Phase 3.2 — The Architect (EBCDIC → Beaufort → VIC)
- **L1305:** ### 3.2.0 — The decrypted blob, as you first see it
- **L1334:** ### 3.2.1 — Filling the two `...` blanks (the Matrix clues)
- **L1359:** ### 3.2.2 — The mojibake block: EBCDIC cp1141 → Beaufort
- **L1361:** #### Step A — Find the right text encoding (the "one for one, four for one" hint)
- **L1391:** #### Step B — Beaufort cipher, key `THEMATRIXHASYOU`
- **L1411:** #### The full Architect speech (word-split, readable)
- **L1440:** ### 3.2.3 — The digit string: the VIC straddling-checkerboard cipher
- **L1503:** ### 3.2.4 — The trailing AES blob (`p32_trailing`) — OPEN / UNSOLVED
- **L1522:** ### 3.2.5 — Summary of canonical values (Phase 3.2)
- **L1550:** ## Decentraland — Entry to SalPhaseIon
- **L1572:** ### 7.1 The 2020-02-20 Decentraland hint
- **L1586:** ### 7.2 Finding the audio in Decentraland (manual / in-world method)
- **L1609:** ### 7.3 Downloading the audio (Decentraland Content API method)
- **L1639:** ### 7.4 Decoding the audio — stereo phase-inversion + spectrogram
- **L1723:** ### 7.5 The 2021-05-06 instruction — "hash the text on the image"
- **L1763:** ### 7.6 What this unlocks
- **L1778:** ## SalPhaseIon (the soup) & Cosmic Duality — the open endgame
- **L1806:** ### 9.1 The soup — full structure
- **L1844:** ### 9.2 The a/b binary chunks → `matrixsumlist` and `enter`
- **L1902:** ### 9.3 The a–i/o field chunks → `lastwordsbeforearchichoice` and `thispassword`
- **L1944:** ### 9.4 The UNDECODED `dbbi` (91) and `faed` (570) blocks
- **L1973:** ### 9.5 The `salph_inner` AES blob
- **L1991:** ### 9.6 `shabef` = SHA-256, and "four first hint is your last command"
- **L2015:** ### 9.7 Cosmic Duality — the endgame (OPEN — unsolved)
- **L2073:** ### 9.8 Open frontier — honest status & the most promising loose ends
- **L2104:** ## Appendix — Creator Hint Timeline (2019–2026)
- **L2120:** ### Timeline at a glance
- **L2186:** ### 2019 — Launch year: Phases 1–3 fall fast, and the infamous typo
- **L2190:** ### 2019-04-20 — First code cracked; "the puzzle has multiple stages"
- **L2198:** ### 2019-04-22 — The stage-1 SHA-256 hash (= SHA-256 of the Phase-1 answer)
- **L2206:** ### 2019-04-23 — Ewout cracks the April-1st puzzle first
- **L2210:** ### 2019-05-08 — Phase 3 reached
- **L2214:** ### 2019-05-14 — "We didn't promote this puzzle nor is it unsolvable"
- **L2218:** ### 2019-05-17 — The infamous Phase-III typo: `giveit = givetit`
- **L2228:** ### 2019-05-18 — The 2020 "final tiny hint" promise; no hints after stage 2
- **L2235:** ### 2019-05-26 — "Ok you found a song"
- **L2241:** ### 2019-09-22 — "7 parts" + a piece outside the main puzzle
- **L2248:** ### 2019-12-31 — The final hint will land "start of 2020"
- **L2252:** ### 2020-01-14 — Official Hint: "Roses are Red" poem
- **L2271:** ### 2020-02-20 — Official Hint: Decentraland
- **L2277:** ### 2020-02-22 — "Only -41,-17 matters"; typos hide no clues
- **L2283:** ### 2020-02-25 — "3.2 is a thing"
- **L2289:** ### 2020-04-08 — "Hope is the quintessential human delusion" *(NOT a hint)*
- **L2300:** ### 2020-05-11 — Bitcoin halving + the "2nd door"
- **L2309:** ### 2020-05-20 — "First or zero"
- **L2315:** ### 2020-06-07 — First public mention of SalPhaseIon (Discord)
- **L2324:** ### 2020-08-02 — The "extra door" still unfound
- **L2334:** ### 2020-08-09 — "A private key"
- **L2340:** ### 2020-08-12 — "The hints state the path pretty obvious… yet"
- **L2344:** ### 2020-10-27 — Prize still unclaimed; solver #2 advances
- **L2350:** ### 2020-11-24 — Why the prize halves
- **L2356:** ### 2021-01-21 — "A few might not require the internet anymore"
- **L2365:** ### 2021-02-12 — Community status summary (first SalPhaseIon mention in Telegram)
- **L2380:** ### 2021-03-01 — "You are at the prime part already???" **[ENDGAME]**
- **L2396:** ### 2021-03-01 — Spelling/typos + `fefefe = 104 = 101 010` **[ENDGAME]**
- **L2407:** ### 2021-03-05 — "Infrared"
- **L2413:** ### 2021-03-14 — "Breaking salphation should give the feeling of the phase's name"
- **L2422:** ### 2021-03-27 — The "feeling" of salphation (a psychedelic aside)
- **L2428:** ### 2021-03-31 — "Another door might be found on {1},{4},{21}" **[ENDGAME]**
- **L2434:** ### 2021-04-01 — April Fools' Day *(likely NOT a real hint)*
- **L2447:** ### 2021-04-16 — SalPhaseIon contents leak to Telegram
- **L2502:** ### 2021-05-06 — Official instruction: how to enter SalPhaseIon
- **L2522:** ### 2021-08-11 — "The solver will find a way to 'decrypt' it" **[ENDGAME]**
- **L2528:** ### 2021-12-02 — Official Hint: "There is Another DOOR"
- **L2540:** ### 2021-12-25/26 — Official Christmas Hint: primes + "zeroed out" **[ENDGAME]**
- **L2551:** ### 2021-12-31 — "Neo's passport"
- **L2557:** ### 2022-12-10 — *Cosmic Duality* book photo
- **L2567:** ### 2023-01-09 — "Prime number is very important" **[ENDGAME]**
- **L2574:** ### 2023-01-12 — Semi-official: "Theory of everything is a valid path" **[ENDGAME]**
- **L2583:** ### 2023-01-12 (more) — "Higher than sqrt(-1)" / "an imaginary puzzle would" **[ENDGAME]**
- **L2591:** ### 2023-01-25 — "42" **[ENDGAME]**
- **L2597:** ### 2023-02-23 — Official Hint: binary string
- **L2649:** ### 2023-08-03 — Official Hint: "Are you really looking for just the btc…?"
- **L2667:** ### 2023-08-04 — "Globally supporting my generation" **[ENDGAME]**
- **L2673:** ### 2023-08-06 — Official Hint: "The puzzle talks for me" + "ying yang" **[ENDGAME]**
- **L2708:** ### 2023-08-06 (more) — Endgame mechanics: the private key, the no-halving scenario, internet-to-claim **[ENDGAME]**
- **L2716:** ### 2023-11-24 — "Is internet still required to solve it?" → "Nope" **[ENDGAME]**
- **L2723:** ### 2023-12-26 — "The purple pill"
- **L2729:** ### 2024-01-26 — "Regular Bitcoin Private key" **[ENDGAME]**
- **L2735:** ### 2024-03-26 — "No more puzzle questions"
- **L2741:** ### 2024-04-10 — Halving countdown: "1357 blocks to go"
- **L2748:** ### 2024-04-19 — Second halving + "hold on to Bitcoin"
- **L2764:** ### 2024-11-29 — "One microstep" / ASCII 127 / the last digit of pi **[ENDGAME]**
- **L2772:** ### 2025-04-28 — "Did anyone find yingyang? I don't think so" **[ENDGAME]**
- **L2778:** ### 2025-09-15 — Purple carrots (a colour-theme aside)
- **L2784:** ### 2026-01-01 — New Year's Hint ("a tiny hint")
- **L2805:** ### 2026-03-03 — "No hints, only free will" + Jacque Fresco **[ENDGAME]**
- **L2811:** ### 2026-05-28 — "The puzzle is still valid!"
- **L2817:** ### 2026-07-12 — Live @SoWut session: "close friends have the best chance" **[ENDGAME]**
- **L2827:** ### Endgame hint synthesis (what's still OPEN)

---

## 2. TEXTO ÍNTEGRO DESDE EL FINAL DE §3.2.5 (L1550) HASTA L2845

## Decentraland — Entry to SalPhaseIon

<div class="wt-imo">

- **Input** — The Decentraland plot at coordinates −41,−17 → the audio file `puzzlepiece.mp3`.
- **Method** — Split the stereo track, invert one channel, mix to mono, and view the spectrogram → the word HASHTHETEXT; then take SHA-256 of all the text on the opening puzzle image (including the prize address, no trailing newline).
- **Output** — `89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32` → the secret SalPhaseIon page URL.

</div>

<details class="wt-more"><summary>📖 Full walkthrough — the complete write-up, code, images and sources</summary>

> **Status: SOLVED and reproducible.** This side-quest is the bridge from the main Matrix puzzle chain into the **SalPhaseIon** endgame stage. It combines an official 2020 hint posted inside a virtual world (Decentraland) with the much later 2021 instruction "hash the text on the image." Together they tell you exactly how to compute the secret URL of the next phase.

**Plain English:** The puzzle creator hid a clue in the virtual world **Decentraland**. At a specific plot of virtual land there is a clickable object that plays a sound. The sound hides a word using **audio steganography**: split the stereo channels, phase-invert one of them, mix back to mono, and view the result as a **spectrogram** — the hidden word **`HASHTHETEXT`** appears. That word is an instruction. You then take **all the text printed on the very first puzzle image (including the Bitcoin prize address)**, SHA-256 it, and the resulting hash is the secret page name (`gsmg.io/<hash>`) that opens SalPhaseIon.

This phase was decoded across two official hints:
- **2020-02-20** — the Decentraland screenshot hint (where to go and that there is something to find).
- **2021-05-06** — the creator finally spelled out the instruction "hash the text on the image," confirming what the spectrogram's `HASHTHETEXT` meant.

---

### 7.1 The 2020-02-20 Decentraland hint

On **2020-02-20** the creator (Jrk) posted a second official hint to the Telegram group: a screenshot taken from inside [Decentraland](https://decentraland.org/). The screenshot is from the LAND coordinates **`-41,-17`**, where a large **question mark (`?`)** structure stands.

![Decentraland Telegram hint](assets/walkthrough/hints/decentraland-tg.png)

![2020-02-20 Decentraland hint screenshot](assets/walkthrough/hints/2020-02-20-decentraland.jpg)

> ⚠️ **Coordinate note:** The original Decentraland *hint observation* text in Naddiseo's notebook mentions "the screenshot is taken from the coordinates -41,17," but the correct LAND plot you must navigate to (and the one every later source uses) is **`-41,-17`** (note the minus sign on the second number). Use **`-41,-17`**. The parcel is the official **"GSMG.io Puzzle piece"** plot.

The puzzlehunt README also references an earlier image of this same hint shared on **2020-04-26** (filename `photo_2020-04-26_09-24-30.jpg`), describing the same task: go to the coordinates in the image to obtain an audio file.

---

### 7.2 Finding the audio in Decentraland (manual / in-world method)

Naddiseo's full step-by-step for exploring the world and reaching the object:

1. Go to [decentraland.org](https://decentraland.org/) and click the **"Start Exploring"** button.
2. Choose to explore **on the web** (no download needed).
3. Play **as a guest** (you are just exploring).
4. Wait for the game to load.
5. Set up a character (or accept the default).
6. Create a name.
7. Accept the Terms of Service and privacy policy.
8. Wait for it to load again.
9. Click through the tutorial.
10. Click **"Go to Genesis City"** to load at coordinates `0,0`.
11. Press **Enter / Return** to bring up the chat overlay.
12. Type **`/goto -41,-17`** and hit Enter.
13. Walk over to the **bottom of the question mark** structure.
14. **Interact** with the bottom of the question mark — you will hear **hissing / white noise**. That sound is what you need to analyze.

![Interacting with the question mark plays the hidden audio](assets/walkthrough/decentraland-assets/01-show-interactive.png)

---

### 7.3 Downloading the audio (Decentraland Content API method)

You do not have to record the in-world sound — Decentraland exposes the actual asset file through its JavaScript CLI and Content API.

1. Install the Decentraland CLI: `npm i decentraland`
2. Query the parcel: `dcl status -41,-17` — this returns information about the square, including the assets deployed there.

![dcl status -41,-17 reveals the deployed assets](assets/walkthrough/decentraland-assets/02-dcl-info.png)

3. Among the deployed files is **`puzzlepiece.mp3`**, with content id **`QmeRy5MjmEZ2W6J3DwhQfht5HKBKXBFpoGzSkzmjeGKiDK`**.
4. Download it via the [Content API](https://docs.decentraland.org/contributor/content/practice/cli/). The full URL is the content endpoint plus the content id:

```
https://peer.decentraland.org/content/contents/QmeRy5MjmEZ2W6J3DwhQfht5HKBKXBFpoGzSkzmjeGKiDK
```

5. Download with curl:

```bash
curl https://peer.decentraland.org/content/contents/QmeRy5MjmEZ2W6J3DwhQfht5HKBKXBFpoGzSkzmjeGKiDK > puzzlepiece.mp3
```

The audio file (preserved in this repo as `assets/walkthrough/decentraland-assets/puzzlepiece.mp3`):

<audio controls src='assets/walkthrough/decentraland-assets/puzzlepiece.mp3'></audio>

> ⚠️ **Filename note:** The Decentraland asset is `puzzlepiece.mp3` (per Naddiseo's CLI-based method). The audited reference (`VERIFIED-SOLUTIONS.md`) refers to the in-world clip as `audio_source.wav`. These are two names for the same hidden-audio clue; the technique below applies identically to whichever copy you obtain.

---

### 7.4 Decoding the audio — stereo phase-inversion + spectrogram

This is a classic [audio steganography](https://en.wikipedia.org/wiki/Steganography#Hiding_an_image_within_a_soundfile) technique: hide content in the spectrogram of one channel, phase-inverted relative to the other, so that it only becomes visible after a specific channel operation.

**The recipe (works in Audacity or any audio editor, or in code):**

1. The clip is **stereo** — it has a **Left** and a **Right** channel.
2. **Split** the stereo track into its two mono channels.
3. **Invert (phase-flip)** one of the channels.
4. **Mix the two channels back down to mono.** Everything identical between the channels cancels out; only the hidden difference survives.
5. View the resulting mono signal as a **spectrogram** (a picture of frequency vs. time).
6. In the **low/mid band (roughly 2–8 kHz)** you will see the hidden word: **`HASHTHETEXT`**.
   ⚠️ Measured on the actual file: the signal-bearing range of the phase-inverted (L−R) channel is **0–7.97 kHz**, and above
   10 kHz it is ~12 dB *quieter* — effectively empty. Earlier text here said "high frequencies", which sends you to the wrong band.

**Reproduction in Python** (Naddiseo's notebook). First, load the file and confirm it has two channels:

```python
import soundfile as sf

data, samplerate = sf.read('./decentraland-assets/puzzlepiece.mp3')
data
```

Separate the two channels (Left = channel 0, Right = channel 1):

```python
left = data[..., 0]
right = data[..., 1]
left, right
```

Invert one channel, mix back to mono, and plot the spectrogram:

```python
import numpy as np
import matplotlib.pyplot as plt
import warnings
warnings.filterwarnings('ignore')

def invert_data(s):
    return np.array([
        (-1**i)*x for i, x in enumerate(s)
    ])

# Invert one channel
new_right = invert_data(right)
# and sum back up to mono
new_data = left + new_right

# Plot the spectrogram
plt.figure(figsize=(15, 5))
plt.specgram(new_data, Fs=samplerate)
plt.colorbar()
plt.show()
```

> Note: the exact "invert" operation matters in code. Naddiseo's `invert_data` is one approach. In a GUI editor, simply use the **Invert** effect on one channel and then mix to mono — that is the canonical operation described by every source ("split stereo track, invert one of them, mix them back, mix stereo down to mono, create a spectrogram").

**Reading the spectrogram numerically:** In Naddiseo's spectrogram the hidden content appears as a list of numbers, all between **41 and 58**. That range is exactly the hexadecimal values of the ASCII letters `'A'` (`0x41`) through `'Z'` (`0x5A`):

```python
print(hex(ord('A')), hex(ord('Z')))   # 0x41 0x5a
```

So each number is a hex byte code for an uppercase letter. Reversing that transform:

```python
numbers = ['48','41','53','48','54','48','45','54','45','58','54']

def to_letter(n):
    return chr(int(n, 16))

print(''.join(map(to_letter, numbers)))   # HASHTHETEXT
```

| Decoded hidden word | Status |
|---|---|
| **`HASHTHETEXT`** (from the spectrogram of the phase-inverted mono mix) | ✅ CONFIRMED (multiple sources) |
| Decentraland coordinates `-41,-17` | ✅ CONFIRMED |
| Audio asset `puzzlepiece.mp3` (content id `QmeRy5MjmEZ2W6J3DwhQfht5HKBKXBFpoGzSkzmjeGKiDK`) / referred to elsewhere as `audio_source.wav` | ✅ CONFIRMED |

---

### 7.5 The 2021-05-06 instruction — "hash the text on the image"

`HASHTHETEXT` was cryptic on its own. On **2021-05-06** the creator finally revealed the explicit instructions for entering SalPhaseIon: take **all the text on the initial puzzle image — including the Bitcoin address — and take the SHA-256 hash of the result**. The resulting hash is the URL needed to enter SalPhaseIon.

This also ties back to the earlier **2020-01-14 "Roses are Red" hint**, which said *"Go back to the first puzzle piece without further ado."* The "first puzzle piece" is the original image at `https://gsmg.io/puzzle`, and "hash the text" tells you what to do with it.

**The exact text to hash** is the visible text on the opening image concatenated with the prize address, with **no spaces and no trailing newline**:

```
GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe
```

(That is the on-image text `GSMG.IO 5 BTC PUZZLE CHALLENGE` with separators stripped, followed by the prize address `1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe` — **59 characters** total.)

**Compute the SHA-256** (puzzlehunt README's reproduction):

```python
>>> import hashlib
>>> h = hashlib.sha256()
>>> h.update('GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe'.encode())
>>> h.hexdigest()
'89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32'
```

| Value | Status |
|---|---|
| Entry string (59 chars, no spaces, no trailing newline): `GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe` | ✅ CONFIRMED |
| `sha256(entry string)` = **`89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32`** | ✅ CONFIRMED (independently recomputed) |
| SalPhaseIon URL = `gsmg.io/89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32` | ✅ CONFIRMED |

So the doorway into the SalPhaseIon (and ultimately Cosmic Duality) stage is:

> **`gsmg.io/89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32`** — mirrored at **[gsmg-archive.org → SalPhaseIon](https://gsmg-archive.org/#section-salphaseion)**

> ⚠️ **The "no trailing newline" detail is load-bearing.** Hashing the string *with* a trailing newline produces a completely different (wrong) digest (`8784851d…`). Make sure your tool does not append `\n` (e.g. avoid `echo` without `-n`).
>
> ⚠️ **Live-page caveat:** The gsmg.io site is wound down. The hash→page link is confirmed by two independent community walkthroughs, but cannot be re-fetched live today. The SalPhaseIon page content itself is preserved in the next section.

---

### 7.6 What this unlocks

Visiting that URL loads the **SalPhaseIon / Cosmic Duality** page — a long "soup" of letters and an AES blob that is the entry point to the puzzle's unsolved endgame. See the next section (**SalPhaseIon**) for decoding the four cracked tokens (`matrixsumlist`, `enter`, `lastwordsbeforearchichoice`, `thispassword`) and the two still-open blocks (`dbbi`, `faed`).

**From-zero concepts introduced here:**
- **Decentraland** — a browser-based virtual world; LAND parcels have coordinates like `-41,-17`, and their deployed assets can be fetched via the Content API.
- **Stereo channels & phase inversion** — a stereo clip has Left/Right channels; "inverting" (phase-flipping) one and mixing to mono cancels the common signal and reveals a hidden difference.
- **Spectrogram** — a picture of a sound's frequencies over time; text/images hidden in audio are typically seen here.
- **"Hash the text"** — the recovered instruction `HASHTHETEXT` means: SHA-256 the literal text printed on the first puzzle image (including the address), and use the hex digest as the next page's name.

</details>


---

## SalPhaseIon (the soup) & Cosmic Duality — the open endgame

<div class="wt-imo">

- **Input** — The SalPhaseIon "soup" (a long run of letters a–i/o split by `z`) and the final Cosmic Duality AES blob.
- **Method** — Split on `z`; the a/b chunks → 8-bit-ASCII binary (`matrixsumlist`, `enter`); the a–i/o chunks → base-9 → hex → ASCII (`lastwordsbeforearchichoice`, `thispassword`). Two chunks — `dbbi` (91 symbols) and `faed` (570) — refuse to decode. The cosmic key is meant to be built from `yellowblueprimes · matrixsumlist · lastwordsbeforearchichoice · yinyang`.
- **Output** — OPEN / UNSOLVED. `dbbi`/`faed` are undecoded; `yellowblueprimes`, `yinyang`, and the combine operation are unknown; the cosmic blob has never been decrypted. The 5 BTC is unclaimed.

</div>

<details class="wt-more"><summary>📖 Full walkthrough — the complete write-up, code, images and sources</summary>

> **Status at a glance:** SalPhaseIon is **partially solved** — four tokens are cleanly decoded and reproduce exactly. Two blocks of the soup (`dbbi` and `faed`) and the embedded `salph_inner` AES blob are **UNDECODED**. **Cosmic Duality is genuinely OPEN — unsolved.** No one has ever produced a Bitcoin private key that moves the prize coins. Everything below distinguishes ✅ SOLVED/reproduced from ⚠️ HYPOTHESIS/community-guess from ❌ UNSOLVED.

![SalPhaseIon / Cosmic Duality](assets/walkthrough/salphaseion-assets/SalPhaselonCosmicDuality.png)

After the Decentraland step (§7) revealed the command `HASHTHETEXT`, you take **all the text on the opening puzzle image including the prize address**, with no spaces — `GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe` (59 chars, **no trailing newline**) — and SHA-256 it:

```python
>>> import hashlib
>>> hashlib.sha256('GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe'.encode()).hexdigest()
'89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32'
```

That hash is the secret page name: **`gsmg.io/89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32`** — the **SalPhaseIon** page (which also hosts the **Cosmic Duality** endgame). ✅ CONFIRMED (recomputed; the no-newline detail is load-bearing — adding a newline gives a different hash). The instructions to reach this page were only publicly revealed on **2021-05-06** ("hash the text on the image").

---

### 9.1 The soup — full structure

The SalPhaseIon page is one long "soup" of single letters separated by spaces, drawn from a tiny alphabet (mostly `a`–`i`, with `o` and `z` appearing later, plus two embedded base64 blobs and some plain English). Here is the **complete raw soup verbatim**:

```
d b b i b f b h c c b e g b i h a b e b e i h b e g g e g e b e b b g e h h e b h h f b a b f d h b e f f c d b b f c c c g b f b e e g g e c b e d c i b f b f f g i g b e e e a b e a b b a b b a b a b b a a a a b a b b b a b a a a b b b a a b a a b b a b a a b a b b b b a a a a b b b a a b b a b b b a b a b a b b a b b a b a b b a b b a a a b b a b a a b a b b b a a b b a b b b a b a a f a e d g g e e d f c b d a b h h g g c a d c f e d d g f d g b g i g a a e d g g i a f a e c g h g g c d a i h e h a h b a h i g c e i f g b f g e f g a i f a b i f a g a e g e a c g b b e a g f g g e e g g a f b a c g f c d b e i f f a a f c i d a h g d e e f g h h c g g a e g d e b h h e g e g h c e g a d f b d i a g e f c i c g g i f d c g a a g g f b i g a i c f b h e c a e c b c e i a i c e b g b g i e c d e g g f g e g a e d g g f i i c i i i f i f h g g c g f g d c d g g e f c b e e i g e f i b g i b g g g h h f b c g i f d e h e d f d a g i c d b h i c g a i e d a e h a h g h h c i h d g h f h b i i c e c b i i c h i h i i i g i d d g e h h d f d c h c b a f g f b h a h e a g e g e c a f e h g c f g g g g c a g f h h g h b a i h i d i e h h f d e g g d g c i h g g g g g h a d a h i g i g b g e c g e d f c d g g a c c d e h i i c i g f b f f h g g a e i d b b e i b b e i i f d g f d h i e e e i e e e c i f d g d a h d i g g f h e g f i a f f i g g b c b c e h c e a b f b e d b i i b f b f d e d e e h g i g f a a i g g a g b e i i c h i e d i f b e h g b c c a h h b i i b i b b i b d c b a h a i d h f a h i i h i c z a g d a f a o a h e i e c g g c h g i c b b h c g b e h c f c o a b i c f d h h c d b b c a g b d a i o b b g b e a d e d d e z c f o b f d h g d o b d g o o i i g d o c d a o o f i d h z s h a b e f o u r f i r s t h i n t i s y o u r l a s t c o m m a n d U 2 F s d G V k X 1 8 6 t Y U 0 h V J B X X U n B U O 7 C 0 + X 4 K U W n W k C v o Z S x b R D 3 w N s G W V H e f v d r d 9 z a b b a a b a b a b b a b b b a a b b b a b a a a b b a a b a b a b b b a a b a Q v X 0 t 8 v 3 j P B 4 o k p s p x e b R i 6 s E 1 B M l 5 H I 8 R k u + K e j U q T v d W O X 6 n Q j S p e p X w G u N / j J s h a b e f a n s t o o
```

**First observations:**
- There are spaces between every character.
- There is plain English buried in it: `our first hint is your last command` (and the leading `four` resolves an `our`/`four` ambiguity — see §9.6).
- There are two base64 chunks that look like the `U2Fsd…` AES envelopes from earlier phases.
- There are runs of only `a` and `b` (binary).
- The letter **`z`** acts as a **separator** between sections.
- The token **`shabef`** appears **twice**, bracketing the AES region.

**The decomposition (read in soup order):**

```
[dbbi … (91 symbols)]                       ← UNDECODED block, a–i alphabet
[binary1: a/b]  → "matrixsumlist"            ← ✅ 104 bits
[faed … (570 symbols)]                       ← UNDECODED block, a–i alphabet
z
[agda …]        → "lastwordsbeforearchichoice"  ← ✅ a–i/o field-decode
z
[cfob …]        → "thispassword"                ← ✅ a–i/o field-decode
z
"shabef"  "our first hint is your last command"
[salph_inner AES blob — 128 base64 chars, interrupted by the nested `enter` binary; the `z`
 immediately before `enter` is the blob's own 64th base64 character, NOT a separator]  ← UNDECODED 80-byte blob
   …with [binary2: a/b] → "enter"  embedded inside it   ← ✅ 40 bits
"shabef"  "anstoo"
```

So the soup contains **four decoded tokens** (`matrixsumlist`, `enter`, `lastwordsbeforearchichoice`, `thispassword`), **one undecoded AES blob** (`salph_inner`), the **two undecoded a–i blocks** (`dbbi`, `faed`), and the framing text.

---

### 9.2 The a/b binary chunks → `matrixsumlist` and `enter`

Two runs use only `a` and `b`. Set **a = 0, b = 1**, concatenate, split into 8-bit bytes, and read as ASCII.

**Binary chunk 1** (104 bits → 13 chars → `matrixsumlist`):

```
a b b a b b a b a b b a a a a b a b b b a b a a a b b b a a b a a b b a b a a b a b b b b a a a a b b b a a b b a b b b a b a b a b b a b b a b a b b a b b a a a b b a b a a b a b b b a a b b a b b b a b a a
```

```python
s = 'abbabbababbaaaababbbabaaabbbaabaabbabaababbbbaaaabbbaabbabbbabababbabbababbabbaaabbabaababbbaabbabbbabaa'  # a→0, b→1  (104 bits)
s = s.replace('a','0').replace('b','1')
parts = [s[i:i+8] for i in range(0, len(s), 8)]
digits = [int(p, 2) for p in parts]
''.join(map(chr, digits))   # → 'matrixsumlist'
```

→ **`matrixsumlist`** ✅ CONFIRMED. (CyberChef: `Remove whitespace` → `Substitute('ab','01')` → `From Binary('Space',8)`.) This token is a **label** for the genesis-image row/column sums from Phase 0 — rows `[6,10,8,7,6,6,5,4,9,9,7,8,7,9]` → `610876654997879`, cols `[8,10,8,10,8,7,3,6,7,5,9,6,6,8]` → `8108108736759668`. It is **cosmic ingredient #2** (see §9.7). ⚠️ Note: the exact byte-form that feeds the final SHA-256 is ambiguous (the value `10` makes `610876…` parse two ways: naïve concat vs. zero-padded two-digit vs. base-14/15 vs. interleaved). This ambiguity alone could break an otherwise-correct cosmic recipe.

> **⚠️ An alternate reading of "matrix sum list" (community) — verified deterministic, but a documented dead-end.**
> The name *matrix sum list* need not sum the **binary** grid. A community solver proposed summing the grid as **four colours** instead:
> read the 14×14 as Blue/White/Black/Yellow, weight them by the **first four primes** (`B=2, W=3, K=5, Y=7`), **delete the FEFEFE
> anchor's row and column** (cell `[7,4]`, 0-indexed → a 13×13 grid), then sum each remaining row and column and read the sums **as ASCII**:
>
> - row sums `52 53 50 51 52 57 48 49 56 57 52 52 49` → `"4523490189441"`
> - column sums `53 51 44 56 47 53 52 50 57 53 55 51 56` → `"53,8/54295738"`
> - joined → **`452349018944153,8/54295738`**, which reads as **`45.2349018944153, 8.54295738`** = `45°14'05.7"N 8°32'34.7"E` —
>   **Caresana, Italy** (in the Sesia river, on the Lombardy/Piedmont border, between Milan and Turin).
>
> This reproduces **byte-exact** from the pixel-perfect grid — it is a real, deterministic construction. But it is almost certainly an
> **alternate path, not the intended one**, for two reasons: (1) it needs the prime set `{2,3,5,7}`, whereas the *grid-native* prime set —
> the spiral positions of the coloured cells, which are all A007522 members (`7,23,31,47,…`) — is the better-grounded reading.
> ⚠️ **Provenance note:** A007522 is a **derivation of ours from the grid**, *not* a creator statement — the creator never mentions
> "A007522" or "≡7 mod 8" anywhere in the 57k-message corpus. What he did repeatedly stress is "the prime part" and `fefefe = 101 010`
> (which maps the small primes to 0). Treat both prime sets as candidate readings, neither creator-confirmed.
> With A007522, the 13-cell sums are ~260, far outside the ASCII
> range, so no readable string appears. (2) With such small primes the sums *all* land in the ASCII `44–57` band (`,`–`9`), so a
> digit-and-punctuation string is nearly guaranteed and reading it as lat/long is interpretive. And it leads nowhere testable: the string,
> every coordinate form, and the value used as an alternate `matrixsumlist` in the cosmic combine all fail to open any blob (1548 KAT-gated
> decrypts, 0 hits), and the coordinate's brainwallet addresses are all empty on-chain — consistent with the solver's own note that these
> leads "haven't yielded anything useful." Recorded so the alternate path and its verified dead-end are on the map.

**Binary chunk 2** (40 bits → 5 chars → `enter`), embedded **inside** the `salph_inner` blob's base64:

```
a b b a a b a b a b b a b b b a a b b b a b a a a b b a a b a b a b b b a a b a
```

```python
s = 'abbaabababbabbbaabbbabaaabbaabababbbaaba'  # same method, a→0,b→1  (40 bits)
# → 'enter'
```

→ **`enter`** ✅ CONFIRMED. This token is **not** a cosmic ingredient. It may be a literal UI command ("enter the password"), tied to `thispassword` and "our first hint is your last command"; its position **splitting** the inner blob's base64 may also be a delimiter/byte-offset marker. `[UNUSED / unexploited]`.

---

### 9.3 The a–i/o field chunks → `lastwordsbeforearchichoice` and `thispassword`

The chunks separated by `z` (named `agda` and `cfob` after their first letters) use the alphabet `a`–`i` **plus `o`**. That is 10 symbols. Since the binary chunks proved **a = 1**, and `i` is the 9th letter (i = 9), the introduced `o` must be **0**. So:

```
a→1 b→2 c→3 d→4 e→5 f→6 g→7 h→8 i→9 o→0
```

Map the letters to digits to form one large decimal number, convert that number to **hex**, then read the hex pairs as ASCII (the same int→hex→ASCII trick seen in the Decentraland step).

**Chunk `agda`:**
```
a g d a f a o a h e i e c g g c h g i c b b h c g b e h c f c o a b i c f d h h c d b b c a g b d a i o b b g b e a d e d d e
```
→ digits `174161018595377387932283725836301293648834223172419022725145445`

```python
import binascii
s = 'agdafaoaheiecggchgicbbhcgbehcfcoabicfdhhcdbbcagbdaiobbgbeadedde'
t = s.translate(str.maketrans('abcdefghio','1234567890'))
h = hex(int(t))[2:]
binascii.a2b_hex(h).decode()   # → 'lastwordsbeforearchichoice'
```

→ **`lastwordsbeforearchichoice`** ✅ CONFIRMED. This is **cosmic ingredient #3**. ⚠️ The *name* implies a *value* never substituted — the actual final speech lines before the Architect's choice ("…CIAO BELLA O" / "RETURN TO THE SOURCE CODES… PRIME BASICS"). Whether the recipe wants the literal word or that speech span is unresolved.

**Chunk `cfob`:**
```
c f o b f d h g d o b d g o o i i g d o c d a o o f i d h
```
→ digits `36026487402470099740341006948`

```python
s = 'cfobfdhgdobdgooiigdocdaoofidh'
t = s.translate(str.maketrans('abcdefghio','1234567890'))
binascii.a2b_hex(hex(int(t))[2:]).decode()   # → 'thispassword'
```

→ **`thispassword`** ✅ CONFIRMED. This is **not** a cosmic ingredient. Self-referentially, "this password" may be the key to the adjacent `salph_inner` blob (or cosmic). `[UNUSED]` — never tested in combination with `enter` / "our first hint is your last command".

---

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

---

### BLOQUE 2: MICROPASO `2024-11-29` (`DEL` 1 CARÁCTER / `\x7f` / `'0'` + ÚLTIMO NÚMERO DE PI)

  [PASS] ct_phase2.txt: ASCII_TEXT racha=648
  [PASS] ct_phase32.txt: ASCII_TEXT racha=447
- **Semillas base:** `22` | **Claves únicas (`raw` + `sha256_hex`):** `6,225`
- **Evaluaciones totales (4 candados × 2 KDFs):** `49,800`
- **Paddings PKCS#7 válidos:** `213` (esperado por azar `~194.5`)
- **Hits del Oráculo (`>=24` ASCII / EBCDIC / secp256k1 / baja entropía):** **0**

---

### BLOQUE 3: `ASCII 127` (`0x7f`) COMO MÁSCARA DE 7 BITS

**a) `byte ^ 0x7f` y `(127 - byte)` sobre los tokens conocidos:**

| Token | Original | `byte ^ 0x7f` (ASCII) | `127 - byte` (ASCII) |
|---|---|---|---|
| `abba1` | `matrixsumlist` | `.............` (`121e0b0d16070c0a1213160c0b`) | `.............` (`121e0b0d16070c0a1213160c0b`) |
| `abba2` | `enter` | `.....` (`1a110b1a0d`) | `.....` (`1a110b1a0d`) |
| `agda` | `lastwordsbeforearchichoice` | `..........................` (`131e0c0b08100d1b0c1d1a19100d1a1e0d1c17161c1710161c1a`) | `..........................` (`131e0c0b08100d1b0c1d1a19100d1a1e0d1c17161c1710161c1a`) |
| `cfob` | `thispassword` | `............` (`0b17160c0f1e0c0c08100d1b`) | `............` (`0b17160c0f1e0c0c08100d1b`) |
| `P32_EBCDIC[:64]` | `cec82ccef8255fc1f8f8c725cdcf2fc7c83a5ff6f8c3d1f8...` | `17S1.Z >..8Z20P87E ..<..23@8P.72SEE7:.S<0.2.P7@0.AZ>=760<<1:PPP3` | `17S1.Z >..8Z20P87E ..<..23@8P.72SEE7:.S<0.2.P7@0.AZ>=760<<1:PPP3` |

**b) `dbbi` (`91 = 13 × 7` bits → 13 caracteres ASCII 7-bit):**

| Partición binaria (`1` = ...) | Orden | 13 chars 7-bit (MSB) | `XOR 127` (`0x7f`) | 13 chars 7-bit (LSB) |
|---|---|---|---|---|
| `b -> 1` | filas | `5.....(AA ! B` | `Jvuoi{W>>_^_=` | `VH(.4..AA.B.!` |
| `b -> 1` | cols | `)@@.|.{...l..` | `V??{...o...|{` | `J.....o....`.` |
| `e -> 1` | filas | `....(H. ....9` | `.{zvW7._.fo.F` | `..PH.....L..N` |
| `e -> 1` | cols | `.....0.#...h.` | `}m.o}O.\~n..n` | ` $.. ..b@D..D` |
| `b/e -> 1` | filas | `5...>L(aA91 {` | `JrpfA3W.>FN_.` | `VXxL>..CANF.o` |
| `b/e -> 1` | cols | `+R@.~0{3..lk.` | `T-?k.O.L~n..j` | `j%..?.of@D.kT` |
| `primos {b,c,e,g} -> 1` | filas | `5?...L(e_?u%{` | `J@p`.3W. @.Z.` | `V~x|...S}~WRo` |
| `primos {b,c,e,g} -> 1` | cols | `;VR.~3.7UWlku` | `D)-h.L.H*(...` | `n5%t?f.vUu.kW` |
| `paridad (1..9)%2` | filas | `.6UOiH.$..V.=` | `wI*0.7o[a`)xB` | `.6UyK...<|5p^` |
| `paridad (1..9)%2` | cols | `.6.s.;.'uW.hq` | `mIm.|D{X.(|..` | `$6$g`n.rWu`.G` |

*(Completado en 64.30s)*
