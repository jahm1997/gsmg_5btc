# -*- coding: utf-8 -*-
"""
Experimento 82: Frente 2 - Ataque Exhaustivo a p32_trailing (ct_p32_trailing.txt, 80 bytes)
Salt: b45a5e3d827593ca
Evaluacion profunda de:
- Claves de ajedrez y tablero 14-columnas ('sad board as wide as the first one seen')
- Frases y terminos del discurso del Arquitecto (Reinserting the prime basics, 23/16/7, Ciao Bella O)
- FEN de ajedrez de Fase 2 (B5KR/1r5B/2R52b4E...) y movimientos
- Huecos rellenados de Matrix (Why am I here, Wake up Neo, The Matrix has you)
- Digitos VIC (149 digitos fwd/rev) y texto M91 ('HALF and BETTER HALF')
- KDF: EVP md5 y sha256 con OpenSSL AES-256-CBC.
"""
import base64
import hashlib
from itertools import product
from pathlib import Path
from Crypto.Cipher import AES

BASE_DIR = Path("puzzles/gsmg_5btc")
raw_p32 = base64.b64decode((BASE_DIR / "ct_p32_trailing.txt").read_text().strip())
SALT = raw_p32[8:16]
CT = raw_p32[16:]

print(f"Objetivo p32_trailing: Salt={SALT.hex()}, CT={len(CT)} bytes (5 bloques)")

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

tested = set()
hits = 0

def check_decrypt(pwb: bytes, label: str):
    global hits
    if not pwb or pwb in tested:
        return
    tested.add(pwb)
    for kdf_name, kdf_fn in [("md5", evp_md5), ("sha256", evp_sha256)]:
        key, iv = kdf_fn(pwb, SALT)
        pt = AES.new(key, AES.MODE_CBC, iv).decrypt(CT)
        pad = pt[-1]
        if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
            body = pt[:-pad]
            pr = sum(32 <= x < 127 or x in (9, 10, 13) for x in body) / max(1, len(body))
            if pr >= 0.65:
                print(f"\n[¡¡¡BINGO EN P32_TRAILING!!!] KDF={kdf_name} | {label}")
                print(f"Texto Descifrado ({len(body)} bytes): {body}")
                hits += 1

def try_all_modes(s: str, label: str):
    if not s: return
    b = s.encode("utf-8")
    h_hex = hashlib.sha256(b).hexdigest().encode("ascii")
    h_raw = hashlib.sha256(b).digest()
    h2_hex = hashlib.sha256(h_hex).hexdigest().encode("ascii")
    h2_raw = hashlib.sha256(h_raw).digest()
    check_decrypt(b, f"{label}:raw")
    check_decrypt(h_hex, f"{label}:sha_hex")
    check_decrypt(h_raw, f"{label}:sha_raw")
    check_decrypt(h2_hex, f"{label}:sha2_hex")
    check_decrypt(h2_raw, f"{label}:sha2_raw")

# 1. Acertijo del Tablero y Ajedrez
board_riddles = [
    "Raising the stakes without extra chances of winning. A fubcd-king & oracle-queen, thingky mvps, on a sad board but as wide as the first one seen.",
    "Raising the stakes without extra chances of winning",
    "A fubcd-king & oracle-queen, thingky mvps, on a sad board but as wide as the first one seen",
    "A fubcd-king & oracle-queen",
    "thingky mvps",
    "on a sad board but as wide as the first one seen",
    "a sad board but as wide as the first one seen",
    "sad board but as wide as the first one seen",
    "sad board",
    "sadboard",
    "fubcd-king", "fubcdking",
    "oracle-queen", "oraclequeen",
    "fubcd", "oracle",
    "raisingthestakeswithoutextrachancesofwinning",
    "afubcdkingandoraclequeenthingkymvpsonsadboardbutaswideasthefirstoneseen",
    "afubcdkingoraclequeenthingkymvpsonsadboardbutaswideasthefirstoneseen",
]
for br in board_riddles:
    try_all_modes(br, "riddle")
    try_all_modes(br.lower(), "riddle_low")
    try_all_modes(br.upper(), "riddle_up")

