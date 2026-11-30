# -*- coding: utf-8 -*-
"""
Experimento 75: Ejecucion integral de los 4 Vectores Criptograficos:
1. Diseccion de 'salphaseion' (sal + phase + ion / alpha + zion) y pares A+B, B+A,
   sha256(A)+sha256(B) y XOR de hashes de todas las fases.
2. Paradoja de Orwell (War is Peace, Freedom is Slavery, Ignorance is Strength,
   doublethink, blackwhite) y XOR de opuestos Yin/Yang.
3. Cuadrado Magico de Lo Shu (492357816), complemento a 10 (a<->i, b<->h, c<->g, d<->f, e=5),
   complemento a 9 (con 0) y paridad mod 2 (Yin=par, Yang=impar) sobre dbbi, faed y matriz 11x11 / 10x11.
4. Permutaciones de semillas r=1..3 contra los 4 candados AES (md5 y sha256 KDF).
"""
import base64
import hashlib
import itertools
from pathlib import Path
from Crypto.Cipher import AES

BASE_DIR = Path("puzzles/gsmg_5btc")

BLOBS = {}
for name, fname in [
    ("salph_inner", "ct_salphaseion.txt"),
    ("p32_trailing", "ct_p32_trailing.txt"),
    ("urlblob", "ct_urlblob.txt"),
    ("cosmic", "ct_cosmic.txt"),
]:
    raw = base64.b64decode((BASE_DIR / fname).read_text().strip())
    BLOBS[name] = (raw[8:16], raw[16:])

DBBI = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"
FAED = (
    "faedggeedfcbdabhhggcadcfeddgfdgbgigaaedggiafaecghggcdaiheha"
    "hbahigceifgbfgefgaifabifagaegeacgbbeagfggeeggafbacgfcdbeiffaafcidahgdeefghhcggaegdebhhegeghcegadfbdiagefcicggifdcgaaggfbigaicfbhecaecbceiaiceb"
    "gbgiecdeggfgegaedggfiiciiififhggcgfgdcdggefcbeeigefibgibgggh"
    "hfbcgifdehedfdagicdbhicgaiedaeh"
    "ahghhcihdghfhbiicecbiichihiiigiddgehhdfdchcbafgfbhahe"
    "agegecafehgcfggggcagfhhghbaihidiehhfdeggdgcih"
    "gggggh"
    "adahigigbgecgedfcdggaccdehiicigfbffhggaeidbbeibbeiifdgfdhi"
    "eeeieeeci"
    "fdgdahdiggfhegfiaffigg"
    "bcbceh"
    "ceabfbed"
    "biibfbfdedee"
    "hgigfaaigg"
    "agbeiichiedifbehgbccahh"
    "biibibbib"
    "dcbaha"
    "idhfahiihic"
)

def evp_md5(pw: bytes, salt: bytes):
    d = b""
    prev = b""
    while len(d) < 48:
        prev = hashlib.md5(prev + pw + salt).digest()
        d += prev
    return d[:32], d[32:48]

def evp_sha256(pw: bytes, salt: bytes):
    d = hashlib.sha256(pw + salt).digest()
    d2 = hashlib.sha256(d + pw + salt).digest()
    return d, d2[:16]

tested_bytes = set()
hits = 0

def test_raw_bytes(pwb: bytes, label: str):
    global hits
    if not pwb or pwb in tested_bytes:
        return
    tested_bytes.add(pwb)
    for bname, (salt, ct) in BLOBS.items():
        for kdf_name, kdf_fn in [("md5", evp_md5), ("sha256", evp_sha256)]:
            key, iv = kdf_fn(pwb, salt)
            pt = AES.new(key, AES.MODE_CBC, iv).decrypt(ct)
            pad = pt[-1]
            if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
                body = pt[:-pad]
                pr = sum(32 <= x < 127 or x in (9, 10, 13) for x in body) / max(1, len(body))
                if pr >= 0.70:
                    print(f"[¡BINGO!] {bname} | KDF={kdf_name} | {label} -> {body[:100]}")
                    hits += 1

