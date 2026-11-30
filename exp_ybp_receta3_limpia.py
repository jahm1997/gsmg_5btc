import base64, hashlib, itertools, math
from collections import Counter
from Crypto.Cipher import AES

# === 1. CONSTANTES VERIFICADAS DEL TABLERO ===
MSL = "6108766549978798108108736759668"
LW  = "ciaobellao"

Y_PRIMES = [11, 23, 29, 47, 61, 67, 73, 79, 89]                          # suma = 479
B_PRIMES = [2, 3, 5, 7, 13, 17, 19, 31, 37, 41, 43, 53, 59, 71, 83]      # suma = 484
ALL_24_PRIMES = sorted(Y_PRIMES + B_PRIMES)

# Posiciones 1..24 de amarillas en la secuencia de 24 celdas de color
Y_POS24 = {5, 9, 10, 15, 18, 19, 21, 22, 24}

# Posiciones espiral 0-based (8k+7) que son primas (11 de 24)
SPIRAL_PRIMES_Y = [23, 31, 47, 127]                 # suma = 228
SPIRAL_PRIMES_B = [7, 71, 79, 103, 151, 167, 191]   # suma = 769

# === 2. GENERADOR DE CANDIDATOS DE yellowblueprimes ===
def gen_ybp_candidates():
    s = set()
    def add_pair(a, b):
        for sep in ("", " ", ",", "-", "_", ":"):
            s.add(f"{a}{sep}{b}")
            s.add(f"{b}{sep}{a}")

    # A. Listas concatenadas de los 9 primos amarillos y 15 azules
    for sep in ("", " ", ","):
        ys = sep.join(map(str, Y_PRIMES))
        bs = sep.join(map(str, B_PRIMES))
        s.add(ys + sep + bs); s.add(bs + sep + ys)
        s.add(sep.join(map(str, reversed(Y_PRIMES))) + sep + sep.join(map(str, reversed(B_PRIMES))))
        # 2 dígitos con cero a la izquierda
        ys2 = sep.join(f"{x:02d}" for x in Y_PRIMES)
        bs2 = sep.join(f"{x:02d}" for x in B_PRIMES)
        s.add(ys2 + sep + bs2); s.add(bs2 + sep + ys2)

    # B. Lista de los 24 primos con "zeroed out" (amarillos=0 o azules=0)
    s.add("".join("0" if (i+1) in Y_POS24 else str(p) for i, p in enumerate(ALL_24_PRIMES)))
    s.add("".join(str(p) if (i+1) in Y_POS24 else "0" for i, p in enumerate(ALL_24_PRIMES)))

    # C. Primos en espiral 0-based (8k+7)
    add_pair(sum(SPIRAL_PRIMES_Y), sum(SPIRAL_PRIMES_B))  # 228, 769
    s.add(str(sum(SPIRAL_PRIMES_Y) + sum(SPIRAL_PRIMES_B)))  # 997
    s.add("".join(map(str, SPIRAL_PRIMES_Y)) + "".join(map(str, SPIRAL_PRIMES_B)))
    s.add("".join(map(str, SPIRAL_PRIMES_B)) + "".join(map(str, SPIRAL_PRIMES_Y)))
    s.add("".join(map(str, sorted(SPIRAL_PRIMES_Y + SPIRAL_PRIMES_B))))

    # D. Sumas, productos, hex (con y sin 0x, estilo Fase 3)
    add_pair(479, 484)
    add_pair(hex(479), hex(484))
    add_pair(f"{479:x}", f"{484:x}")
    s.add(hex(479484)); s.add(f"{479484:x}")
    s.add(hex(484479)); s.add(f"{484479:x}")
    s.add(str(479 * 484)); s.add(str(479 + 484))

    # E. Máscara de 24 bits (Y=0/B=1 y Y=1/B=0) en binario, decimal y hex
    bits_b1 = "".join("0" if (i+1) in Y_POS24 else "1" for i in range(24))
    bits_y1 = "".join("1" if (i+1) in Y_POS24 else "0" for i in range(24))
    for b in (bits_b1, bits_y1, bits_b1[::-1], bits_y1[::-1]):
        v = int(b, 2)
        s.update([b, str(v), hex(v), f"{v:x}"])

    return sorted(s)

