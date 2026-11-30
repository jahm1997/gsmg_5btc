"""
EXPERIMENTO 305 (la propuesta "173" de jahm1997) — los dos bloques de 24 enfrentados

LA HIPOTESIS (de jahm1997)
------------------------
Tres 24 coinciden:
  - dbbi tiene 91 caracteres y pi(91) = 24 posiciones primas
  - 570 mod 91 = 24  -> faed deja un residuo de 24 caracteres
  - el tablero tiene 24 celdas de color (9 amarillas + 15 azules)

Entonces: operar modularmente los DOS bloques de 24 y ver si sale la llave.

  A  = letras de dbbi en posiciones primas, AGRUPADAS POR COLOR (de jahm1997)
       bhgfceebabbbbgaebhhffcci      (9 amarillas + 15 azules)
  A' = las mismas letras en ORDEN DE LECTURA
       bbbbbgaehgbhhfffccecebia
  B  = residuo de faed: (faed - dbbi repetido) mod 26, ultimos 24
       fahtadawazzduhvafzdhezbb

Las tres cadenas estan VERIFICADAS y reproducidas de cero.

POR QUE VALE LA PENA AUNQUE EL "24" SEA COINCIDENCIA
----------------------------------------------------
El nulo del triple 24 da entre 1,1 % y 30 % (medido en el Exp 172), asi que la
coincidencia no es extraordinaria. PERO esto es barato y, sobre todo, produce
cadenas de 24 caracteres que son candidatas naturales al UNICO ingrediente que
sigue sin valor: yinyang. Por eso se prueban en los dos papeles.

ORACULO: racha imprimible >= 24 (el que ve planos mixtos), con control plantado.
"""
import base64, hashlib, itertools, json, os, sys
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

sys.stdout.reconfigure(encoding="utf-8")
BASE = os.path.dirname(os.path.abspath(__file__))


def evp(pw, salt, md="sha256", kl=32, il=16):
    if isinstance(pw, str):
        pw = pw.encode("utf-8", "ignore")
    dg = hashlib.sha256 if md == "sha256" else hashlib.md5
    d = b""; o = b""
    while len(o) < kl + il:
        d = dg(d + pw + salt).digest(); o += d
    return o[:kl], o[kl:kl + il]


def load(f):
    b = base64.b64decode(b"".join(open(os.path.join(BASE, f), "rb").read().split()))
    return b[8:16], b[16:]


def dec(k, iv, ct):
    return Cipher(algorithms.AES(k), modes.CBC(iv), backend=default_backend()).decryptor().update(ct)


def unpad(pt):
    p = pt[-1] if pt else 0
    return pt[:-p] if 1 <= p <= 16 and pt[-p:] == bytes([p]) * p else None


def racha(b):
    best = cur = 0
    for c in b:
        if 32 <= c <= 126 or c in (9, 10, 13):
            cur += 1; best = max(best, cur)
        else:
            cur = 0
    return best


# -------------------------------------------------- las tres cadenas, derivadas
def isp(n):
    return n > 1 and all(n % i for i in range(2, int(n ** .5) + 1))


d = json.load(open(os.path.join(BASE, "bloques_salphaseion.json")))
dbbi, faed = d["dbbi"], d["faed"]
P = [n for n in range(2, 92) if isp(n)]
AMAR = [5, 9, 10, 15, 18, 19, 21, 22, 24]
AZUL = [i for i in range(1, 25) if i not in AMAR]

A = "".join(dbbi[P[i - 1] - 1] for i in AMAR) + "".join(dbbi[P[i - 1] - 1] for i in AZUL)
A2 = "".join(dbbi[p - 1] for p in P)
rep = (dbbi * 7)[:570]
B = "".join(chr(ord('a') + ((ord(f) - ord(r)) % 26)) for f, r in zip(faed, rep))[-24:]

assert A == "bhgfceebabbbbgaebhhffcci", A
assert B == "fahtadawazzduhvafzdhezbb", B
print("=" * 78)
print("LAS TRES CADENAS DE 24 — derivadas de cero")
print("=" * 78)
print(f"  A  (dbbi primas, por color)  = {A}")
print(f"  A' (dbbi primas, lectura)    = {A2}")
print(f"  B  (residuo de faed)         = {B}")

