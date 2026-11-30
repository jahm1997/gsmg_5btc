# -*- coding: utf-8 -*-
"""
Experimento 12:
1. Investigacion de la "Theory of Everything" / "# X 2 S H 4 Y 0 Q B 15 #" (Hint 2021-02-12, 2023-01-12, 2023-01-25):
   - El creador dijo el 2023-01-12:
     * "Focussing on the theory of everything is also still a valid path to reaching the private key."
     * "At least higher than sqrt(-1)."
     * "An imaginary puzzle would."
     * Y el 2023-01-25 publico: "42"
   - En Phase 2.1 teniamos la ecuacion:
     # X 2 S H 4 Y 0 Q B 15 #
     con S=32, H=42 (o -42), Q=82, B=25 (o -16, o 16, o 26, porque |5 - i|^2 = 26, o (5i - i)^2 = -16, y "higher than sqrt(-1)"!).
   - Ademas, en el resumen de 2021-02-12 se destaco: "#..# wasnt used."
2. Investigacion de `salph_inner` ("shabef our first hint is your last command [BLOB] enter [BLOB] shabef anstoo")
   y `p32_trailing` ("A fubcd-king & oracle-queen, thingky mvps, on a sad board but as wide as the first one seen").
"""
import base64
import hashlib
import itertools
from pathlib import Path
from Crypto.Cipher import AES

BASE_DIR = Path("puzzles/gsmg_5btc")

BLOBS = {}
for name, fname in [
    ("p32_trailing", "ct_p32_trailing.txt"),
    ("salph_inner", "ct_salphaseion.txt"),
    ("urlblob", "ct_urlblob.txt"),
    ("cosmic", "ct_cosmic.txt"),
]:
    raw = base64.b64decode((BASE_DIR / fname).read_text().strip())
    BLOBS[name] = (raw[8:16], raw[16:])

def evp_md5(password_bytes: bytes, salt: bytes):
    d = b""
    prev = b""
    while len(d) < 48:
        prev = hashlib.md5(prev + password_bytes + salt).digest()
        d += prev
    return d[:32], d[32:48]

def evp_sha256(password_bytes: bytes, salt: bytes):
    d1 = hashlib.sha256(password_bytes + salt).digest()
    d2 = hashlib.sha256(d1 + password_bytes + salt).digest()
    return d1, d2[:16]

tested = set()
hits = 0

def test_pw(s: str, label: str):
    global hits
    if s is None or s in tested:
        return
    tested.add(s)
    b_utf8 = s.encode("utf-8", errors="ignore")
    h1 = hashlib.sha256(b_utf8).hexdigest().encode("ascii")
    h2 = hashlib.sha256(h1).hexdigest().encode("ascii") # doble shabef!
    h1_raw = hashlib.sha256(b_utf8).digest()
    h2_raw = hashlib.sha256(h1_raw).digest()

    for kdf_name, kdf_fn in [("md5", evp_md5), ("sha256", evp_sha256)]:
        for mode, pwb in [
            ("ascii", b_utf8),
            ("sha1_hex", h1),
            ("sha2_hex", h2),
            ("sha1_raw", h1_raw),
            ("sha2_raw", h2_raw),
        ]:
            for bname, (salt, ct) in BLOBS.items():
                key, iv = kdf_fn(pwb, salt)
                pt = AES.new(key, AES.MODE_CBC, iv).decrypt(ct)
                pad = pt[-1]
                if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
                    body = pt[:-pad]
                    pr = sum(32 <= b < 127 or b in (9, 10, 13) for b in body) / max(1, len(body))
                    if pr >= 0.65:
                        print(f"[!!! AES HIT !!!] {bname} | {label} (kdf={kdf_name}, mode={mode}): '{s[:80]}' -> {body[:100]}")
                        hits += 1

print("=== 1. ATAQUE A LA ECUACION '# X 2 S H 4 Y 0 Q B 15 #' Y 'THEORY OF EVERYTHING' / '42' ===")
# En Phase 2.1:
# # X 2 S H 4 Y 0 Q B 15 #
# S = 32
# H = 42 o -42
# Q = 82 (o 28, o qwertyuiop)
# B = ((BV80605001911AP) - (sqrt(-1)))^2
# Variantes de B ("higher than sqrt(-1)"):
# 25, -16, 16, 26, -24, 24, 36, -36
S_VALS = ["32"]
H_VALS = ["42", "-42"]
Q_VALS = ["82", "28"]
B_VALS = ["25", "-16", "16", "26", "24", "-24", "36", "-36", "9", "4"]

