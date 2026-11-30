# WALKTHROUGH TRAMOS RESTANTES (`L1–L750` Y `L1082–L1275`)

## TRAMO 1: `L1–L750` (Fase 0, Fase 1 e inicio de Fase 2)

# GSMG.io 5 BTC Puzzle — The Complete Walkthrough

🔗 **gsmg.io is permanently offline — every original page is preserved at the community archive [gsmg-archive.org](https://gsmg-archive.org/):** [genesis image](https://gsmg-archive.org/#section-base-image) · [Phase 1](https://gsmg-archive.org/#section-phase1) · [Phase 2 & 3](https://gsmg-archive.org/#section-phase23) · [Phase 3.2](https://gsmg-archive.org/#section-phase32) · [SalPhaseIon & Cosmic](https://gsmg-archive.org/#section-salphaseion). Every "open the page" link below points there.

> **The authoritative, source-merged walkthrough of the unsolved GSMG.io 5 BTC cryptographic puzzle.**
> Every phase, every value, every image, and the open endgame — merged from all public sources
> (the [puzzlehunt](https://github.com/puzzlehunt/gsmgio-5btc-puzzle) and
> [Naddiseo](https://github.com/Naddiseo/gsmgio-5btc-puzzle) repositories, the creator's hint posts, and
> on-chain data), de-duplicated, cross-checked, and reproduced against the real artifacts. Where two
> sources disagree, the discrepancy is noted. Nothing is truncated.
>
> **Solve status:** solved and fully reproducible **through Phase 3.2** (plus four decoded SalPhaseIon
> tokens). The endgame — the `dbbi` & `faed` blocks and the **Cosmic Duality** decryption — is **genuinely
> OPEN**. The prize wallet `1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe` has never been swept. No "solution" posted
> anywhere has moved the coins. *No guessing — verified findings only, all negatives documented.*

---

---

## Phase 0 — Genesis Image / "The Seed Is Planted"

<div class="wt-imo">

- **Input** — The 14×14 colored genesis grid (`puzzle.png`), 196 tiles.
- **Method** — Read each tile as a bit (black/blue = 1, white/yellow = 0) in a counter-clockwise inward spiral; group the 196 bits into 8-bit bytes; decode as ASCII.
- **Output** — `gsmg.io/theseedisplanted` (the Phase 1 URL). Separately, the per-row and per-column 1-counts give the deferred `matrixsumlist` token.

</div>

<details class="wt-more"><summary>📖 Full walkthrough — the complete write-up, code, images and sources</summary>

> **Status: ✅ SOLVED and fully reproducible.** This is the entry door. It contains no private key — it is a pure decode-and-navigate gate that hands you the URL of Phase 1.

### Where it lives

The puzzle was published at **`gsmg.io/puzzle`** (offline — mirrored at **[gsmg-archive.org → the genesis image](https://gsmg-archive.org/#section-base-image)**). The single opening picture (the "genesis image") is a hand-decoded **14×14 grid of coloured squares** — 196 tiles in **five** distinct colours: four bit-colours (black/blue = `1`, white/yellow = `0`) **plus one off-white `#FEFEFE` tile** at row 8, column 5 (1-based) — the **164th** tile of the spiral read (index 163, 0-based) — which reads as `0` here and so does not affect Phase 0, but is the tile the endgame hints call *"the fefefe square"* (see [§ 2023-02-23 — Official Hint: binary string](#2023-02-23-official-hint-binary-string)). It is *not* a scannable QR code; it is a bespoke spiral-decoded grid (do not call it a QR code — that wording is wrong, the actual QR appears elsewhere and decodes separately, see below).

> 🔎 **Recovered from the site's own source (2026-07-26).** The original page's title — never previously documented — was
> **`GSMG MEGANIGMA || 5 BTC`**, and its entire body was a single `<img src="/img/follow_the_white_rabbit.png">`.
> This comes from the **webpack sourcemap** `gsmg.io/js/app.js.map` (Wayback, 2020-07-22; 1,462,288 B), which preserves the
> creator's complete *uncompiled* Vue/Laravel frontend — 229 sources, 207 of them his own (452 KB). Two consequences:
> `/puzzle` is the **only** puzzle route in the whole route table, which **proves** (rather than infers) that the
> `sha256`-shaped URLs were **server-rendered**; and a full sweep of his 452 KB of source finds **zero** 64-hex constants and
> no occurrence of `salphaseion`, `cosmic`, `yinyang`, `prime` or `U2FsdGVkX1` — i.e. **the client side never held a puzzle
> secret**. (Tested as key material anyway: null.)

![The genesis puzzle image](assets/walkthrough/puzzle.png)

The very first official nudge was the now-famous line, paraphrasing *The Matrix*:

> **"Follow the white rabbit."**

This points you at the white rabbit motif and, more practically, at reading the grid.

---

### The core insight: the grid is binary

Each of the 196 tiles is one **bit**. The colour-to-bit mapping is:

| Colour | Bit |
|---|---|
| **white** | `0` |
| **yellow** | `0` |
| **black** | `1` |
| **blue** | `1` |

So black/blue = `1`, white/yellow = `0`. (White and yellow are the two "0" colours; black and blue are the two "1" colours. The yellow/blue distinction is *not* needed to get the URL — it carries a separate numeric payload, described in "The blue/yellow cells" below.)

The key structural observation that unlocks the reading order: **the coloured (non-white) squares are always 8 squares apart when traced counter-clockwise starting at the top-left.** Eight squares = eight bits = one byte. That is the hint that you should read the grid as a stream of 8-bit bytes.

#### Naddiseo's color transcription (with `b`=blue, `y`=yellow placeholders kept un-resolved at first)

Before committing to "blue = 1, yellow = 0", Naddiseo transcribed the grid leaving the ambiguous colours as letters, then resolved them programmatically:

```
00110b0010110y
11b1001110b011
1101110b001001
0110b000011101
0b1000110y0110
100110y010y011
100b1100010y00
b11000000010y0
00011b0111110b
11b111y0110001
1101000y011011
11110010b01100
0b0111010y0110
01b0110110b011
```

#### The plain 0/1 grid (puzzlehunt transcription, b/y already resolved)

```
0 0 1 1 0 1 0 0 1 0 1 1 0 0
1 1 1 1 0 0 1 1 1 0 1 0 1 1
1 1 0 1 1 1 0 1 0 0 1 0 0 1
0 1 1 0 1 0 0 0 0 1 1 1 0 1
0 1 1 0 0 0 1 1 0 0 0 1 1 0
1 0 0 1 1 0 0 0 1 0 0 0 1 1
1 0 0 1 1 1 0 0 0 1 0 0 0 0
1 1 1 0 0 0 0 0 0 0 1 0 0 0
0 0 0 1 1 1 0 1 1 1 1 1 0 1
1 1 1 1 1 1 0 0 1 1 0 0 0 1
1 1 0 1 0 0 0 0 0 1 1 0 1 1
1 1 1 1 0 0 1 0 1 0 1 1 0 0
0 1 0 1 1 1 0 1 0 0 0 1 1 0
0 1 1 0 1 1 0 1 1 0 1 0 1 1
```

---

### Reading order: a counter-clockwise inward spiral

Start at the **upper-left** square and read **counter-clockwise in a spiral**, peeling the grid like an onion anti-clockwise:

1. **DOWN** the left column,
2. **RIGHT** along the bottom row,
3. **UP** the right column,
4. **LEFT** along the top row,
5. then spiral **inward** ring by ring, repeating the same DOWN → BOTTOM → RIGHT → TOP order on each shrinking ring until every tile is consumed.

#### Reproduction code (Naddiseo)

This unwraps the grid into one long bit-string, then chops it into bytes. The four helper functions peel one edge each (`left`, `bottom`, `right`, `top`), and the loop applies them in spiral order:

```python
lines='''00110b0010110y
11b1001110b011
1101110b001001
0110b000011101
0b1000110y0110
100110y010y011
100b1100010y00
b11000000010y0
00011b0111110b
11b111y0110001
1101000y011011
11110010b01100
0b0111010y0110
01b0110110b011'''.split('\n')

def top(arr):
    ''' return the top '''
    return reversed(arr[0]), arr[1:]

def left(arr):
    ''' return the first element of each line'''
    new_lines = []
    out = []
    for line in arr:
        out.append(line[0])
        new_lines.append(line[1:])
    return ''.join(out), new_lines

def bottom(arr):
    '''return the bottom line'''
    return arr[-1], arr[:-1]

def right(arr):
    '''return the last element of each line'''
    new_lines=[]
    out=[]
    for line in arr:
        out.append(line[-1])
        new_lines.append(line[:-1])
    return ''.join(reversed(out)), new_lines

ordering = [left, bottom, right, top]
out =[]
while len(lines):
    for fn in ordering:
        tout,lines = fn(lines)
        out.extend(tout)
out_string=''.join(out)
byte_strings =[out_string[i:i+8] for i in range(0, len(out_string), 8)]
print(byte_strings)
```

---

### Decoding the bytes to ASCII

A telltale sign you have it right: **none of the bytes start with `1`.** That high bit always being `0` is characteristic of 7-bit **ASCII** packed into 8-bit bytes.

Naddiseo's elegant trick for resolving the still-ambiguous blue/yellow values without guessing: assume the bytes are ASCII and check which colour assignment yields a sensible prefix.

```python
import string
# the binary representation of all the printable ascii
ascii_bytes = {c: bin(ord(c))[2:].rjust(8,'0') for c in string.printable}

# for each unknown byte, what printable ascii has a prefix match?
for unknown_byte in byte_strings:
    possible = [(c,binrep) for c,binrep in ascii_bytes.items() if unknown_byte.startswith(binrep[:7])]
    print(f"{unknown_byte}: {possible}")
```

This isn't *quite* enough to pin both colours by itself, but it shows that **if blue `b` = 1**, the first bytes spell `gsmg` (the brand), and **if yellow `y` = 0**, the next bytes continue into `gsmg.io` (the host the image was found on). That confirms the mapping. Apply it:

```python
import binascii

def translate(s):
    return s.replace('b','1').replace('y','0')

def to_ascii(binary_string):
    return int(binary_string, 2).to_bytes(1, 'little').decode()

translated = map(translate, byte_strings)
characters = map(to_ascii, translated)

print(''.join(characters))
```

#### Byte-by-byte ASCII table (puzzlehunt)

```
01100111 (103 g)
01110011 (115 s)
01101101 (109 m)
01100111 (103 g)
00101110 ( 46 .)
01101001 (105 i)
01101111 (111 o)
00101111 ( 47 /)
01110100 (116 t)
01101000 (104 h)
01100101 (101 e)
01110011 (115 s)
01100101 (101 e)
01100101 (101 e)
01100100 (100 d)
01101001 (105 i)
01110011 (115 s)
01110000 (112 p)
01101100 (108 l)
01100001 ( 97 a)
01101110 (110 n)
01110100 (116 t)
01100101 (101 e)
01100100 (100 d)
```

### Result

The 196 bits decode to **24 ASCII characters** (plus a 4-bit zero pad at the end):

> **`gsmg.io/theseedisplanted`**

Visit it — originally **`gsmg.io/theseedisplanted`**, now mirrored at **[gsmg-archive.org → Phase 1](https://gsmg-archive.org/#section-phase1)** — that page begins **Phase 1 ("The Warning")**.

![Phase 1 source view](assets/walkthrough/phase1-assets/phase1-source.png)

---

### The row/column sums → `matrixsumlist`

There is a **second, independent payload** hidden in the same grid: the per-row and per-column counts of `1`-cells. These are reproduced below and verified. ✅ CONFIRMED (recomputed).

| Reading | Concatenated value | Per-line counts |
|---|---|---|
| **Row sums** | `610876654997879` | 6, 10, 8, 7, 6, 6, 5, 4, 9, 9, 7, 8, 7, 9 |
| **Column sums** | `8108108736759668` | 8, 10, 8, 10, 8, 7, 3, 6, 7, 5, 9, 6, 6, 8 |

Consistency check: both sums total **101** `1`-cells across the grid (the total number of "on" bits), which is the same regardless of whether you sum by row or by column.

> ⚠️ **Important caveat:** the row/column sums are **real and reproduce exactly, but they are NOT part of getting the Phase 1 URL.** They are a *separate, later-use* artifact called **`matrixsumlist`** — a token that resurfaces much later in the **SalPhaseIon** stage and in the final **Cosmic Duality** master hint. Presenting the sums as a Phase 0 decoding step would be misleading: they are a deferred payload you only need at the endgame. Note the value `matrixsumlist` is later confirmed independently when an `abba`-encoded binary block in SalPhaseIon decodes to exactly that word.

---

### The blue/yellow cells

The two "extra" colours (beyond plain black/white) are **blue** and **yellow**. For decoding the URL they behave identically to black and white respectively (blue = 1, yellow = 0). But their *presence as distinct colours* is itself a clue, made explicit by a later official hint (see below): **"Yellow has a number and so does Blue."** This points at the numeric row/column-sum reading — i.e., the blue and yellow tiles are flagging that the grid carries a *numeric* (`matrixsumlist`) payload in addition to the ASCII URL, and that you should "go back to the first puzzle piece" and read those numbers.

---

### The rabbit & the QR code

- **The rabbit:** the white-rabbit imagery ties the whole puzzle to *The Matrix* / *Alice in Wonderland* "follow the white rabbit / down the rabbit hole" motif that recurs throughout (the later "rabbits nest may contain a whole lot more" hint, the Cheshire-cat riddle in Phase 3, etc.).
- **The QR code:** the genesis image carries a **QR code** that, when scanned, resolves to the prize wallet on a block explorer:

  > **`https://www.blockchain.com/btc/address/1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe`**

  The prize address is **`1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe`** (a legacy P2PKH "1…" Bitcoin address). This is where the bounty sits. ✅ CONFIRMED on-chain.

  > **Note on the prize:** originally **5 BTC (2019)**. The creators halve the prize on each Bitcoin halving: **5 → 2.5 BTC (after 11 May 2020) → 1.25 BTC (after ~19 Apr 2024)**. As of this writing the prize address holds **~1.25634510 BTC**; the peeled-off 3.75 BTC sits unspent in split-off address `17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa`. The address is **unclaimed by any solver — never swept** (the outflows are the creators' scheduled halving moves, not a solve). Do **not** describe it as "unspent": that is literally false (6 spent outputs, ~7.5 BTC sent over its life). ⚠️ Older write-ups (and the puzzlehunt README, line 18) still cite "2.5 BTC" — that figure is stale; the current value is 1.25 BTC after the second halving.

---

### The official "Roses are White" hint (retrospective, points back at this phase)

On **2020-01-14** (⚠️ the hint text is corroborated; the exact date is not independently verified) the creator posted, via the Telegram group, a poem that explicitly tells solvers to revisit the genesis image and read its *numeric* (yellow/blue) payload:

> ```
> Roses are White but often Red.
> Yellow has a number and so does Blue.
> Go back to the first puzzle piece without further ado.
>
> It might have shown you only one door, beware that the rabbits nest may contain a whole lot more.
>
> Hush hush.
> ```

This is official confirmation that (a) the genesis grid holds more than one door's worth of information, and (b) the yellow and blue tiles carry a **numeric** payload. What that number *is* remains open: two competing readings exist — the row/column 1-counts (`matrixsumlist`, ⚠️ inferred, see the note above) and the endgame token `yellowblueprimes` (⚠️/❌ still undecoded — the same sentence is read as its recipe in the endgame section). Note the row/column sums count black+blue tiles only, so on their face they are not "a number for Yellow". No one publicly managed to fully exploit the hint at the time it was posted.

---

### Summary of canonical Phase 0 values

| Value | Status |
|---|---|
| Colour→bit mapping: white/yellow = `0`, black/blue = `1` | ✅ CONFIRMED |
| Reading order: counter-clockwise inward spiral from top-left, 8 bits/byte | ✅ CONFIRMED (independently re-implemented) |
| Decoded URL **`gsmg.io/theseedisplanted`** (24 chars + 4-bit zero pad) | ✅ CONFIRMED (reproduced) |
| Row-sums concatenated: **`610876654997879`** | ✅ CONFIRMED (reproduced) |
| Column-sums concatenated: **`8108108736759668`** | ✅ CONFIRMED (reproduced) |
| Total `1`-cells = **101** (both sums agree — consistency check) | ✅ CONFIRMED |
| These sums feed the later token **`matrixsumlist`** | ✅ CONFIRMED |
| QR code → prize address `1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe` | ✅ CONFIRMED (on-chain) |
| Grid is a bespoke spiral-decoded matrix, **not** a scannable QR (the QR is a separate element) | ✅ CONFIRMED |

### From-zero concepts introduced in this phase

**bit** (a single 0/1) · **binary** · **byte** (8 bits) · **ASCII** (the 7-bit text encoding — note the leading `0` on every byte) · **spiral reading order** · **row/column sums** · **Bitcoin address** (a public "glass piggy-bank": everyone sees the balance, only the private-key holder can spend) · **QR code** · the white-rabbit / Matrix motif that threads through the whole hunt.

</details>


---

## Phase 1 — "The Warning"

<div class="wt-imo">

- **Input** — The `theseedisplanted` page: a hidden password form plus scrambled images.
- **Method** — The scrambled images spell WARNING + LOGIC → the song "The Warning" by Logic; take the lyric right after the words "Phase two"; lowercase and strip spaces.
- **Output** — passphrase `theflowerblossomsthroughwhatseemstobeaconcretesurface`, which redirects (via two Merovingian quotes) on to Phase 2.

</div>

<details class="wt-more"><summary>📖 Full walkthrough — the complete write-up, code, images and sources</summary>

**Status: SOLVED and fully reproducible.** This phase is a pure navigation / lookup gate — it reveals **no private key**. You arrive at a web page, find a hidden password form, recognise that the on-page images and the page URL encode a song, look up one specific lyric, and submit it to be redirected to Phase 2.

> ✅ **CONFIRMED** values in this section are cross-checked against both community walkthroughs (Naddiseo and puzzlehunt) and the audited reference `docs/VERIFIED-SOLUTIONS.md`.

---

### 1.1 Where you are

Phase 0 decoded the genesis grid to the URL **`gsmg.io/theseedisplanted`**. Opening it lands you on a page full of pictures with no obvious "next" button:

![theseedisplanted page](assets/walkthrough/phase1-assets/theseedisplanted.png)

There is no visible form, link, or instruction. The next step is hidden, so you have to dig into the page itself.

---

### 1.2 The hidden POST form

Open your browser's developer tools (press **F12** in Chrome / most browsers) and look at the page source. Buried in the HTML is a **hidden form that expects a `password`**:

![Page source showing the hidden password form](assets/walkthrough/phase1-assets/phase1-source.png)

Key facts about the form (✅ CONFIRMED):

- It is a standard HTML **POST** form.
- It submits to **`https://gsmg.io/phase1verification`**.
- The single field it sends is named **`password`**.
- On a wrong answer, the server keeps you on `theseedisplanted` (you can detect this because the page still references the image `img/black_banking`). On the **correct** answer, the server responds with an HTTP **302 redirect** to a new URL.

So the whole puzzle reduces to: *what is the password?*

---

### 1.3 The scrambled images → the song "The Warning" by Logic

If you rearrange the on-page pictures, they spell out fragments. Reassembling the scrambled tiles gives **`war` + `ning` = WARNING** and **`LO` + `gic` = LOGIC**:

![The Warning by Logic — reassembled image fragments](assets/walkthrough/phase1-assets/warning-logic.png)

The full set of phrases extractable from the images is:

```
"warning"
"crypto"
"logic"
"can you"
"dig it"
"+ -"
```

If you Google those phrases as-is you don't get much. But if you **drop `crypto`** and search the rest (or if you simply already knew the song), the results point to the track **"The Warning" by _Logic_** — the early-90s New York deep-house project of **Wayne Gardiner and Edwin "Eddie" Maduro**, released on **Strictly Rhythm** (SR 1207) in **1990** as the "The Warning / The Final Frontier" 12"; the puzzle's lyric is from the **Inner Mix**. It is *not* the American rapper Logic (Sir Robert Bryson Hall II), who was born in January 1990 and cannot be the artist on a 1990 Strictly Rhythm house record. The `+`/`-` and the split `WAR+NING` / `LO+GIC` images are the hint that you should be *combining* the fragments into **WARNING** and **LOGIC**.

> Tip: the word **`crypto`** is a deliberate red herring in the search — it muddies the results. Remove it to find the song.

---

### 1.4 The lyrics — finding the URL and the password

Looking up the [lyrics for "The Warning"](https://www.rockol.com/uk/lyrics-61092449/logic-the-warning-inner-mix?refresh_ce) (Inner Mix), you find this passage:

> Phase one
>
> **The seed is planted** when opposites attract
>
> Can you dig it?
>
> It takes the physical to create the physical
>
> Phase two
>
> The flower blossoms through what seems to be a concrete surface
>
> I.e. greed, racism, insanity, physical and social handicaps
>
> These are the things that mob the flower
>
> Red rose or black rose; no in-between
>
> Phase 3
>
> The Judgement
>
> If it were to fall upon you today, which flower would you be?
>
> The red rose or the black?
>
> This is the warning

Two things connect this to the puzzle:

1. The current page's URL, **`theseedisplanted`**, is lifted straight from the line *"**The seed is planted** when opposites attract."* This confirms you have the right song.
2. The phrases on the images (*"Can you dig it?"*, *"warning"*) are also lyrics from this song.

Now: which line is the password? The clue is the lyric structure itself. The line that comes **immediately after the words "Phase two"** is:

> *The flower blossoms through what seems to be a concrete surface*

Following the puzzle's convention (lowercase, no spaces, no punctuation — see below), this becomes the passphrase.

**Canonical value (✅ CONFIRMED — both walkthroughs, verbatim):**

```
theflowerblossomsthroughwhatseemstobeaconcretesurface
```

---

### 1.5 Brute-checking variations (reproduction code)

Because the exact format of the password is not stated up front (case? spaces? punctuation?), Naddiseo's notebook submits many normalised variations of each candidate lyric line until the server changes its response. This is a clean, reproducible way to confirm the answer. The script POSTs to `gsmg.io/phase1verification` and watches for either a 302 redirect to a *new* location, or a changed page body:

```python
import requests
import time
import re

url = f"https://gsmg.io/phase1verification"

# here is our "check password function"
# it pretends to be the form and submits a password
# it then looks at the output to see if either we go to
# another page, or get different output
def check_password(s):
    data = {
        'password': s
    }
    # let's not hammer the site too much
    tries = 0
    while tries < 10:
        try:
            resp = requests.post(url, data, allow_redirects=False)
        except (requests.ConnectionError):
            # give the server a break, and try again
            time.sleep(5)
        else:
            if resp.status_code == 520:
                # cloudflare error
                time.sleep(5)
            else:
                break
    if tries >= 10:
        raise Exception("too many tries")

    resp.raise_for_status()
    if resp.status_code == 302:
        # we want to know if we went to a different page
        if resp.headers['Location'] != "http://gsmg.io/theseedisplanted":
            print(f"FOUND REDIRECT (password: {s})", resp.headers['Location'])
            return True
    # if the site breaks
    elif 'Oops...' in resp:
        return False
    elif 'img/black_banking' not in resp.content:
        # the page changed
        return True
    else:
        # we came back to the same page, we need to try again
        return False

# Since we don't know the format of the password, we will want to try
# variations

# not alphanumeric
an_rx = re.compile(r'[^0-9a-zA-Z]+')
# whitespace
ws_rx = re.compile(r'\s+')
# not alphanumeric nor space
ans_rx = re.compile(r'[^0-9a-zA-Z ]+')

def alphanum_only(s):
    return an_rx.sub("", s)
def remove_ws(s):
    return ws_rx.sub("", s).strip()
def alphanum_sp_only(s):
    return ans_rx.sub("", s).strip()

# lets create some variations to try
def variations(s):
    for a in [s, alphanum_only(s), alphanum_sp_only(s)]:
        for b in [a, a.lower(), a.upper()]:
            for c in [b, remove_ws(b)]:
                yield c

# this is where we keep our password ideas
IDEAS=[
    # start with one string per lyric line
    "The warning",
    "Phase one",
    "The seed is planted when opposites attract",
    "Can you dig it?",
    "It takes the physical to create the physical",
    "Phase two",
    "The flower blossoms through what seems to be a concrete surface",
    "I.e. greed, racism, insanity, physical and social handicaps",
    "These are the things that mob the flower",
    "Red rose or black rose; no in-between",
    "Phase 3",
    "The Judgement",
    "If it were to fall upon you today, which flower would you be?",
    "The red rose or the black?",
    "This is the warning",
]

def main():
    # check each variation of each idea
    for idea in IDEAS:
        for password in variations(idea):
            if check_password(password):
                return
main()
```

The variation that triggers the redirect is the lowercase, spaceless form of the "Phase two" line:
**`theflowerblossomsthroughwhatseemstobeaconcretesurface`**.

> ⚠️ Note: `gsmg.io` is now wound down, so this script can no longer be run live against the server. The answer is nonetheless ✅ CONFIRMED by both independent walkthroughs and the audited reference.

---

### 1.6 The redirect → entry to Phase 2

Submitting the correct password redirects you to a long URL. **Canonical value (✅ CONFIRMED):**

```
http://gsmg.io/choiceisanillusioncreatedbetweenthosewithpowerandthosewithoutaveryspecialdessertiwroteitmyself
```

That URL is itself a clue: it is built from **two Merovingian quotes** from *The Matrix Reloaded* (✅ CONFIRMED via Wikiquote):

- *"Choice is an illusion, created between those with power, and those without."*
- *"…a very special dessert. I wrote it myself."*

This page begins **Phase 2** ("Mr. Robot"), where the Merovingian dialogue continues with *"there is only one constant, one universal: **causality** — cause and effect,"* giving `causality` as the Phase 2 decryption password.

---

### 1.7 What this phase teaches

Two conventions established here carry through the **entire** rest of the puzzle:

- **Some hints must be Googled** to reveal their meaning (the images → a song → its lyrics).
- **Passwords and URLs are lowercase with no spaces** between words. Servers check answers by exact character match, so normalise candidates to lowercase-no-spaces-no-punctuation before submitting.

**From-zero concepts:** HTML and a *hidden* form (an `<input>`/`<form>` present in the page source but not visually rendered) · **HTTP POST** (how a browser sends form data to a server) · the **302 redirect** as the success signal · the **lowercase-no-spaces convention**.

| Item | Value | Status |
|---|---|---|
| Page entered from Phase 0 | `gsmg.io/theseedisplanted` | ✅ CONFIRMED |
| Hidden form POST target | `https://gsmg.io/phase1verification` | ✅ CONFIRMED |
| Form field name | `password` | ✅ CONFIRMED |
| Song identified | "The Warning" (Inner Mix) by **Logic** — the NY house project of Wayne Gardiner & Eddie Maduro, Strictly Rhythm 1990 (**not** the rapper of the same name) | ✅ CONFIRMED |
| Image fragments | `warning`, `crypto` (red herring), `logic`, `can you`, `dig it`, `+ -` | ✅ CONFIRMED |
| Passphrase | `theflowerblossomsthroughwhatseemstobeaconcretesurface` | ✅ CONFIRMED |
| Creator artifact confirming the answer | Jrk released `sha256(answer)` = `5ac407837447fba24ba2802e4d1e9aecb4580aa29fef1088cc387c180b746f75` (2019-04-22) — recomputing `sha256("theflowerblossoms…concretesurface")` reproduces it exactly | ✅ CONFIRMED (independently recomputed) |
| Redirect / Phase 2 URL | `http://gsmg.io/choiceisanillusioncreatedbetweenthosewithpowerandthosewithoutaveryspecialdessertiwroteitmyself` | ✅ CONFIRMED |
| Source of the redirect URL | Two **Merovingian** quotes, *The Matrix Reloaded* | ✅ CONFIRMED |
| Private key revealed this phase | None (navigation gate only) | ✅ CONFIRMED |

</details>


---

## Phase 2 — Mr. Robot (the 7-part password)

<div class="wt-imo">

- **Input** — `phase2.txt` (OpenSSL AES blob), opened with the key `sha256("causality")`.
- **Method** — Solve the Mr-Robot riddle's seven parts — `causality` · `Safenet` · `Luna` · `HSM` · `11110` · the `0x`-genesis-coinbase hex · the full chess FEN — concatenate them, then SHA-256.
- **Output** — the Phase 3 key `1a57c572caf3cf722e41f5f9cf99ffacff06728a43032dd44c481c77d2ec30d5`.

</div>

<details class="wt-more"><summary>📖 Full walkthrough — the complete write-up, code, images and sources</summary>

**Plain English:** Phase 2 is the longest puzzle so far. Solving the Phase 1 lyric drops you onto a long Matrix-quote URL. That page (below) is split into a "PHASE 2" section and a "PHASE 3" section, and contains text clues plus a blob of base64-encoded ciphertext. You unlock the first blob with the single word **`causality`** (you actually feed OpenSSL the SHA-256 hash of that word). Inside is a **Mr. Robot–themed riddle** whose answers build a **seven-part password**. The SHA-256 of that whole concatenated string is the AES key to Phase 3.

The page you land on is reached at:

`gsmg.io/choiceisanillusioncreatedbetweenthosewithpowerandthosewithoutaveryspecialdessertiwroteitmyself`

(That URL is itself two Merovingian quotes from *The Matrix Reloaded* stitched together — see Phase 1.)

![Phase 2 page](assets/walkthrough/phase2-assets/phase2.png)

> **Concepts a beginner needs here:** *hash* (SHA-256 — a one-way fingerprint of text) · *AES-256-CBC* (symmetric encryption) · *base64* (the `U2FsdGVkX18…` "envelope" — printable letters that wrap raw bytes) · the `Salted__` header + salt · *hex* and the `0x` prefix · the Bitcoin *genesis-block coinbase message* · *chess FEN* notation · *HSM / SafeNet Luna*.

---

### 2.1 Part 1 — `causality` (decrypting the first blob)

The first section of Phase 2 reads:

> "1... are you looking for the private keymaker?" You come to me, without it. Come to me with it and you'll have the power to continue. It'll grant the first part. /(aaa, connected enf)
>
> Ciphered with aes-256-cbc /w base64 sha-256(password)

What this tells us:

- There is a **quoted string** ("are you looking for the private keymaker?") — like previous phases, this is a quote we can Google.
- The riddle refers to **"it"** — something we must "come with."
- The encrypted blob is **AES-256-CBC** then **base64**-encoded (strings starting with `U2FsdGVkX18` are openssl, because `U2FsdGVkX18` is base64 of `Salted__`).
- **`sha-256(password)`** means we hash the password with SHA-256 and use that hex digest as the OpenSSL passphrase.
- **`"1...`** is a strange marker. Three dots may mean "replace the dots with a word" — and this is the *first* part.
- **`/(aaa, connected enf)`** is a formatting clue, decoded later (see the casing/spacing legend at the end of this section).

**Googling the quote.** Searching `are you looking for the private keymaker?` (no quotation marks) first returns mostly cryptography/Bitcoin results:

![Search 1](assets/walkthrough/phase2-assets/part1-google-search-1.png)

Removing the obvious Bitcoin-related word from the query (the same trick used in the previous phase) surfaces the real theme — **The Matrix**:

![Search 2](assets/walkthrough/phase2-assets/part1-google-search-2.png)

This connects back to Phase 0 ("follow the white rabbit") and tells us the puzzle keeps referencing the Matrix films. With that lens, the long URL itself is recognizable Matrix dialogue.

![Search 3](assets/walkthrough/phase2-assets/part1-google-search-3.png)

That's two clues pointing to *The Matrix: Reloaded*.

**Reasoning out "it".** The riddle says:

> You come to me, without it. Come to me with it and you'll have the power to continue. It'll grant the first part.

The obvious guess is "choice" — but the URL literally says *"choice is an illusion."* Looking at the Merovingian's full speech:

> You see, there is only one constant, one universal, it is the only real truth: causality. Action. Reaction. Cause and effect.
> …
> Beneath our poised appearance, the truth is we are completely out of control. Causality. There is no escape from it, we are forever slaves to it. Our only hope, our only peace is to understand it, to understand the why. "Why" is what separates us from them, you from me. "Why" is the only real social power, without it you are powerless. And this is how you come to me, without "why", without power.

So choice isn't power — it's an illusion — and **causality** is "the only real power." That is "it."

**Part 1 = `causality`.** ✅ CONFIRMED.

**Decrypting.** Hash `causality` with SHA-256 and pass the hex digest to OpenSSL:

`sha256("causality")` = **`eb3efb5151e6255994711fe8f2264427ceeebf88109e1d7fad5b0a8b6d07e5bf`** (✅ recomputed)

```
openssl enc -aes-256-cbc -d -a -A -md sha256 -in phase2.txt \
  -pass pass:eb3efb5151e6255994711fe8f2264427ceeebf88109e1d7fad5b0a8b6d07e5bf
```

> **Note on `-md sha256`:** Modern OpenSSL (≥1.1.0) defaults the key-derivation digest to SHA-256, so the puzzlehunt README's command (which omits `-md`) works on new builds. On old OpenSSL (≤1.0.2) the default is MD5 and the decrypt fails — so always add `-md sha256` for portability. **Note on `-A`:** the `ciphertexts/*.txt` files are stored as a **single unwrapped base64 line**, and `openssl enc -a` expects newline-wrapped base64 — so the **`-A`** flag (base64 on one line) is required or you get `error reading input file` / a bad decrypt. (If you re-wrap the file at 64 columns, plain `-a` works too.) (Phase-2 AES salt, read from the file header: `06286612d43ed7ed`. ✅ extracted.)

A Python reproduction of the guess-and-decrypt loop:

```python
import hashlib, subprocess

def do_sha_hash(s):
    if isinstance(s, str): s = s.encode()
    m = hashlib.sha256(); m.update(s); return m.hexdigest()

def decrypt_file(password):
    password_hash = do_sha_hash(password)
    try:
        with open("./phase2-assets/phase2.1.txt", 'w+') as fp:
            p = subprocess.run(
                ["openssl", "aes-256-cbc", "-in", "./phase2-assets/phase2_aes.txt",
                 "-a", "-d", "-pass", f"pass:{password_hash}"],
                check=True, stdout=fp, stderr=subprocess.DEVNULL)
            p.check_returncode()
            print(f"decrypted with {password} ({password_hash})")
            return True
    except (subprocess.CalledProcessError, UnicodeDecodeError):
        pass
    return False

for guess in ["choice", "causality", "illusion"]:
    if decrypt_file(guess): break
```

---

### 2.2 The decrypted riddle (Phase 2.1)

Decryption yields the next puzzle:

```
The ironic 2name of the keymakers trying to protect the current digital powers which are still in severe danger due to the keymaker's way of security by hiding, nearly unprotected, in plain sight. {eps3.4_[in one of the valleys of Phillip]runtime-error.r00., where daughters hit magic keypads} When this fails.. Crypto finally to the latin 3Moon? Tell me, 4How so mate?
# X 2 S H 4 Y 0 Q B 15 #
Q -> extend the name of a hackers' swordless fish, the I and W are below.
B -> ((BV80605001911AP)- (sqrt(-1)))^2
H -> (Answer to only this puzzle but nothing else) * -1
S -> cha' + (vagh * jav)
Ok kid, on the highway, let put it in the worst gear.
```

Observations:

- Some words are **prefixed with numbers**: `2name`, `3Moon`, `4How`. Combined with the `1...` marker from the intro, the parts are being numbered: **1** = causality, **2** = name, **3** = Moon, **4** = How…
- The narrative could be Matrix-related — but the bracketed string `{eps3.4_[in one of the valleys of Phillip]runtime-error.r00., where daughters hit magic keypads}` is very specific.
- There's an algebraic-looking line `# X 2 S H 4 Y 0 Q B 15 #` plus four single-letter sub-clues (Q, B, H, S) to solve.

**Identifying the theme.** Googling `eps3.4_[in one of the valleys of Phillip]runtime-error.r00` points to **Mr. Robot** — `eps3.4_runtime-error.r00` is **Season 3, Episode 5** of the TV show. So this part is *Mr. Robot*, not the Matrix.

![Mr Robot search](assets/walkthrough/phase2.1-assets/mr-robot-search-1.png)

Decoding the bracket: the only Mr. Robot character named **Phillip** is **Phillip Price**, CEO of E Corp. He has a **daughter, Angela Moss** — "where daughters hit magic keypads." The episode synopsis:

> As Elliot heads to work at E Corp on September 29, he is confused when he realises he doesn't recall what happened for the past 4 days, and when he is locked out of the E Corp system. After realising that he has been fired, and that Stage 2 is happening on the same day, Elliot flees from the security and tries to head for the HSM to stop the attack, but is eventually escorted out of the building. As he stands in front of the E Corp protestors, Darlene tells him that she is working for the FBI, and reveals Angela's betrayal, much to his dismay. Shortly after this, masked men storm the E Corp building and create a riot. Irving reveals to Angela that this is the Dark Army's distraction so that Elliot can tamper with the HSM. Meanwhile, the UN allows China to annex the Congo, resulting in a victory for Whiterose. After being nearly caught twice, Angela tampers with the HSM in the secure room, but as she heads back to her office, Elliot confronts her.

Key takeaways: the episode mentions **"Stage 2"** (we're on the right track), and Angela **tampers with an HSM (Hardware Security Module)** — which explains "magic keypads" and "the keymaker's way of security by hiding, nearly unprotected, in plain sight." HSMs store digital secrets (like keys) in hardware.


---

## TRAMO 2: `L1082–L1275` (Fase 3)

## Phase 3 — "Free Will"

<div class="wt-imo">

- **Input** — `phase3.txt`, opened with the Phase-2 key.
- **Method** — Solve three riddles → `jacquefresco` · `giveitjustonesecond` · `heisenbergsuncertaintyprinciple`; concatenate; SHA-256.
- **Output** — the Phase 3.2 key `250f37726d6862939f723edc4f993fde9d33c6004aab4f2203d9ee489d61ce4c`.

</div>

<details class="wt-more"><summary>📖 Full walkthrough — the complete write-up, code, images and sources</summary>

**Plain English:** Phase 2 ended by handing us the SHA-256 key `1a57c572caf3cf722e41f5f9cf99ffacff06728a43032dd44c481c77d2ec30d5`. We use that key to decrypt the next encrypted blob, `phase3.txt`. Out come **three short riddles**. Each riddle has a one-word-ish answer; solve all three, glue the lowercase answers together with no spaces, take the SHA-256 of the whole thing — and that is the key to the *next* blob, Phase 3.2.

> **Status: ✅ SOLVED and fully reproducible.** Every value in this section was independently recomputed and decrypts cleanly.

### 3.0 — Decrypt `phase3.txt`

Decrypt the Phase 3 blob with the Phase-2 key (OpenSSL `aes-256-cbc`, base64-armored, SHA-256 KDF — the same recipe used in every phase):

```bash
openssl enc -aes-256-cbc -d -a -A -md sha256 -in phase3.txt \
  -pass pass:1a57c572caf3cf722e41f5f9cf99ffacff06728a43032dd44c481c77d2ec30d5
```

- `-d` decrypt · `-a` the input is base64 · `-md sha256` digest for the key-derivation (required on old OpenSSL, harmless on new) · OpenSSL reads the salt out of the file header automatically.
- **Phase 3 (`phase3.txt`) salt:** `9fbc451d13d071f4` (read directly from the file header). ✅ CONFIRMED.

> ⚠️ **Salt-labeling trap:** `9fbc451d13d071f4` is the salt of `phase3.txt` (the riddle blob). The *next* blob, `phase32.txt`, has a **different** salt, `eefc4c5befc1656a`. Don't conflate them.

The decrypted plaintext is the three riddles plus a parting instruction:

```
What if the merovingian is wrong. What instead of causality something else could be ours? Therefor, if so, the ...... is ours. The thinker's 1name behind all of that would grant you access to the next step (of humanity). Definitely look into his works might you have time. /(aa,connected enf)

I just passed a cheshire cat and I'm getting fed up with this puzzle.. It's taking forever. But, How long is forever? I don't know, but just add giveit in front of the answer and you can fall in the keyhole. /(aa,connected enf)

3.The fundamental limit to the precision with which certain pairs of physical properties are know. /(aa,connected enf)

Phase 3.2 is ciphered with aes-256-cbc base64 and a sha256 pw, yet again.
```

(The blob also bundles the next encrypted file, the [Phase 3.2 AES blob](assets/walkthrough/phase3-assets/phase3.2-aes.txt), for the following section.)

#### Reading the formatting hints

Three recurring conventions from earlier phases tell us exactly how to format each answer:

- **The ellipsis `......`** signals "replace this with a value." Here it's the missing word in *"the ...... is ours."*
- **`/(aa,connected enf)`** is the same style of comment we saw before. It means **a**ll lowercase, words **a**nd **connected** (i.e. no spaces), no punctuation — `enf` = "end" marker. In short: lowercase, run-together, alphanumeric only.
- **The digit-word `1name`** is another "digit glued to a word" artifact (like earlier phases). It just emphasises that we want the thinker's **name**.

A small helper normalises any phrase into the required form (strip everything non-alphanumeric, lowercase):

```python
import re
an_rx = re.compile(r'[^0-9a-zA-Z]+')
def lower_connected(s):
    return an_rx.sub("", s).strip().replace(' ', '').lower()
```

### 3.1 — Riddle 1: "the thinker behind free will" → `jacquefresco`

Read the opening: *"What if the merovingian is wrong. What instead of causality something else could be ours?"* In *The Matrix Reloaded*, the Merovingian preaches **causality** ("everything begins with choice — no, wrong; choice is an illusion"). If he is *wrong*, then the opposite of causality is **choice**. So the sentence completes to **"therefor, if so, the *choice* is ours."** We're hunting for a "thinker" associated with the phrase *"the choice is ours"* whose work is broadly about *"access to the next step of humanity."*

![search 3.1.1](assets/walkthrough/phase3-assets/google-3.1.1.png)

Searching turns up a film, **"The Choice is Ours,"** which "explores many aspects of our society and sets about rethinking the possibilities available to us in our world, dispelling the myth of so-called 'Human Nature,' insisting that it is our environment which shapes our behaviour" — a premise thematically close to Bitcoin's founding ethos. The film is by **The Venus Project**.

![Venus Project / Jacque Fresco](assets/walkthrough/phase3-assets/venus-project.png)

The Venus Project was founded by the futurist **Jacque Fresco** — he is "the thinker." The riddle even nudges us: *"Definitely look into his works might you have time."*

> Supporting quote (per the puzzlehunt write-up), attributed to Fresco and matching the "free will" theme: *"The future is fluid. Each act, each decision, and each development creates new possibilities and eliminates others. The future is ours to direct."*

Apply the formatting rule (`lower_connected("Jacque Fresco")`):

- **Answer 1: `jacquefresco`** ✅ CONFIRMED.

### 3.2 — Riddle 2: Cheshire Cat / "just one second" → `giveitjustonesecond`

*"I just passed a cheshire cat … How long is forever? … just add giveit in front of the answer and you can fall in the keyhole."* The Cheshire Cat points straight to *Alice in Wonderland* (another Matrix-adjacent "down the rabbit hole" motif). The exchange being quoted is:

> **Alice:** How long is forever? **White Rabbit:** Sometimes, just one second.

![Just one second (Cheshire)](assets/walkthrough/phase3-assets/just-one-second.png)

The first search result gives the answer **"Sometimes, just one second."** The riddle tells us to prepend `giveit`. Naïvely that's *"giveit sometimes just one second"* — but that doesn't read cleanly, and we know the answer must be lowercase with no spaces/punctuation. Dropping the lead-in word *"Sometimes,"* leaves the sentence that actually makes sense: **"give it just one second."** Normalised:

- **Answer 2: `giveitjustonesecond`** ✅ CONFIRMED.

### 3.3 — Riddle 3: physics definition → `heisenbergsuncertaintyprinciple`

*"The fundamental limit to the precision with which certain pairs of physical properties are know[n]."* This is the textbook definition of the **Heisenberg uncertainty principle**.

![search 3.1.3](assets/walkthrough/phase3-assets/google-3.1.3.png)

Several casings/wordings are plausible — `uncertainty principle`, `the uncertainty principle`, `Heisenberg uncertainty principle`, `Heisenberg's uncertainty principle` — so we try candidates and keep the one whose resulting concatenation actually decrypts Phase 3.2. The winner is the possessive form:

- **Answer 3: `heisenbergsuncertaintyprinciple`** (note the internal **`s`** right after *heisenberg*). ✅ CONFIRMED — this is the form that hashes correctly and decrypts the next blob.

> ⚠️ **Spelling trap (reconciled disagreement):** The puzzlehunt README's prose lists the answer as *"Heisenberg uncertainty principle"*, which normalises to `heisenberguncertaintyprinciple` **without** the internal `s`. That spelling hashes to the **wrong** value and does **not** decrypt Phase 3.2. The correct, hash-matching, decryption-proven form is **`heisenbergsuncertaintyprinciple`** — keep the `s`.

### 3.4 — Concatenate → SHA-256 → the Phase 3.2 key

Glue the three normalised answers together (no separators), then SHA-256 the result. This mirrors the brute-force-friendly approach from earlier phases: build candidate part 3 strings, and the first one that decrypts wins.

```python
import re, hashlib, subprocess

phase3_aes_file = "./phase3-assets/phase3.2-aes.txt"

def do_sha_hash(s):
    if isinstance(s, str):
        s = s.encode()
    m = hashlib.sha256()
    m.update(s)
    return m.hexdigest()

def decrypt_file(password):
    password_hash = do_sha_hash(password)
    try:
        # subprocess to openssl is easier than doing AES decryption in pure python
        with open("./phase3-assets/phase3.2.txt", "w+") as fp:
            p = subprocess.run(
                ["openssl", "aes-256-cbc", "-in", phase3_aes_file,
                 "-a",            # input is base64 ("armoured")
                 "-d",            # decrypt
                 "-pass", f"pass:{password_hash}"],
                check=True, stdout=fp, stderr=subprocess.DEVNULL,
            )
            p.check_returncode()
            print(f"decrypted with {password} ({password_hash})")
            return True
    except subprocess.CalledProcessError:
        pass
    return False

an_rx = re.compile(r'[^0-9a-zA-Z]+')
def lower_connected(s):
    return an_rx.sub("", s).strip().replace(' ', '').lower()

p1 = lower_connected("Jacque Fresco")
p2 = lower_connected("give it just one second")
part3 = [
    "uncertainty principle",
    "the uncertainty principle",
    "Heisenberg uncertainty principle",
    "Heisenberg's uncertainty principle",
]

for p3 in map(lower_connected, part3):
    password = f"{p1}{p2}{p3}"
    if decrypt_file(password):
        break
else:
    print("Did not find password")
```

**Canonical values:**

| Value | Status |
|---|---|
| Answer 1 | `jacquefresco` — ✅ CONFIRMED |
| Answer 2 | `giveitjustonesecond` — ✅ CONFIRMED |
| Answer 3 | `heisenbergsuncertaintyprinciple` (internal `s`) — ✅ CONFIRMED |
| Full concatenation | `jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple` — ✅ CONFIRMED |
| **SHA-256 of the concatenation = the Phase 3.2 key** | **`250f37726d6862939f723edc4f993fde9d33c6004aab4f2203d9ee489d61ce4c`** — ✅ CONFIRMED (independently recomputed) |
| Phase 3.2 plaintext (what this key unlocks) | the **"Architect" speech** from *The Matrix Reloaded* — ✅ CONFIRMED (decrypts cleanly) |

So:

```
SHA256("jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple")
  = 250f37726d6862939f723edc4f993fde9d33c6004aab4f2203d9ee489d61ce4c
```

This 64-character hash is the password to the Phase 3.2 blob, which is handled in the next section.

> Note: like Phase 1, this stage reveals **no Bitcoin private key** — it's a pure riddle-and-lookup gate that produces the next decryption key.

**From-zero concepts used here:**
- **SHA-256** — a one-way fingerprint function: any input → a fixed 64-hex-character output; you can't reverse it, but the same input always gives the same output (so the puzzle author can publish the encrypted blob and you re-derive the key by guessing the words).
- **AES-256-CBC + base64 + SHA-256 KDF** — the standard OpenSSL "encrypt with a passphrase" container used throughout this puzzle; here the passphrase *is* the 64-hex SHA-256 string.
- **Salt** — 8 random bytes stored in the file header (`Salted__…`) that season the key derivation; non-secret, read automatically by OpenSSL.
- **Concatenation** — simply joining strings end-to-end with nothing between them.
- **Heisenberg's uncertainty principle** — here it's the *answer to a riddle* (a famous physics name), not something you calculate.

</details>


---

## Phase 3.2 — The Architect (EBCDIC → Beaufort → VIC)