tested_str = set()
def test_pw(s: str, label: str):
    if not s or s in tested_str:
        return
    tested_str.add(s)
    b = s.encode("utf-8")
    h1_hex = hashlib.sha256(b).hexdigest().encode("ascii")
    h1_raw = hashlib.sha256(b).digest()
    h2_hex = hashlib.sha256(h1_hex).hexdigest().encode("ascii")
    test_raw_bytes(b, f"{label}:raw")
    test_raw_bytes(h1_hex, f"{label}:sha256_hex")
    test_raw_bytes(h1_raw, f"{label}:sha256_raw")
    test_raw_bytes(h2_hex, f"{label}:sha256x2_hex")

def xor_bytes(b1: bytes, b2: bytes) -> bytes:
    return bytes(x ^ y for x, y in zip(b1, b2))

# =========================================================================
# VECTOR 1: Diseccion de 'salphaseion' + Respuestas de todas las fases (A+B, B+A, XOR)
# =========================================================================
SALPH_SALT_HEX = "3ab585348552415d"
PHASE_ANSWERS = [
    "theseedisplanted",
    "gsmg.io/theseedisplanted",
    "theflowerblossomsthroughwhatseemstobeaconcretesurface",
    "5ac407837447fba24ba2802e4d1e9aecb4580aa29fef1088cc387c180b746f75",
    "causality",
    "causalitySafenetLunaHSM111100x736B6E61622065687420726F662074756F6C69616220646E6F63657320666F206B6E697262206E6F20726F6C6C65636E61684320393030322F6E614A2F33302073656D695420656854B5KR/1r5B/2R52b4E/8/8/8/8",
    "1a57c572caf3272255d2b9b23d73c933b9a43d53912b9470933834a627f8f822",
    "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple",
    "250f37726d6862939f7233a691e6b58f560224739a6f924f5011a5f72e71ce4c",
    "THEMATRIXHASYOU",
    "thematrixhasyou",
    "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE",
    "incaseyoumanagetocrackthistheprivatekeysbelongtohalfandbetterhalfandtheyalsoneedfundstolive",
    "GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe",
    "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32",
    "salphaseion",
    "SalPhaseIon",
    "matrixsumlist",
    "lastwordsbeforearchichoice",
    "thispassword",
    "enter",
    "ourfirsthintisyourlastcommand",
    "fourfirsthintisyourlastcommand",
    "anstoo",
]

sal_parts = ["sal", "salt", SALPH_SALT_HEX, "alpha", "salvation"]
phase_parts = ["phase", "phase1", "phase2", "phase3", "phase32", "seion", "zion", "theseedisplanted", "theflowerblossomsthroughwhatseemstobeaconcretesurface"]
ion_parts = ["ion", "zion", "one", "theone", "enter", "anstoo"]

for a, b, c in itertools.product(sal_parts, phase_parts, ion_parts):
    test_pw(a + b + c, "v1_sal_phase_ion")

for a, b in itertools.combinations(PHASE_ANSWERS, 2):
    test_pw(a + b, "v1_AB")
    test_pw(b + a, "v1_BA")
    ha_hex = hashlib.sha256(a.encode()).hexdigest()
    hb_hex = hashlib.sha256(b.encode()).hexdigest()
    test_pw(ha_hex + hb_hex, "v1_shaA_shaB")
    test_pw(hb_hex + ha_hex, "v1_shaB_shaA")
    ha_raw = hashlib.sha256(a.encode()).digest()
    hb_raw = hashlib.sha256(b.encode()).digest()
    x_raw = xor_bytes(ha_raw, hb_raw)
    test_raw_bytes(x_raw, "v1_xor_raw")
    test_pw(x_raw.hex(), "v1_xor_hex")

# =========================================================================
# VECTOR 2: Paradoja de Orwell y Antonimos Yin/Yang + XOR de opuestos
# =========================================================================
orwell_phrases = [
    "warispeace", "freedomisslavery", "ignoranceisstrength",
    "warispeacefreedomisslaveryignoranceisstrength",
    "doublethink", "blackwhite", "whiteblack", "crimethink", "newspeak",
    "bigbrother", "room101", "minitrue", "miniluv", "minipax", "miniplenty",
    "ericblair", "georgeorwell", "1984", "twoplustwoequalsfive", "2+2=5",
]
for p in orwell_phrases:
    test_pw(p, "v2_orwell")

