"""
EXPERIMENTO 308 — yinyang como PALABRA, no como numero

EL PRECEDENTE (del propio autor)
--------------------------------
De los dos ingredientes con valor seguro, uno es numero y el otro es PALABRA:
    matrixsumlist              -> 6108766549978798108108736759668   (numero)
    lastwordsbeforearchichoice -> ciaobellao                        (PALABRA)
`ciaobellao` no se calcula: se LEE, literal, del final del monologo. El nombre
dice DONDE mirar y el valor es el texto que hay ahi.

Llevamos toda la busqueda tratando yinyang como numero porque yellowblueprimes
lo es. Pero el precedente de que sea palabra existe y es del autor.

DONDE MIRAR, SEGUN EL NOMBRE
----------------------------
`yinyang` = la dualidad. Y la pagina se llama literalmente "Cosmic DUALITY".
La palabra literal "yin"/"yang" NO aparece en los textos del autor (verificado:
los unicos "yin" estan dentro de "trying"). Asi que, si es palabra, sera una
que SIGNIFIQUE la dualidad. Se extraen SOLO de texto del autor, no inventadas:

  - del monologo: "unbalanced equation" ... "harmony of mathematical precision"
    (la dualidad literal que el Arquitecto plantea en su primera frase)
  - del plano M91 de la fase 3.2: "HALF AND BETTER HALF"  <- dos mitades, y
    habla justo de las claves privadas
  - del titulo de la pagina: "Cosmic Duality" / "SalPhaseIon"
  - de la sopa: los dos marcadores que FLANQUEAN el blob

ORACULO: racha imprimible >= 24, con control plantado. Contra LOS TRES candados.
"""
import base64, hashlib, os, re, sys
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


# ---------------------------------------- el control: ciaobellao esta donde dice
MON = open(os.path.join(BASE, "architect_full_monologue.txt")).read().strip()
assert MON.endswith("ciaobellao"), "el monologo no acaba en ciaobellao"
print("C1 — el precedente verificado: el monólogo acaba literal en 'ciaobellao' ✓")
print(f"     …{MON[-40:]}\n")

# ------------------------------------ candidatos, EXTRAIDOS de texto del autor
M91 = ("INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALF"
       "ANDTHEYALSONEEDFUNDSTOLIVE")

frases = []
# del monologo: la dualidad de su primera frase
for f in ["unbalancedequation", "anunbalancedequation",
          "harmonyofmathematicalprecision", "aharmonyofmathematicalprecision",
          "harmony", "unbalanced", "balance", "balanced",
          "yourlifeisthesumofaremainderofanunbalancedequation",
          "sevenintertwinedpasswords", "intertwined"]:
    frases.append(f)
# del plano M91: las dos mitades
for f in ["halfandbetterhalf", "half", "betterhalf", "halfbetterhalf",
          "theprivatekeysbelongtohalfandbetterhalf", M91.lower()]:
    frases.append(f)
# del titulo de la pagina
for f in ["cosmicduality", "duality", "salphaseioncosmicduality", "cosmic",
          "salphaseion", "salvation"]:
    frases.append(f)
# los marcadores que flanquean el blob en la sopa
for f in ["ourfirsthintisyourlastcommand", "anstoo", "shabefanstoo", "enter",
          "thispassword"]:
    frases.append(f)
# el patron de los otros ingredientes: palabra + palabra
for f in ["blackwhite", "whiteblack", "yinyang", "yangyin", "yinandyang",
          "nightday", "daynight", "lightdark", "darklight"]:
    frases.append(f)

cand_yin = set()
for f in frases:
    s = re.sub(r"[^a-z0-9]", "", f.lower())
    cand_yin.add(s)
    cand_yin.add(s.upper())
cand_yin = sorted(cand_yin)
print(f"candidatos de yinyang (todos extraídos de texto del autor): {len(cand_yin)}")

# ------------------------------------------------------------------ la receta
YBP = ["479484", "484479", "963", "479", "484"]
MSL = "6108766549978798108108736759668"
LW = "ciaobellao"
cands = set()
for y in cand_yin:
    cands.add(y)
    for yb in YBP:
        for s in ("", " ", "_"):
            cands.add(s.join([yb, MSL, LW, y]))
cands = sorted(cands)
print(f"candidatos totales (sueltos + en la receta): {len(cands)}\n")

TARGETS = {n: load(f) for f, n in [("ct_salphaseion.txt", "salph_inner"),
                                   ("ct_p32_trailing.txt", "p32_trailing"),
                                   ("ct_cosmic.txt", "cosmic")]}
cr = cands[len(cands) // 2]
cs = bytes.fromhex("0011223344556677")
k, iv = evp(hashlib.sha256(cr.encode()).hexdigest(), cs)
pl = b"This plaintext proves the sweep reaches the right recipe when it exists."
pad = 16 - len(pl) % 16
e = Cipher(algorithms.AES(k), modes.CBC(iv), backend=default_backend()).encryptor()
TARGETS["CONTROL"] = (cs, e.update(pl + bytes([pad]) * pad) + e.finalize())

n_dec = n_pad = 0
hits = []
visto = False
for c in cands:
    h = hashlib.sha256(c.encode()).hexdigest()
    for pw in (h, h.upper(), c, hashlib.md5(c.encode()).hexdigest()):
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

print("=" * 78)
print(f"  descifrados      : {n_dec:,}")
print(f"  padding-ok       : {n_pad}  (esperados por azar: {n_dec/255:.1f})")
print(f"  control plantado : {'APARECE ✓' if visto else 'NO APARECE ✗'}")
print(f"  ACIERTOS reales  : {len(hits)}")
for tn, c, md, clean in hits[:10]:
    print(f"    >>> {tn} | {c[:70]!r} | {md}")
    print(f"        {clean[:150]!r}")
if not hits:
    print("    (ninguno)")