for s_v, h_v, q_v, b_v in itertools.product(S_VALS, H_VALS, Q_VALS, B_VALS):
    # Con espacios y sin espacios, con # y sin #, normal e invertido ("put it in the worst gear" = reverse)
    forms = [
        f"# X 2 {s_v} {h_v} 4 Y 0 {q_v} {b_v} 15 #",
        f"#X2{s_v}{h_v}4Y0{q_v}{b_v}15#",
        f"X 2 {s_v} {h_v} 4 Y 0 {q_v} {b_v} 15",
        f"X2{s_v}{h_v}4Y0{q_v}{b_v}15",
        f"2{s_v}{h_v}40{q_v}{b_v}15",
    ]
    for f in forms:
        test_pw(f, "eq_hash")
        test_pw(f[::-1], "eq_hash_rev")
        test_pw(f.lower(), "eq_hash_low")
        test_pw(f[::-1].lower(), "eq_hash_rev_low")

# Coordenadas decodificadas de SafeNet y variantes de "Theory of Everything":
coords_and_toe = [
    "# 51 52 28 0 Y 4 24 23 2 X #",
    "#5152280Y424232X#",
    "5152280Y424232X",
    "5152280424232",
    "51°52'28.0\"N 4°24'23.2\"E",
    "51° 52' 28.0\" N, 4° 24' 23.2\" E",
    "# 51 61- 28 0 Y 4 24 23 2 X #",
    "# 51 -16 28 0 Y 4 24 23 2 X #",
    "42",
    "theoryofeverything",
    "thetheoryofeverything",
    "answertoonlythispuzzlebutnothingelse",
    "answertotheultimatequestionoflifetheuniverseandeverything",
    "theanswertotheultimatequestionoflifetheuniverseandeverything",
    "hitchhikersguidetothegalaxy",
    "thehitchhikersguidetothegalaxy",
    "douglasadams",
    "deepthought",
]
for c in coords_and_toe:
    test_pw(c, "toe_cand")
    test_pw(c.lower().replace(" ", ""), "toe_cand_clean")

# ¿Y si en la contraseña de 7 partes de Phase 2 reemplazamos o agregamos la ecuacion #..#?
P2_BASE = "causalitySafenetLunaHSM111100x736B6E616220726F662074756F6C69616220646E6F63657320666F206B6E697262206E6F20726F6C6C65636E61684320393030322F6E614A2F33302073656D695420656854B5KR/1r5B/2R5/2b1p1p1/2P1k1P1/1p2P2p/1P2P2P/3N1N2 b - - 0 1"
# ¡Espera! ¿Recuerdas la trampa del reloj de medio movimiento en el FEN de ajedrez (0 1 vs 1 1)?
# El walkthrough dijo: "any engine or FEN tool will emit `... b - - 1 1`".
# ¿Que pasa si la "otra puerta" ("another door") es usar `1 1` en el FEN, o `givetit` en Phase 3 (`giveit = givetit` del 2019-05-17)?
print("=== 2. PROBANDO VARIANTES DE LA 'OTRA PUERTA' (FEN '1 1', 'givetit', Y SALPHASEION COMMANDS) ===")
other_door_cands = [
    P2_BASE.replace("0 1", "1 1"),
    "jacquefrescogivetitjustonesecondheisenbergsuncertaintyprinciple",
    "jacquefrescogivetitjustonesecondheisenberguncertaintyprinciple",
    "jacquefrescogiveitjustonesecondheisenberguncertaintyprinciple",
    "GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe\n",
    "GSMGIO5BTCPUZZLECHALLENGE",
    "1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe",
    "17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa",
    "theseedisplanted",
    "gsmg.io/theseedisplanted",
    "followthewhiterabbit",
    "hashthetext",
    "HASHTHETEXT",
]
for od in other_door_cands:
    test_pw(od, "other_door")

