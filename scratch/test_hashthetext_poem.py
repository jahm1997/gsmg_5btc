import hashlib
import base64
from pathlib import Path
from Crypto.Cipher import AES

BASE_DIR = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
import sys
sys.path.append(str(BASE_DIR))
from gsmg_oracle import evaluar_candidato_aes, cargar_4_candados

candados = cargar_4_candados(str(BASE_DIR))

# Poem text variants
poem_lines = [
    "Roses are White but often Red.",
    "Yellow has a number and so does Blue.",
    "Go back to the first puzzle piece without further ado.",
    "It might have shown you only one door, beware that the rabbits nest may contain a whole lot more.",
    "Hush hush."
]

poem_full_crlf = "\r\n".join(poem_lines)
poem_full_lf = "\n".join(poem_lines)
poem_no_punct = "Roses are White but often Red Yellow has a number and so does Blue Go back to the first puzzle piece without further ado It might have shown you only one door beware that the rabbits nest may contain a whole lot more Hush hush"
poem_lower = poem_no_punct.lower()
poem_compact = poem_lower.replace(" ", "")

first_piece_text = "GSMG.IO 5 BTC PUZZLE CHALLENGE 1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe"
first_hint_msg = "5ac407837447fba24ba2802e4d1e9aecb4580aa29fef1088cc387c180b746f75"
first_hint_pw = "theflowerblossomsthroughwhatseemstobeaconcretesurface"

cands = [
    # Poem variants
    poem_full_crlf, poem_full_lf, poem_no_punct, poem_lower, poem_compact,
    # Individual lines of the poem
    *poem_lines,
    *[l.lower() for l in poem_lines],
    *[l.replace(" ", "").lower() for l in poem_lines],
    # With HASHTHETEXT
    "HASHTHETEXT", "hashthetext", "hashthetext " + poem_compact,
    # First puzzle piece
    first_piece_text, first_piece_text.lower(), first_piece_text.replace(" ", ""),
    # First hint hash / pw
    first_hint_msg, first_hint_pw,
    # "our first hint is your last command"
    "our first hint is your last command",
    "ourfirsthintisyourlastcommand",
    "four first hint is your last command",
    "fourfirsthintisyourlastcommand",
]

# Generate passphrases
test_pws = []
for c in cands:
    b = c.encode('utf-8')
    test_pws.append((c[:30], b))
    # sha256 hex
    h = hashlib.sha256(b).hexdigest().encode('ascii')
    test_pws.append(("sha256_hex_" + c[:20], h))
    # sha256 raw
    test_pws.append(("sha256_raw_" + c[:20], hashlib.sha256(b).digest()))
    # double sha256 hex
    h2 = hashlib.sha256(hashlib.sha256(b).digest()).hexdigest().encode('ascii')
    test_pws.append(("hash256_hex_" + c[:20], h2))

print(f"Total test passphrases: {len(test_pws)}")

hits = 0
for target_name, ct in candados.items():
    for desc, pw in test_pws:
        for md in ["sha256", "md5"]:
            res = evaluar_candidato_aes(ct, pw, md=md)
            if res and res.get("accepted"):
                print(f"🎉 HIT en {target_name}! {desc} ({md}): {res}")
                hits += 1

print(f"Total hits: {hits}")