opposite_pairs = [
    ("war", "peace"),
    ("freedom", "slavery"),
    ("ignorance", "strength"),
    ("black", "white"),
    ("white", "black"),
    ("yin", "yang"),
    ("light", "dark"),
    ("red", "blue"),
    ("yellow", "blue"),
    ("half", "betterhalf"),
    ("1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe", "17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa"),
    ("neo", "trinity"),
    ("neo", "lucy"),
    ("duck", "rabbit"),
    ("alpha", "omega"),
    ("beginning", "end"),
    ("firsthint", "lastcommand"),
    ("ourfirsthint", "yourlastcommand"),
    (DBBI, FAED),
]
for w1, w2 in opposite_pairs:
    test_pw(w1 + w2, "v2_opp_concat")
    test_pw(w2 + w1, "v2_opp_rev")
    h1 = hashlib.sha256(w1.encode()).digest()
    h2 = hashlib.sha256(w2.encode()).digest()
    x = xor_bytes(h1, h2)
    test_raw_bytes(x, f"v2_xor:{w1[:8]}^{w2[:8]}")
    test_pw(x.hex(), f"v2_xor_hex:{w1[:8]}^{w2[:8]}")

# =========================================================================
# VECTOR 3: Cuadrado Magico de Lo Shu (10-complemento, 9-complemento, paridad Yin/Yang)
# =========================================================================
# Lo Shu: a=1..i=9 -> opuesto complementario suma 10: a<->i, b<->h, c<->g, d<->f, e<->e
loshu_comp_map = str.maketrans("abcdefghi", "ihgfedcba")
DBBI_LOSHU = DBBI.translate(loshu_comp_map)
FAED_LOSHU = FAED.translate(loshu_comp_map)

print("=== VECTOR 3: ANALISIS LO SHU (COMPLEMENTO A 10 Y A 9) ===")
print("DBBI original (primeros 40):", DBBI[:40])
print("DBBI LoShu    (primeros 40):", DBBI_LOSHU[:40])

test_pw(DBBI_LOSHU, "v3_dbbi_loshu")
test_pw(FAED_LOSHU, "v3_faed_loshu")
test_pw(DBBI + DBBI_LOSHU, "v3_dbbi+loshu")
test_pw(FAED + FAED_LOSHU, "v3_faed+loshu")

# Que pasa si convertimos DBBI_LOSHU y FAED_LOSHU a numeros 1..9 y luego int -> hex -> bytes?
for name, s_ai in [
    ("dbbi_orig", DBBI),
    ("dbbi_loshu10", DBBI_LOSHU),
    ("faed_orig", FAED),
    ("faed_loshu10", FAED_LOSHU),
]:
    num_s = s_ai.translate(str.maketrans("abcdefghi", "123456789"))
    test_pw(num_s, f"v3_{name}_digits")
    val = int(num_s)
    hx = hex(val)[2:]
    if len(hx) % 2 == 1:
        hx = "0" + hx
    raw_b = bytes.fromhex(hx)
    test_raw_bytes(raw_b, f"v3_{name}_int_hex_raw")
    test_pw(hx, f"v3_{name}_int_hex_str")

# Complemento a 9: 9 - d (donde i=9 -> 0) y d - 1 (donde a=1 -> 0)
for name, s_ai in [("dbbi", DBBI), ("faed", FAED)]:
    # 9 - d: a=8, b=7, c=6, d=5, e=4, f=3, g=2, h=1, i=0
    c9 = s_ai.translate(str.maketrans("abcdefghi", "876543210"))
    # d - 1: a=0, b=1, c=2, d=3, e=4, f=5, g=6, h=7, i=8
    dm1 = s_ai.translate(str.maketrans("abcdefghi", "012345678"))
    for subname, digits in [("comp9", c9), ("minus1", dm1), ("base9_to_10", str(int(dm1, 9)))]:
        test_pw(digits, f"v3_{name}_{subname}")
        val = int(digits)
        hx = hex(val)[2:]
        if len(hx) % 2 == 1:
            hx = "0" + hx
        test_raw_bytes(bytes.fromhex(hx), f"v3_{name}_{subname}_hexraw")
        test_pw(hx, f"v3_{name}_{subname}_hexstr")

