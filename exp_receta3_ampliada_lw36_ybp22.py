import base64
import hashlib
import itertools
import math
import time
from collections import Counter
from Crypto.Cipher import AES

# === 1. LAS 3 ESCRITURAS LIMPIAS DE matrixsumlist ===
MSL_ROWS = [6, 10, 8, 7, 6, 6, 5, 4, 9, 9, 7, 8, 7, 9]
MSL_COLS = [8, 10, 8, 10, 8, 7, 3, 6, 7, 5, 9, 6, 6, 8]
MSL_ALL  = MSL_ROWS + MSL_COLS

MSL_NAIVE = "".join(map(str, MSL_ALL))                      # 6108766549978798108108736759668
MSL_02D   = "".join(f"{x:02d}" for x in MSL_ALL)            # 06100807...
MSL_B15   = "".join("a" if x == 10 else str(x) for x in MSL_ALL)  # 6a8766...
MSL_LIST  = [MSL_NAIVE, MSL_02D, MSL_B15]

# === 2. LAS 22 FORMAS PRINCIPALES DE yellowblueprimes ===
Y_PRIMES = [11, 23, 29, 47, 61, 67, 73, 79, 89]
B_PRIMES = [2, 3, 5, 7, 13, 17, 19, 31, 37, 41, 43, 53, 59, 71, 83]
SP_Y     = [23, 31, 47, 127]
SP_B     = [7, 71, 79, 103, 151, 167, 191]

YBP_LIST = [
    "479484", "484479", "479 484", "484 479", "479,484", "479-484",
    "963", "231836", "5",
    "".join(map(str, Y_PRIMES)) + "".join(map(str, B_PRIMES)),
    "".join(map(str, B_PRIMES)) + "".join(map(str, Y_PRIMES)),
    "".join(map(str, sorted(Y_PRIMES + B_PRIMES))),
    "228769", "769228", "997",
    "".join(map(str, SP_Y)) + "".join(map(str, SP_B)),
    "".join(map(str, sorted(SP_Y + SP_B))),
    "0x750ec", "750ec", "0x1df0x1e4", "1df1e4",
    "bhgfceebabbbbgaebhhffcci",
]

# === 3. LAS 36 VARIANTES DE lastwordsbeforearchichoice ===
# Cortes exactos del final del monólogo Beaufort (Fase 3.2) + frases antes de la elección en Matrix Reloaded
LW_LIST = [
    # Variantes directas del cierre del monólogo (Fase 3.2)
    "ciaobellao", "ciaobella", "ciao bella o", "ciao bella", "bellao", "ciao",
    "investmentciaobellao", "oftheinvestmentciaobellao",
    "worthhundredfourtyoftheinvestmentciaobellao",
    "worthhundredfourtyoftheinvestment", "hundredfourtyoftheinvestment",
    "oftheinvestment", "theinvestment", "investment",
    "hundredfourty", "worthhundredfourty", "140",
    "momentoftruth", "themomentoftruth", "atlasttothemomentoftruth",
    "oneforonefourforone", "oneforone", "fourforone",
    # Frases canónicas justo antes de "choice" / elección de puerta en The Matrix Reloaded
    "theproblemischoice", "theproblemis", "problemis", "choice",
    "therearetwodoors", "twodoors", "whichdoorwillyouchoose", "whichdoor",
    "thechoiceisalreadybeemade", "hope", "denial",
    "yourselfself", "extinctionoftheentirenessofyourselfself",
]

# === 4. KDF + DESCIFRADO + ORÁCULO NO-TEXTO ===
def evp_kdf(pw_bytes: bytes, salt: bytes, md: str):
    h = hashlib.sha256 if md == "sha256" else hashlib.md5
    d, out = b"", b""
    while len(out) < 48:
        d = h(d + pw_bytes + salt).digest()
        out += d
    return out[:32], out[32:48]

def decrypt_openssl(blob: bytes, pw: str, md: str):
    salt, ct = blob[8:16], blob[16:]
    key, iv = evp_kdf(pw.encode("utf-8"), salt, md)
    pt = AES.new(key, AES.MODE_CBC, iv).decrypt(ct)
    pad = pt[-1]
    if pad < 1 or pad > 16 or pt[-pad:] != bytes([pad]) * pad:
        return None
    return pt[:-pad]