# ------------------------------------------------------- las operaciones mod 26
def op(x, y, modo, base):
    out = []
    for cx, cy in zip(x, y):
        a = ord(cx) - ord('a') + base
        b = ord(cy) - ord('a') + base
        if modo == "suma":
            v = (a + b) % 26
        elif modo == "resta":
            v = (a - b) % 26
        elif modo == "resta_inv":
            v = (b - a) % 26
        elif modo == "xor":
            v = (a ^ b) % 26
        out.append(chr(ord('a') + v))
    return "".join(out)


derivadas = {}
for nomx, x in [("A", A), ("A'", A2)]:
    for modo in ("suma", "resta", "resta_inv", "xor"):
        for base in (0, 1):
            derivadas[f"{nomx}.{modo}.b{base}"] = op(x, B, modo, base)
# y las crudas
derivadas["A"] = A
derivadas["A'"] = A2
derivadas["B"] = B
derivadas["A+B concat"] = A + B
derivadas["B+A concat"] = B + A

print(f"\n  cadenas derivadas distintas: {len(set(derivadas.values()))}")
for k in list(derivadas)[:8]:
    print(f"    {k:18s} {derivadas[k]}")

# ---------------------------------------------------------------- los candados
TARGETS = {n: load(f) for f, n in [("ct_salphaseion.txt", "salph_inner"),
                                   ("ct_p32_trailing.txt", "p32_trailing"),
                                   ("ct_cosmic.txt", "cosmic")]}

MSL = "6108766549978798108108736759668"
LW = "ciaobellao"
YBP = ["479484", "479", "484", "963"]

# cada derivada se prueba en DOS papeles
candidatos = set()
for v in set(derivadas.values()):
    for w in (v, v.upper()):
        candidatos.add(w)                                   # papel 1: contrasena suelta
        for y in YBP:                                       # papel 2: la ranura de yinyang
            for s in ("", " ", "_"):
                candidatos.add(s.join([y, MSL, LW, w]))
candidatos = sorted(candidatos)
print(f"  candidatos totales: {len(candidatos)}")

# -------------------------------------- control plantado DENTRO del barrido
cr = candidatos[len(candidatos) // 2]
cpw = hashlib.sha256(cr.encode()).hexdigest()
csalt = bytes.fromhex("0011223344556677")
cpl = b"The key you are looking for is right here in this plaintext block."
k, iv = evp(cpw, csalt)
pad = 16 - len(cpl) % 16
e = Cipher(algorithms.AES(k), modes.CBC(iv), backend=default_backend()).encryptor()
TARGETS["CONTROL"] = (csalt, e.update(cpl + bytes([pad]) * pad) + e.finalize())

# ------------------------------------------------------------------- barrido
n_dec = n_pad = 0
hits = []
visto = False
for c in candidatos:
    h = hashlib.sha256(c.encode()).hexdigest()
    for pw in (c, h, h.upper(), hashlib.md5(c.encode()).hexdigest()):
        for md in ("sha256", "md5"):
            for tn, (salt, ct) in TARGETS.items():
                n_dec += 1
                try:
                    k, iv = evp(pw, salt, md)
                    clean = unpad(dec(k, iv, ct))
                except Exception:
                    continue
                if clean is None:
                    continue
                n_pad += 1
                if racha(clean) >= 24:
                    if tn == "CONTROL":
                        visto = True
                    else:
                        hits.append((tn, c, md, clean))

print("\n" + "=" * 78)
print("RESULTADO")
print("=" * 78)
print(f"  descifrados      : {n_dec:,}")
print(f"  padding-ok       : {n_pad}  (esperados por azar: {n_dec/255:.1f})")
print(f"  control plantado : {'APARECE ✓ (barrido valido)' if visto else 'NO APARECE ✗'}")
print(f"  ACIERTOS reales  : {len(hits)}")
for tn, c, md, clean in hits[:10]:
    print(f"    >>> {tn} | {c[:60]!r} | {md}")
    print(f"        {clean[:140]!r}")
if not hits:
    print("    (ninguno)")