# Paridad Modulo 2 (Par=0 Yin, Impar=1 Yang y viceversa) sobre DBBI (91), FAED (570), DBBI+FAED (661), y 121 primos / 110
FULL_661 = DBBI + FAED
def is_prime(n):
    if n < 2:
        return False
    for k in range(2, int(n**0.5) + 1):
        if n % k == 0:
            return False
    return True

PRIMES_121 = "".join(FULL_661[i - 1] for i in range(1, len(FULL_661) + 1) if is_prime(i))
# Matriz de 10x11 = primeros 110 o ultimos 110 de PRIMES_121
MAT_110_A = PRIMES_121[:110]
MAT_110_B = PRIMES_121[11:]

for bname, seq in [
    ("dbbi91", DBBI),
    ("faed570", FAED),
    ("full661", FULL_661),
    ("primes121", PRIMES_121),
    ("mat110a", MAT_110_A),
    ("mat110b", MAT_110_B),
]:
    # impar=1, par=0
    bits_odd1 = "".join("1" if (ord(c) - ord("a") + 1) % 2 == 1 else "0" for c in seq)
    bits_even1 = "".join("0" if b == "1" else "1" for b in bits_odd1)
    for pol_name, bstr in [("odd1", bits_odd1), ("even1", bits_even1)]:
        test_pw(bstr, f"v3_mod2_{bname}_{pol_name}")
        # Empaquetar en bytes de 8 bits y 7 bits
        for width in (8, 7):
            chars = [chr(int(bstr[i:i+width], 2)) for i in range(0, len(bstr) - width + 1, width)]
            s_ascii = "".join(chars)
            test_pw(s_ascii, f"v3_mod2_{bname}_{pol_name}_w{width}")

# Cuadrado magico Lo Shu explicito
loshu_seeds = [
    "492357816", "294753618", "816357492", "618753294",
    "dibceghaf", "bihgecfad", "hafcegdib", "fadgecbih",
    "loshu", "magic", "magicsquare", "15", "45",
]
for ls in loshu_seeds:
    test_pw(ls, "v3_loshu_seed")

# =========================================================================
# VECTOR 4: Combinatoria de semillas (r=1..3) + Receta Cosmic de 4 partes con Lo Shu
# =========================================================================
seeds = [
    "yinyang", "yingyang", "1984", "orwell", "doublethink", "blackwhite",
    "room101", "whiterabbit", "alice", "zion", "salphaseion", "salvation",
    "lucy", "betterhalf", "purplepill", "492357816", "dibceghaf",
    "thispassword", "enter", "anstoo", "theone", "ciaobella",
]
for r in range(1, 4):
    for comb in itertools.permutations(seeds, r):
        test_pw("".join(comb), f"v4_perm_r{r}")

# Y probar los candidatos Lo Shu como 'yinyang' en la Ecuacion Maestra de 4 partes!
YBP_LIST = ["yellowblueprimes", "BBBYBBBYBBY", "bbbybbbybby", "11101110110", "0x776", "776", "51923711131723", "2357"]
MSL_LIST = ["matrixsumlist", "6108766549978798108108736759668", "610876654997879", "8108108736759668"]
LW_LIST = ["lastwordsbeforearchichoice", "theone", "ciaobella", "ciaobellao"]
YY_LOSHU = [
    "492357816", "dibceghaf", "246813579", "135792468",
    "bdfhacegi", "acegibdfh", DBBI_LOSHU, FAED_LOSHU,
    "warispeace", "doublethink", "blackwhite",
]
for ybp, msl, lw, yy in itertools.product(YBP_LIST, MSL_LIST, LW_LIST, YY_LOSHU):
    for sep in ("", " "):
        test_pw(sep.join([ybp, msl, lw, yy]), "v4_cosmic_loshu")

print(f"Total strings probados: {len(tested_str)} | Total raw_bytes probados: {len(tested_bytes)} ({len(tested_bytes)*8} desencripciones AES) | Hits: {hits}")