MAGICS = (
    b"\x89PNG\r\n\x1a\n", b"GIF87a", b"GIF89a", b"\xff\xd8\xff",
    b"%PDF-", b"PK\x03\x04", b"\x1f\x8b\x08", b"Salted__"
)

def is_hit(pt: bytes):
    if not pt:
        return None
    for m in MAGICS:
        if pt.startswith(m):
            return f"MAGIC:{m!r}"
    max_run = cur = 0
    for b in pt:
        if 32 <= b <= 126 or b in (9, 10, 13):
            cur += 1
            if cur > max_run:
                max_run = cur
        else:
            cur = 0
    if max_run >= 24:
        return f"RUN:{max_run}"
    n = len(pt)
    counts = Counter(pt)
    ent = -sum((c / n) * math.log2(c / n) for c in counts.values())
    if (n >= 1000 and ent < 6.8) or (n >= 64 and len(counts) <= 16):
        return f"LOW_ENT:{ent:.2f}/uniq={len(counts)}"
    return None

def load_b64(path: str) -> bytes:
    with open(path, "r", encoding="utf-8") as f:
        return base64.b64decode("".join(f.read().split()))

def make_control(pw_plain: str) -> bytes:
    pw_hex = hashlib.sha256(pw_plain.encode()).hexdigest()
    salt = b"87654321"
    key, iv = evp_kdf(pw_hex.encode(), salt, "sha256")
    msg = b"CTRL_MIXTO_\x00\xfe\xff" + b"Valid plaintext run for GSMG 3-ingredient test!"
    pad = 16 - (len(msg) % 16)
    ct = AES.new(key, AES.MODE_CBC, iv).encrypt(msg + bytes([pad]) * pad)
    return b"Salted__" + salt + ct

# === 5. EJECUCIÓN PRINCIPAL ===
def main():
    t0 = time.time()
    targets = {
        "ct_cosmic":       load_b64("ct_cosmic.txt"),
        "ct_salphaseion":  load_b64("ct_salphaseion.txt"),
        "ct_p32_trailing": load_b64("ct_p32_trailing.txt"),
    }

    # Control positivo plantado dentro del mismo espacio de recetas
    ctrl_lw = "__CTRL_LW__"
    lw_all = list(LW_LIST)
    lw_all.insert(len(lw_all) // 2, ctrl_lw)
    targets["__CONTROL__"] = make_control(f"479484{MSL_NAIVE}{ctrl_lw}")

    # Construir recetas únicas:
    # - Orden canónico (YBP, MSL, LW) para los 3 MSL y separadores "" y " "
    # - Las 6 permutaciones completas para MSL_NAIVE sin separador
    recipes = []
    for y in YBP_LIST:
        for lw in lw_all:
            for m in MSL_LIST:
                recipes.append(f"{y}{m}{lw}")
                recipes.append(f"{y} {m} {lw}")
            for perm in itertools.permutations((y, MSL_NAIVE, lw)):
                recipes.append("".join(perm))
    recipes = list(dict.fromkeys(recipes))

    print(f"YBP={len(YBP_LIST)} | MSL={len(MSL_LIST)} | LW={len(lw_all)} | Recetas únicas={len(recipes):,}")

    ops = 0
    pad_ok = 0
    ctrl_seen = False

    for r in recipes:
        h_hex = hashlib.sha256(r.encode("utf-8")).hexdigest()
        for pw in (h_hex, r):
            for md in ("sha256", "md5"):
                for name, blob in targets.items():
                    ops += 1
                    pt = decrypt_openssl(blob, pw, md)
                    if pt is None:
                        continue
                    pad_ok += 1
                    reason = is_hit(pt)
                    if reason:
                        if name == "__CONTROL__":
                            ctrl_seen = True
                        else:
                            print(f"\n[!!! HIT REAL !!!] {name} | md={md} | {reason}")
                            print(f"  receta = {r!r}")
                            print(f"  pw     = {pw!r}")
                            print(f"  pt     = {pt[:140]!r}\n")

    dt = time.time() - t0
    print(f"FIN en {dt:.1f}s | Ops AES: {ops:,} | padding-ok: {pad_ok} (azar~{ops/256:.0f}) | Control visto: {ctrl_seen}")

if __name__ == "__main__":
    main()
