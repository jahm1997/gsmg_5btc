"""
EXP 701 — Codificacion DIRECTA (letra -> digito) de las frases huerfanas de Fase 3.2
a traves del tablero canonico del autor, contra los 3 candados abiertos.

Motivo: el tablero FUBCDORA.LETHINGKYMVPS.JQZXW tiene 28 simbolos = las 28 celdas
exactas de un straddling checkerboard de 2 escapes (los dos '.' son las celdas de
relleno). Con los escapes 1 y 4 que da "One for one, four for one", el reparto 8/10/10
queda FORZADO. El repo usa ese tablero en direccion inversa (digitos->letras, que es
como se obtuvo M91) y la direccion directa solo se aplico a M91 y dbbi (exp587, 590a,
592b). Las frases huerfanas nunca se codificaron: solo se usaron como cadena literal
de contrasena en 11-38 scripts.

/strict-compliance: control positivo PLANTADO DENTRO del barrido.
"""
import base64, hashlib, itertools, os, sys
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

BASE = os.path.dirname(os.path.abspath(__file__))
BOARD = "FUBCDORA.LETHINGKYMVPS.JQZXW"
ESC = ("1", "4")

def build_board():
    cells = list(BOARD)
    top = [d for d in "0123456789" if d not in ESC]
    dec = {d: cells[i] for i, d in enumerate(top)}
    for i in range(10): dec[ESC[0] + str(i)] = cells[8 + i]
    for i in range(10): dec[ESC[1] + str(i)] = cells[18 + i]
    enc = {}
    for k, v in dec.items():
        if v not in enc: enc[v] = k      # primera aparicion gana (los '.' duplicados)
    return dec, enc

DEC, ENC = build_board()

def vic_decode(digits):
    """Decodifica digitos->simbolos. Un escape suelto al final no tiene celda: se cae."""
    out, i = [], 0
    while i < len(digits):
        d = digits[i]
        if d not in "0123456789":
            i += 1; continue
        if d in ESC:
            if i + 1 < len(digits) and digits[i+1] in "0123456789":
                out.append(DEC[digits[i:i+2]]); i += 2
            else:
                i += 1              # escape huerfano: sin celda, se descarta
        else:
            out.append(DEC[d]); i += 1
    return "".join(out)

def vic_encode(text):
    return "".join(ENC.get(ch, "") for ch in text.upper() if ch.upper() in ENC)

def kdf(pw, salt):
    d, p = b"", b""
    while len(d) < 48:
        p = hashlib.sha256(p + pw + salt).digest(); d += p
    return d[:32], d[32:48]

class Lock:
    """Criba PKCS#7 sin perdida via el ultimo bloque CBC."""
    def __init__(self, name, raw):
        self.name = name; self.salt = raw[8:16]; self.ct = raw[16:]
        self.c_last = self.ct[-16:]; self.c_prev = self.ct[-32:-16]
    def passes(self, pw):
        key, _ = kdf(pw, self.salt)
        blk = Cipher(algorithms.AES(key), modes.ECB()).decryptor().update(self.c_last)
        p = blk[15] ^ self.c_prev[15]
        if not (1 <= p <= 16): return False
        for i in range(16 - p, 16):
            if (blk[i] ^ self.c_prev[i]) != p: return False
        return True
    def full(self, pw):
        key, iv = kdf(pw, self.salt)
        pt = Cipher(algorithms.AES(key), modes.CBC(iv)).decryptor().update(self.ct)
        p = pt[-1]
        if not (1 <= p <= 16) or any(b != p for b in pt[-p:]): return None
        return pt[:-p]

def load(f):
    return base64.b64decode("".join(open(os.path.join(BASE, f)).read().split()))

# ---------- las piezas de Fase 3.2 ----------
ORPHANS = [
    "raisingthestakeswithoutextrachancesofwinning",
    "raisingthestakes", "withoutextrachancesofwinning",
    "onasadboardbutaswideasthefirstoneseen",
    "sadboard", "aswideasthefirstoneseen", "asadboard",
    "afubcdkingandoraclequeenthingkymvps",
    "fubcdking", "oraclequeen", "thingkymvps",
    "oneforonefourforone",
    "returntothesourcecodes", "temporarydissemination",
    "thecodeyouhopefullycarry", "reinsertingtheprimebasics",
    "worthhundredfourtyoftheinvestment", "worthhundredfourty", "hundredfourty",
    "sevenintertwinedpasswords", "ciaobellao",
    "halfandbetterhalf", "incaseyoumanagetocrackthis",
]
M91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"

