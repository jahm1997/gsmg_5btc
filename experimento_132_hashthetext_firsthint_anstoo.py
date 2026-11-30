import hashlib
import binascii
import base64
from Crypto.Cipher import AES
from Crypto.Util.Padding import unpad

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"
def load_oracle(fn):
    with open(f"{BASE_DIR}\\{fn}", 'rb') as f:
        d = f.read().strip()
    return base64.b64decode(d)

salph_raw = load_oracle("ct_salphaseion.txt")
salt_salph, ct_salph = salph_raw[8:16], salph_raw[16:]

p32_raw = load_oracle("ct_p32_trailing.txt")
salt_p32, ct_p32 = p32_raw[8:16], p32_raw[16:]

cosmic_raw = load_oracle("ct_cosmic.txt")
salt_cosmic, ct_cosmic = cosmic_raw[8:16], cosmic_raw[16:]

def test_key(target_name, salt, ct, key_candidate, desc=""):
    for kdf in ['md5', 'sha256']:
        d = b''
        d_i = b''
        b_cand = key_candidate if isinstance(key_candidate, bytes) else key_candidate.encode('utf-8', errors='ignore')
        while len(d) < 48:
            h = hashlib.md5() if kdf == 'md5' else hashlib.sha256()
            h.update(d_i + b_cand + salt)
            d_i = h.digest()
            d += d_i
        k = d[:32]
        iv = d[32:48]
        cipher = AES.new(k, AES.MODE_CBC, iv)
        try:
            pt = cipher.decrypt(ct)
            pt_un = unpad(pt, AES.block_size)
            printable = sum(1 for b in pt_un if 32 <= b <= 126 or b in (10, 13))
            ratio = printable / len(pt_un)
            print(f"[{target_name}] KDF={kdf} | Ratio={ratio:.2f} | Key='{key_candidate[:40]}' | Desc={desc}")
            if ratio > 0.65:
                print(f"*** CRACK REAL EN [{target_name}] ***")
                print(f"  Plaintext: {repr(pt_un)}")
                return True
        except:
            pass
    return False

# Pistas y respuestas
first_hint_poem = (
    "Roses are White but often Red.\n"
    "Yellow has a number and so does Blue.\n"
    "Go back to the first puzzle piece without further ado.\n\n"
    "It might have shown you only one door, beware that the rabbits nest may contain a whole lot more.\n\n"
    "Hush hush."
)

poem_single_line = "Roses are White but often Red. Yellow has a number and so does Blue. Go back to the first puzzle piece without further ado. It might have shown you only one door, beware that the rabbits nest may contain a whole lot more. Hush hush."
poem_no_punct = "roses are white but often red yellow has a number and so does blue go back to the first puzzle piece without further ado it might have shown you only one door beware that the rabbits nest may contain a whole lot more hush hush"
poem_stripped = "rosesarewhitebutoftenredyellowhasanumberandsodoesbluegobacktothefirstpuzzlepiecewithoutfurtheradoitmighthaveshownyouonlyonedoorbewarethattherabbitsnestmaycontainawholelotmorehushhush"

# Respuestas conocidas
answers = [
    "theseedisplanted",
    "theflowerblossomsthroughwhatseemstobeaconcretesurface",
    "theflowerblossoms",
    "causality",
    "THEMATRIXHASYOU",
    "thematrixhasyou",
    "HALFANDBETTERHALF",
    "halfandbetterhalf",
    "enter",
    "thispassword",
    "theone",
    "ciaobella",
    "ciaobellao",
]

# Hashes de la primera pista
first_hints = [
    first_hint_poem,
    poem_single_line,
    poem_no_punct,
    poem_stripped,
    "Roses are White but often Red.",
    "rosesarewhitebutoftenred",
    "Yellow has a number and so does Blue.",
    "yellowhasanumberandsodoesblue",
    "Go back to the first puzzle piece without further ado.",
    "gobacktothefirstpuzzlepiecewithoutfurtherado",
    "gobacktothefirstpuzzlepiece",
    "It might have shown you only one door, beware that the rabbits nest may contain a whole lot more.",
    "bewarethattherabbitsnestmaycontainawholelotmore",
    "therabbitsnestmaycontainawholelotmore",
    "Hush hush.",
    "hushhush",
    # Hash 225 original
    "5ac407837447fba24ba2802e4d1e9aecb4580aa29fef1088cc387c180b746f75",
]

candidates = []

# Probar sha256(first_hint)
for fh in first_hints:
    h_fh = hashlib.sha256(fh.encode()).hexdigest()
    candidates.append((h_fh, f"sha_fh_{fh[:15]}"))
    # doble sha256 (shabef shabef)
    h_h_fh = hashlib.sha256(h_fh.encode()).hexdigest()
    candidates.append((h_h_fh, f"dsha_fh_{fh[:15]}"))

# Probar sha(first_hint) + sha(ans) -> shabef anstoo!
for fh in ["Roses are White but often Red.", poem_stripped, "5ac407837447fba24ba2802e4d1e9aecb4580aa29fef1088cc387c180b746f75"]:
    h_fh = hashlib.sha256(fh.encode()).hexdigest()
    for ans in answers:
        h_ans = hashlib.sha256(ans.encode()).hexdigest()
        # Varios combinadores
        candidates.append((f"{h_fh}{h_ans}", f"fh_ans_{ans[:10]}"))
        candidates.append((f"{h_ans}{h_fh}", f"ans_fh_{ans[:10]}"))
        candidates.append((hashlib.sha256(f"{h_fh}{h_ans}".encode()).hexdigest(), f"sha_fh_ans_{ans[:10]}"))
        candidates.append((f"{fh}{ans}", f"raw_fh_ans_{ans[:10]}"))
        candidates.append((hashlib.sha256(f"{fh}{ans}".encode()).hexdigest(), f"sha_raw_fh_ans_{ans[:10]}"))

print(f"Total candidatos de 'our first hint is your last command' + 'anstoo': {len(candidates)}")

hits = 0
for cand, desc in candidates:
    if test_key("salph_inner", salt_salph, ct_salph, cand, desc): hits += 1
    if test_key("p32", salt_p32, ct_p32, cand, desc): hits += 1

print(f"\nAciertos totales: {hits}")

