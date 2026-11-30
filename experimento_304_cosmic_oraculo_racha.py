"""
EXPERIMENTO 304 — ct_cosmic con el ORACULO DE RACHA y los 3 ingredientes confirmados

POR QUE
-------
1) El oraculo de ratio del corpus es CIEGO a planos mixtos: el plano autentico de la
   fase 3.2 tiene ratio 0,598 y los 265 scripts filtran entre 0,60 y 0,80. Ninguno lo
   veria. Si ct_cosmic abre a texto + bloque cifrado anidado -el patron que el autor
   YA uso una vez- el acierto se tiro como ruido.
   Reemplazo: RACHA imprimible mas larga >= 24. Ve la fase 3.2 (racha 447) y tiene
   0,004 falsos positivos esperados en 30.000 pruebas.

2) Y ahora yellowblueprimes esta DERIVADO (de jahm1997, validado hoy):
   a la n-esima celda de color le toca el n-esimo primo de los 24 que hay <= 91.
   amarillas -> 479   azules -> 484.   Tres de los cuatro ingredientes con valor.

CONTROL: los candados ya resueltos (fase 2, fase 3, fase 3.2 con plano MIXTO).
"""
import base64, hashlib, itertools, os, sys, time
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

sys.stdout.reconfigure(encoding="utf-8")
BASE = os.path.dirname(os.path.abspath(__file__))


def evp(pw, salt, md="sha256", kl=32, il=16):
    if isinstance(pw, str):
        pw = pw.encode()
    dg = hashlib.sha256 if md == "sha256" else hashlib.md5
    d = b""; out = b""
    while len(out) < kl + il:
        d = dg(d + pw + salt).digest(); out += d
    return out[:kl], out[kl:kl + il]


def load(f):
    b = base64.b64decode(b"".join(open(os.path.join(BASE, f), "rb").read().split()))
    return b[8:16], b[16:]


def dec(k, iv, ct):
    return Cipher(algorithms.AES(k), modes.CBC(iv), backend=default_backend()).decryptor().update(ct)


def unpad(pt):
    p = pt[-1] if pt else 0
    return pt[:-p] if 1 <= p <= 16 and pt[-p:] == bytes([p]) * p else None


def racha(b):
    """ORACULO NUEVO: racha imprimible mas larga. Ve planos MIXTOS."""
    best = cur = 0
    for c in b:
        if 32 <= c <= 126 or c in (9, 10, 13):
            cur += 1; best = max(best, cur)
        else:
            cur = 0
    return best


# ------------------------------------------------------------------ controles
print("=" * 78)
print("C1 — CONTROL: los 3 candados resueltos, con el ORACULO NUEVO")
print("=" * 78)
HEXP = ("0x736B6E616220726F662074756F6C69616220646E6F63657320666F206B6E697262"
        "206E6F20726F6C6C65636E61684320393030322F6E614A2F33302073656D69542065"
        "6854")
FEN = "B5KR/1r5B/2R5/2b1p1p1/2P1k1P1/1p2P2p/1P2P2P/3N1N2 b - - 0 1"
ctrl = [("ct_phase2.txt", "causality", "fase 2"),
        ("ct_phase3.txt", "causalitySafenetLunaHSM11110" + HEXP + FEN, "fase 3"),
        ("ct_phase32.txt", "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple",
         "fase 3.2 (MIXTO, ratio 0,598)")]
ok = 0
for f, ans, nom in ctrl:
    salt, ct = load(f)
    k, iv = evp(hashlib.sha256(ans.encode()).hexdigest(), salt)
    clean = unpad(dec(k, iv, ct))
    r = racha(clean) if clean else 0
    bien = r >= 24
    ok += bien
    print(f"  [{'OK' if bien else 'FALLA'}] {nom}: racha={r}")
if ok != 3:
    print("\n!! El oraculo no ve un plano conocido. ABORTADO."); sys.exit(1)
print("  => el oraculo de racha ve los 3, incluido el MIXTO que el ratio perdia.\n")

TARGETS = {n: load(f) for f, n in [("ct_cosmic.txt", "cosmic"),
                                   ("ct_salphaseion.txt", "salph_inner"),
                                   ("ct_p32_trailing.txt", "p32_trailing")]}

# --------------------------------------------------- los ingredientes
YBP = ["479484", "484479", "479_484", "479-484", "479 484", "963",
       "479", "484",
       # concatenacion de los primos, en los dos ordenes
       "112329476167737989" + "23571317193137414353597183",
       "23571317193137414353597183" + "112329476167737989",
       "11,23,29,47,61,67,73,79,89,2,3,5,7,13,17,19,31,37,41,43,53,59,71,83",
       # las letras de dbbi en esas posiciones (de su archivo master)
       "bhgfceebabbbbgaebhhffcci", "bhgfceeba", "bbbbgaebhhffcci",
       "yellowblueprimes"]
MSL = "6108766549978798108108736759668"
LW = "ciaobellao"
YIN = ["", "86", "8686", "86/86", "86_86", "86-86", "86 86", "172",
       "8585", "yinyang", "yin86yang86", "0", "6886"]
SEPS = ["", " ", "_", "-", "z", "\n"]

recetas = set()
for y in YBP:
    for yy in YIN:
        for s in SEPS:
            piezas = [y, MSL, LW] + ([yy] if yy else [])
            recetas.add(s.join(piezas))
            if yy:
                recetas.add(s.join([y, MSL, LW, yy][:3] + [yy]))
recetas = sorted(recetas)
print(f"  recetas unicas: {len(recetas)}   (ybp {len(YBP)} × yinyang {len(YIN)} × sep {len(SEPS)})")

# -------------------------------------- control plantado DENTRO del barrido
cr = recetas[len(recetas) // 2]
cpw = hashlib.sha256(cr.encode()).hexdigest()
csalt = bytes.fromhex("0011223344556677")
cplano = (b"Congratulations. The private key is below, and the rest of this "
          b"message is deliberately binary: " + bytes(range(200, 240)) * 3)
k, iv = evp(cpw, csalt)
pad = 16 - len(cplano) % 16
e = Cipher(algorithms.AES(k), modes.CBC(iv), backend=default_backend()).encryptor()
TARGETS["CONTROL_MIXTO"] = (csalt, e.update(cplano + bytes([pad]) * pad) + e.finalize())
print(f"  control plantado: plano MIXTO (ratio {sum(1 for c in cplano if 32<=c<=126)/len(cplano):.2f}), "
      f"receta #{len(recetas)//2}\n")

# ------------------------------------------------------------------ barrido
print("=" * 78); print("BARRIDO"); print("=" * 78)
n_dec = n_pad = 0
hits = []
visto = False
t0 = time.time()
for r in recetas:
    h = hashlib.sha256(r.encode()).hexdigest()
    for pw in (h, h.upper(), r):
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
                rr = racha(clean)
                if rr >= 24:
                    if tn == "CONTROL_MIXTO":
                        visto = True
                    else:
                        hits.append((tn, r, md, rr, clean))

print(f"\ndescifrados        : {n_dec:,}   ({time.time()-t0:.0f}s)")
print(f"padding-ok         : {n_pad}   (esperados por azar: {n_dec/255:.1f})")
print(f"control plantado   : {'APARECE ✓ (el barrido es valido)' if visto else 'NO APARECE ✗'}")
print(f"ACIERTOS reales    : {len(hits)}")
for tn, r, md, rr, clean in hits[:10]:
    print(f"  >>> {tn} | {r[:60]!r} | {md} | racha={rr}")
    print(f"      {clean[:160]!r}")
if not hits:
    print("  (ninguno)")
