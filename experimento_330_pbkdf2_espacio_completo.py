"""
EXPERIMENTO 330 — IDEA 3: PBKDF2 cruzado con el espacio completo

EL AGUJERO ESTRUCTURAL
----------------------
Toda la ley de apertura verificada usa EVP_BytesToKey (el KDF viejo de OpenSSL).
Pero si el autor cifró con un OpenSSL moderno usando -pbkdf2, EVP_BytesToKey
NO ABRIRA JAMAS, da igual la contraseña. Y el Exp 202 solo probó PBKDF2 contra
una lista corta y en modo NOPAD; las 11 derivaciones del Exp 323b no incluían
ninguna PBKDF2.

Esto cruza PBKDF2 con el espacio de candidatos completo.

CONTROL POSITIVO: se cifra un plano conocido CON PBKDF2 y se mete entre los
candados. Si el barrido no lo encuentra, el cero no vale nada.
"""
import base64, hashlib, itertools, os, sys
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes

sys.stdout.reconfigure(encoding="utf-8")
BASE = os.path.dirname(os.path.abspath(__file__))


def load(f):
    b = base64.b64decode(b"".join(open(os.path.join(BASE, f), "rb").read().split()))
    return b[8:16], b[16:]


def pbkdf2(pw, salt, it, alg):
    if isinstance(pw, str):
        pw = pw.encode("utf-8", "ignore")
    k = PBKDF2HMAC(algorithm=alg, length=48, salt=salt, iterations=it).derive(pw)
    return k[:32], k[32:]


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


# ------------------------------------------------------------- candidatos
HEXP = ("0x736B6E616220726F662074756F6C69616220646E6F63657320666F206B6E697262"
        "206E6F20726F6C6C65636E61684320393030322F6E614A2F33302073656D69542065"
        "6854")
FEN = "B5KR/1r5B/2R5/2b1p1p1/2P1k1P1/1p2P2p/1P2P2P/3N1N2 b - - 0 1"
MSL = "6108766549978798108108736759668"
LW = "ciaobellao"
FASES = ["theflowerblossomsthroughwhatseemstobeaconcretesurface", "causality",
         "causalitySafenetLunaHSM11110" + HEXP + FEN,
         "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple"]
YBP = ["479484", "484479", "963", "479", "484", "713", "91"]
YIN = ["", "86", "8686", "yinyang", "172"]

base = set(FASES)
base |= {MSL, LW, "yellowblueprimes", "matrixsumlist", "lastwordsbeforearchichoice",
         "yinyang", "thispassword", "enter", "anstoo", "salvation", "salphaseion",
         "cosmicduality", "halfandbetterhalf", "HASHTHETEXT", "hashthetext",
         "theseedisplanted", "GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe"}
# la receta, en sus formas
for y in YBP:
    for yy in YIN:
        for s in ("", " ", "_"):
            base.add(s.join([y, MSL, LW] + ([yy] if yy else [])))

cands = set()
for p in base:
    cands.add(p)
    cands.add(p.lower())
    h = hashlib.sha256(p.encode()).hexdigest()
    cands.add(h)           # la ley de apertura: hex(sha256(respuesta))
    cands.add(h.upper())
cands = sorted(cands)

TARGETS = {n: load(f) for f, n in [("ct_salphaseion.txt", "salph_inner"),
                                   ("ct_p32_trailing.txt", "p32_trailing"),
                                   ("ct_cosmic.txt", "cosmic")]}

# ------------------------------------- control positivo cifrado CON PBKDF2
cr = cands[len(cands) // 2]
cs = bytes.fromhex("0011223344556677")
k, iv = pbkdf2(cr, cs, 10000, hashes.SHA256())
pl = b"PBKDF2 control: if the sweep finds this, the sweep works."
pad = 16 - len(pl) % 16
e = Cipher(algorithms.AES(k), modes.CBC(iv), backend=default_backend()).encryptor()
TARGETS["CONTROL_PBKDF2"] = (cs, e.update(pl + bytes([pad]) * pad) + e.finalize())

ITER = [10000, 1000, 100000, 1]
ALGS = [("sha256", hashes.SHA256()), ("sha1", hashes.SHA1()), ("sha512", hashes.SHA512())]

print("=" * 78)
print("IDEA 3 · PBKDF2 CONTRA EL ESPACIO COMPLETO")
print("=" * 78)
print(f"  candidatos : {len(cands):,}")
print(f"  iteraciones: {ITER}")
print(f"  hashes     : {[a for a,_ in ALGS]}")
print(f"  candados   : {len(TARGETS)} (incluye el control PBKDF2)")
print(f"  total      : {len(cands)*len(ITER)*len(ALGS)*len(TARGETS):,} descifrados\n")

n_dec = n_pad = 0
hits = []
visto = False
for c in cands:
    for it in ITER:
        for an, alg in ALGS:
            for tn, (salt, ct) in TARGETS.items():
                n_dec += 1
                try:
                    k, iv = pbkdf2(c, salt, it, alg)
                    clean = unpad(dec(k, iv, ct))
                except Exception:
                    continue
                if clean is None:
                    continue
                n_pad += 1
                if racha(clean) >= 20:
                    if tn == "CONTROL_PBKDF2":
                        visto = True
                    else:
                        hits.append((tn, c, it, an, clean))

print(f"  descifrados      : {n_dec:,}")
print(f"  padding-ok       : {n_pad}  (esperados por azar: {n_dec/255:.1f})")
print(f"  control PBKDF2   : {'APARECE ✓ (el barrido es válido)' if visto else 'NO APARECE ✗'}")
print(f"  ACIERTOS reales  : {len(hits)}")
for tn, c, it, an, clean in hits[:10]:
    print(f"    >>> {tn} | {c[:60]!r} | {it} iter | {an}")
    print(f"        {clean[:140]!r}")
if not hits:
    print("    (ninguno)")