def gen():
    """Cada frase -> digitos por el tablero; y variantes sobre esos digitos."""
    seen = set()
    base = list(ORPHANS) + [M91.lower()]
    for ph in base:
        dg = vic_encode(ph)
        if not dg: continue
        for tag, val in (("enc", dg), ("enc_rev", dg[::-1]),
                         ("enc+m91", dg + vic_encode(M91)),
                         ("m91+enc", vic_encode(M91) + dg)):
            if val in seen: continue
            seen.add(val)
            yield (f"{tag}:{ph[:28]}", val)
            # y el redecode (ida y vuelta por el tablero)
            rd = vic_decode(val)
            if rd and rd not in seen:
                seen.add(rd); yield (f"{tag}_redec:{ph[:28]}", rd)
    # cadenas sha256 iteradas sobre cada digito-string (profundidad corta)
    for ph in base:
        dg = vic_encode(ph)
        if not dg: continue
        h = dg.encode()
        for n in range(1, 9):
            h = hashlib.sha256(h).digest()
            yield (f"iter{n}:{ph[:24]}", h.hex())

def main():
    locks = [Lock(n, load(n)) for n in
             ("ct_p32_trailing.txt", "ct_salphaseion.txt", "ct_cosmic.txt")]
    # CONTROL POSITIVO plantado dentro del barrido
    ctrl_ans = vic_encode("sadboard")
    ctrl_pw = hashlib.sha256(ctrl_ans.encode()).hexdigest().encode()
    salt = hashlib.sha256(b"EXP701").digest()[:8]
    k, iv = kdf(ctrl_pw, salt)
    body = b"CONTROL POSITIVO EXP701: el tablero directo funciona. " + b"x" * 10
    pad = 16 - len(body) % 16
    enc = Cipher(algorithms.AES(k), modes.CBC(iv)).encryptor()
    ctrl_raw = b"Salted__" + salt + enc.update(body + bytes([pad]) * pad)
    locks.append(Lock("CONTROL_PLANTADO", ctrl_raw))

    print("=" * 78)
    print("TABLERO CANONICO (28 celdas, escapes 1 y 4)")
    print("  fila 0  digitos 0,2,3,5,6,7,8,9 :", "".join(list(BOARD)[:8]))
    print("  fila 1  digitos 10..19          :", "".join(list(BOARD)[8:18]))
    print("  fila 4  digitos 40..49          :", "".join(list(BOARD)[18:28]))
    print("  verificacion inversa: 149 digitos ->", vic_decode(
        "15165943121972409169171213758951813141543131412428154191312181219433121171617137149110916631213131281491109166131412199114371612126021664313711154112")[:40], "...")
    print("=" * 78)
    print("\nMUESTRA de codificacion directa:")
    for ph in ORPHANS[:6]:
        print("  %-42s -> %s" % (ph[:42], vic_encode(ph)))

    n = gate = hits = 0
    ctrl_seen = False
    for tag, cand in gen():
        for pw in (hashlib.sha256(cand.encode()).hexdigest().encode(), cand.encode()):
            n += 1
            for L in locks:
                if not L.passes(pw): continue
                gate += 1
                pt = L.full(pw)
                if pt is None: continue
                pr = sum(1 for b in pt if 32 <= b < 127) / len(pt)
                if L.name == "CONTROL_PLANTADO":
                    if pr > 0.9:
                        ctrl_seen = True
                        print("\n  [CONTROL] visto en %-28s -> %r" % (tag, pt[:46]))
                    continue
                if pr > 0.85 or pt[:8] == b"Salted__":
                    hits += 1
                    print("\n  *** ACIERTO en %s con %s ***\n  %r" % (L.name, tag, pt[:120]))
    print("\n" + "=" * 78)
    print("RESULTADO EXP 701")
    print("  candidatos x KDF evaluados : %d  (x %d candados = %d pruebas)" % (n, len(locks), n * len(locks)))
    print("  criba PKCS#7 superada      : %d" % gate)
    print("  control positivo plantado  : %s" % ("VISTO ✔" if ctrl_seen else "NO VISTO ✘ — barrido invalido"))
    print("  aciertos reales            : %d" % hits)
    print("=" * 78)

if __name__ == "__main__":
    main()