# === 3. KDF EVP_BytesToKey + DESCIFRADO + ORÁCULO NO-TEXTO ===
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

MAGICS = (b"\x89PNG\r\n\x1a\n", b"GIF87a", b"GIF89a", b"\xff\xd8\xff",
          b"%PDF-", b"PK\x03\x04", b"\x1f\x8b\x08", b"Salted__")

def is_hit(pt: bytes):
    if not pt:
        return None
    # 1. Magic numbers
    for m in MAGICS:
        if pt.startswith(m):
            return f"MAGIC:{m!r}"
    # 2. Racha imprimible >= 24 (ve planos mixtos como Fase 3.2)
    max_run = cur = 0
    for b in pt:
        if 32 <= b <= 126 or b in (9, 10, 13):
            cur += 1
            if cur > max_run: max_run = cur
        else:
            cur = 0
    if max_run >= 24:
        return f"RUN:{max_run}"
    # 3. Entropía muy baja (imágenes raw / bitmaps binarios) calibrada por longitud
    n = len(pt)
    counts = Counter(pt)
    ent = -sum((c/n) * math.log2(c/n) for c in counts.values())
    if (n >= 1000 and ent < 6.8) or (n >= 64 and len(counts) <= 16):
        return f"LOW_ENT:{ent:.2f}/uniq={len(counts)}"
    return None

# === 4. EJECUCIÓN CON CONTROL POSITIVO DENTRO DEL BUCLE ===
def load_b64(path):
    with open(path, "r", encoding="utf-8") as f:
        raw = "".join(f.read().split())
    return base64.b64decode(raw)

def make_control(pw_plain: str):
    pw_hex = hashlib.sha256(pw_plain.encode()).hexdigest()
    salt = b"12345678"
    key, iv = evp_kdf(pw_hex.encode(), salt, "sha256")
    msg = b"CONTROL_POSITIVO_MIXTO_\x00\xff" + b"This is a valid plaintext run for GSMG!"
    pad = 16 - (len(msg) % 16)
    ct = AES.new(key, AES.MODE_CBC, iv).encrypt(msg + bytes([pad])*pad)
    return b"Salted__" + salt + ct

def main():
    targets = {
        "ct_cosmic":       load_b64("ct_cosmic.txt"),
        "ct_salphaseion":  load_b64("ct_salphaseion.txt"),
        "ct_p32_trailing": load_b64("ct_p32_trailing.txt"),
    }

    ybps = gen_ybp_candidates()
    # Inyectamos un control positivo en la mitad de la lista
    ctrl_ybp = "__CTRL_YBP__"
    ybps.insert(len(ybps)//2, ctrl_ybp)
    targets["__CONTROL__"] = make_control(f"{ctrl_ybp}{MSL}{LW}")

    # Variantes de concatenación (orden canónico + permutaciones de los 3, con/sin separador)
    recipes = []
    for y in ybps:
        for perm in itertools.permutations((y, MSL, LW)):
            for sep in ("", " "):
                recipes.append(sep.join(perm))
    recipes = list(dict.fromkeys(recipes))
    print(f"Candidatos YBP: {len(ybps)} | Recetas de 3 únicas: {len(recipes)}")

    ops = 0
    ctrl_seen = False
    for r in recipes:
        h_hex = hashlib.sha256(r.encode()).hexdigest()
        for pw in (h_hex, r):
            for md in ("sha256", "md5"):
                for name, blob in targets.items():
                    ops += 1
                    pt = decrypt_openssl(blob, pw, md)
                    if pt is None:
                        continue
                    reason = is_hit(pt)
                    if reason:
                        if name == "__CONTROL__":
                            ctrl_seen = True
                        else:
                            print(f"\n[!!! HIT REAL !!!] {name} | md={md} | {reason}")
                            print(f"  receta = {r!r}")
                            print(f"  pw     = {pw!r}")
                            print(f"  pt     = {pt[:120]!r}\n")

    print(f"FIN | Ops AES: {ops:,} | Control positivo visto dentro del bucle: {ctrl_seen}")

if __name__ == "__main__":
    main()