# 2. Alfabeto VIC y su geometria 14x2
VIC_28 = "FUBCDORA.LETHINGKYMVPS.JQZXW"
try_all_modes(VIC_28, "vic_alphabet")
try_all_modes(VIC_28.lower(), "vic_alphabet_low")
ROW1 = VIC_28[:14] # FUBCDORA.LETHI
ROW2 = VIC_28[14:] # NGKYMVPS.JQZXW
try_all_modes(ROW1, "vic_row1")
try_all_modes(ROW2, "vic_row2")
try_all_modes(ROW1 + ROW2, "vic_rows_concat")
try_all_modes(ROW2 + ROW1, "vic_rows_rev")
cols_14 = "".join(ROW1[c] + ROW2[c] for c in range(14))
try_all_modes(cols_14, "vic_cols")
try_all_modes(cols_14.lower(), "vic_cols_low")

# 3. Frases de The Matrix (huecos de Phase 3.2)
matrix_blanks = [
    "why", "Why", "WHY",
    "neo", "Neo", "NEO",
    "Why am I here", "why am i here", "whyamihere",
    "Wake up, Neo", "Wake up Neo", "wakeupneo",
    "Wake up, you", "Wake up you", "wakeupleyou",
    "The Matrix has you", "the matrix has you", "thematrixhasyou",
    "Follow the white rabbit", "follow the white rabbit", "followthewhiterabbit",
    "white rabbit", "whiterabbit",
    "One for one, four for one", "one for one four for one", "oneforonefourforone",
    "1141", "cp1141", "ebcdic", "ebcdic1141",
    "beautiful strategic position", "beautifulstrategicposition",
    "strategic position", "strategicposition",
    "beaufort", "Beaufort",
]
for mb in matrix_blanks:
    try_all_modes(mb, "matrix_blank")

# 4. Claves del Discurso del Arquitecto
archi_phrases = [
    "ciaobellao", "ciaobella", "CIAO BELLA O", "CIAOBELLAO", "CIAO BELLA",
    "theone", "THE ONE", "the one", "youretheone", "you are the one",
    "ireallyhopeyouretheoneciaobellao",
    "goodluckneverthelessireallyhopeyouretheoneciaobellao",
    "reinserting the prime basics", "reinsertingtheprimebasics", "prime basics", "primebasics",
    "return to the source codes", "returntothesourcecodes", "source codes", "sourcecodes",
    "twentythreecipherssixteenencryptionsandorsevenintertwinedpasswords",
    "twentythreeciphers", "sixteenencryptions", "sevenintertwinedpasswords",
    "23 16 7", "23167", "twentythree", "sixteen", "seven",
    "worthhundredfourtyoftheinvestment", "hundredfourty", "hundred fourty", "140", "104",
    "denialisthemostpredictableofallhumanresponses",
    "exceedinglyefficientatit",
]
for ap in archi_phrases:
    try_all_modes(ap, "archi_phrase")
    try_all_modes(ap.lower(), "archi_phrase_low")

# 5. La FEN y ajedrez de Fase 2
chess_cands = [
    "B5KR/1r5B/2R52b4E/8/8/8/8",
    "b5kr/1r5b/2r52b4e/8/8/8/8",
    "B5KR", "1r5B", "2R52b4E",
    "king", "queen", "fubcdking", "oraclequeen",
    "sad", "sad board", "SAD", "1914", "19 1 4",
]
for cc in chess_cands:
    try_all_modes(cc, "chess")

# 6. M91 y la tira de 149 digitos VIC
DIGITS_149 = "15165943121972409169171213758951813141543131412428154191312181219433121171617137149110916631213131281491109166131412199114371612126021664313711154112"
M91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"
try_all_modes(DIGITS_149, "digits_149")
try_all_modes(DIGITS_149[::-1], "digits_149_rev")
try_all_modes(M91, "m91")
try_all_modes(M91.lower(), "m91_low")
try_all_modes("HALF AND BETTER HALF", "half_and_better_half")
try_all_modes("halfandbetterhalf", "halfandbetterhalf")
try_all_modes("theyalsoneedfundstolive", "theyalsoneedfundstolive")
try_all_modes("fundstolive", "fundstolive")

print(f"Total candidatos probados en Frente 2 (p32_trailing): {len(tested)} ({len(tested)*2} descifrados AES) | Hits: {hits}")