# ==============================================================================
# 3. ATAQUE EXHAUSTIVO A `salph_inner` CON SU PROPIO TEXTO ENVOLVENTE
# ==============================================================================
# En la sopa SalPhaseIon:
#   z agda (lastwordsbeforearchichoice)
#   z cfob (thispassword)
#   z shabef our first hint is your last command [BLOB_PART_1] z [enter] [BLOB_PART_2] shabef anstoo
# Y los 4 tokens decodificados:
#   matrixsumlist, lastwordsbeforearchichoice, thispassword, enter
# Y el texto literal:
#   ourfirsthintisyourlastcommand, fourfirsthintisyourlastcommand, shabef, anstoo, shabefanstoo
# Y el "primer hint" del creador:
#   1) 2019-04-20 / Phase 0: "Follow the white rabbit." / "followthewhiterabbit"
#   2) 2019-04-22: "5ac407837447fba24ba2802e4d1e9aecb4580aa29fef1088cc387c180b746f75" / "a sticker" / "asticker"
#   3) 2019-05-17: "giveit = givetit" / "givetit"
#   4) 2020-01-14: "Roses are White but often Red. Yellow has a number and so does Blue. Go back to the first puzzle piece without further ado. It might have shown you only one door, beware that the rabbits nest may contain a whole lot more. Hush hush."
#   5) "salphaseion" / "salvation" / "SalPhaseIon" / "Cosmic Duality" / "cosmicduality"
print("=== 3. ATAQUE EXHAUSTIVO A `salph_inner` (FIRST HINT / LAST COMMAND / THISPASSWORD / ENTER / ANSTOO) ===")

FIRST_HINTS = [
    "",
    "followthewhiterabbit",
    "Follow the white rabbit.",
    "Follow the white rabbit",
    "theseedisplanted",
    "gsmg.io/theseedisplanted",
    "GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe",
    "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32",
    "5ac407837447fba24ba2802e4d1e9aecb4580aa29fef1088cc387c180b746f75",
    "asticker",
    "a sticker",
    "givetit",
    "giveit=givetit",
    "giveit = givetit",
    "rosesarewhitebutoftenredyellowhasanumberandsodoesbluegobacktothefirstpuzzlepiecewithoutfurtheradoitmighthaveshownyouonlyonedoorbewarethattherabbitsnestmaycontainawholelotmorehushhush",
    "rosesarewhitebutoftenredyellowhasanumberandsodoesbluegobacktothefirstpuzzlepiecewithoutfurtheradoitmighthaveshownyouonlyonedoorbewarethattherabbitsnestmaycontainawholelotmorehushhushgoodluck",
    "rosesarewhitebutoftenred",
    "yellowhasanumberandsodoesblue",
    "gobacktothefirstpuzzlepiecewithoutfurtherado",
    "hushhush",
    "ourfirsthintisyourlastcommand",
    "fourfirsthintisyourlastcommand",
    "our first hint is your last command",
    "four first hint is your last command",
    "hashthetext",
    "HASHTHETEXT",
    "salphaseion",
    "SalPhaseIon",
    "salphation",
    "salvation",
    "cosmicduality",
    "CosmicDuality",
    "globallysupportingmygeneration",
    "purplepill",
    "infrared",
]

SOUP_TOKENS = [
    "",
    "thispassword",
    "enter",
    "thispasswordenter",
    "enterthispassword",
    "anstoo",
    "shabef",
    "shabefanstoo",
    "lastwordsbeforearchichoice",
    "matrixsumlist",
    "lastwordsbeforearchichoicethispassword",
    "lastwordsbeforearchichoicethispasswordenter",
    "matrixsumlistlastwordsbeforearchichoicethispasswordenter",
    "matrixsumlistlastwordsbeforearchichoicethispasswordenteranstoo",
    "theone",
    "ciaobellao",
    "ciaobella",
]

for fh in FIRST_HINTS:
    test_pw(fh, "first_hint")
    for st in SOUP_TOKENS:
        if fh or st:
            test_pw(fh + st, "fh_st")
            test_pw(st + fh, "st_fh")
            test_pw(f"{fh} {st}".strip(), "fh_sp_st")
            test_pw(f"{st} {fh}".strip(), "st_sp_fh")

print(f"\nTotal candidatos unicos probados en Experimento 12: {len(tested)} | Hits AES: {hits}")

