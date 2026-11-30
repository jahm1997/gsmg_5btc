"""
EXPERIMENTO 300 — La receta de TRES ingredientes (sin yinyang)

HIPOTESIS (definida ANTES de correr):
  El autor dice "once you hit a ying yang, you'll solve it the same day" y
  "when yingyang is reached, 2 hours max". Eso describe yinyang como un DESTINO
  al que se llega, no como un valor que entra en la receta.

  Si es asi, la lista del mensaje maestro
      yellowblueprimes  matrixsumlist  lastwordsbeforearchichoice  yinyang
  es una RUTA, y la receta que abre el candado son solo los TRES primeros.

  Ventaja: deja UNA sola incognita (yellowblueprimes) en vez de dos.

LEY DE APERTURA (verificada por jahm1997, 3 vias):
      password = hex(sha256(respuesta)),  openssl enc -aes-256-cbc -md sha256

ORACULO (calibrado antes, dos etapas):
  E1: padding PKCS#7 valido        -> FP esperados = N_descifrados / 255
  E2: ratio imprimible >= 0.90     -> FP esperados ~ 0 (azar da 0.37/byte)
  Ademas: deteccion de WIF/base58/hex por si el plano es clave cruda.

CONTROLES:
  C1 (real): los dos candados YA RESUELTOS (fase 2 y fase 3.2) con sus
     contrasenas conocidas -> valida la implementacion EVP contra openssl.
  C2 (plantado DENTRO del barrido): un candado sintetico cifrado con una
     receta que SI esta en la rejilla -> si el barrido no lo encuentra,
     el cero no vale nada.
"""
import os, base64, hashlib, itertools, sys
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

sys.stdout.reconfigure(encoding="utf-8")
BASE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------- EVP openssl
def evp_bytes_to_key(pw, salt, md="sha256", klen=32, ivlen=16):
    if isinstance(pw, str):
        pw = pw.encode()
    dg = hashlib.sha256 if md == "sha256" else hashlib.md5
    d = b""
    out = b""
    while len(out) < klen + ivlen:
        d = dg(d + pw + salt).digest()
        out += d
    return out[:klen], out[klen:klen + ivlen]


def load_blob(fname):
    raw = b"".join(open(os.path.join(BASE, fname), "rb").read().split())
    blob = base64.b64decode(raw)
    assert blob[:8] == b"Salted__", fname
    return blob[8:16], blob[16:]


def aes_dec(key, iv, ct):
    d = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend()).decryptor()
    return d.update(ct) + d.finalize()


def unpad(pt):
    """Devuelve el plano sin padding, o None si el padding PKCS#7 no es valido."""
    if not pt:
        return None
    p = pt[-1]
    if 1 <= p <= 16 and len(pt) >= p and pt[-p:] == bytes([p]) * p:
        return pt[:-p]
    return None


def printable_ratio(b):
    if not b:
        return 0.0
    ok = sum(1 for c in b if 32 <= c <= 126 or c in (9, 10, 13))
    return ok / len(b)


def longest_printable_run(b):
    """Racha mas larga de ASCII imprimible. Azar: 0.37/byte, asi que una racha
    de 20 tiene p ~ 1e-9 por posicion. Detecta planos MIXTOS (texto + binario),
    que es justo lo que el umbral de 90% perdia: el plano de la fase 3.2 mezcla
    ingles con el bloque EBCDIC y solo llega al 72%."""
    best = cur = 0
    for c in b:
        if 32 <= c <= 126 or c in (9, 10, 13):
            cur += 1
            best = max(best, cur)
        else:
            cur = 0
    return best


PALABRAS = [b"the ", b"you", b"key", b"this", b"and ", b"that", b"priv",
            b"congrat", b"well done", b"password", b"bitcoin", b"answer"]


def palabras_en(b):
    low = b.lower()
    return [w.decode() for w in PALABRAS if w in low]


B58 = set("123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz")


def looks_like_key(s):
    """Senales de clave cruda: WIF, hex de 64, base58 largo."""
    t = s.strip()
    if len(t) in (51, 52) and t[0] in "5KL" and all(c in B58 for c in t):
        return "WIF"
    if len(t) == 64 and all(c in "0123456789abcdefABCDEF" for c in t):
        return "HEX64"
    if len(t) >= 40 and all(c in B58 for c in t):
        return "B58"
    return None


# ---------------------------------------------------------- C1: control real
print("=" * 78)
print("C1 — CONTROL REAL: los dos candados ya resueltos")
print("=" * 78)

HEXP = ("0x736B6E616220726F662074756F6C69616220646E6F63657320666F206B6E69726"
        "2206E6F20726F6C6C65636E61684320393030322F6E614A2F33302073656D69542065"
        "6854")
FEN = "B5KR/1r5B/2R5/2b1p1p1/2P1k1P1/1p2P2p/1P2P2P/3N1N2 b - - 0 1"
RESP_F2 = "causality"
RESP_F3 = "causalitySafenetLunaHSM11110" + HEXP + FEN

c1_ok = 0
for fname, answer, nombre in [
    ("ct_phase2.txt", RESP_F2, "fase 2"),
    ("ct_phase3.txt", RESP_F3, "fase 3"),
    ("ct_phase32.txt", "jacquefrescogiveitjustonesecond"
                       "heisenbergsuncertaintyprinciple", "fase 3.2 (plano MIXTO)"),
]:
    salt, ct = load_blob(fname)
    pw = hashlib.sha256(answer.encode()).hexdigest()
    k, iv = evp_bytes_to_key(pw, salt, "sha256")
    clean = unpad(aes_dec(k, iv, ct))
    if clean is not None and longest_printable_run(clean) >= 20:
        c1_ok += 1
        print(f"  [OK] {nombre}: pw={pw[:16]}... -> {clean[:70].decode('latin1')!r}")
    else:
        print(f"  [FALLA] {nombre}")

if c1_ok != 3:
    print("\n!! La implementacion EVP no reproduce openssl. ABORTADO.")
    sys.exit(1)
print("  => implementacion EVP valida contra openssl. Seguimos.\n")

# ------------------------------------------------------------- los 3 candados
TARGETS = {}
for fname, name in [
    ("ct_salphaseion.txt", "salph_inner"),
    ("ct_p32_trailing.txt", "p32_trailing"),
    ("ct_cosmic.txt", "cosmic"),
]:
    salt, ct = load_blob(fname)
    TARGETS[name] = (salt, ct)
    print(f"  {name:14s} salt={salt.hex()}  ct={len(ct)} B")

# ------------------------------------------------- los 2 ingredientes seguros
MSL = "6108766549978798108108736759668"   # matrixsumlist   (verificado 3 vias)
LW = "ciaobellao"                          # lastwords...    (final del monologo)

# ------------------------------------- candidatos de yellowblueprimes (la incognita)
YBP = [
    # derivados de pixeles (su lectura actual)
    "479", "484", "479484", "484479", "963",
    # codigo de colores de resistencias -> 4.o y 6.o primo
    "7", "13", "713", "137", "91", "1307", "0713",
    # los codigos de color crudos
    "4", "6", "46", "64",
    # las cuentas de celdas
    "9", "15", "915", "159", "2415",
    # sumas de posiciones
    "143", "157", "143157", "157143", "300",
    # las 24 celdas en orden de espiral como 4/6 (de su documento)
    "666646664466664664464464",
    # posiciones explicitas
    "591015181921222 4".replace(" ", ""),
    "5910151819212224",
    "123467811121314161720 23".replace(" ", ""),
    "1234678111213141617 2023".replace(" ", ""),
    # concatenaciones de primos
    "2357", "23571113", "711", "1113",
    # la palabra literal
    "yellowblueprimes",
    # vacio = GRID D (sin ybp en absoluto)
    "",
]
YBP = list(dict.fromkeys(YBP))

SEPS = ["", " ", "z", "\n", "-", "_"]

print(f"\n  candidatos ybp: {len(YBP)}   separadores: {len(SEPS)}")

# -------------------------------------------------- construccion de las recetas
def recetas():
    """Genera (etiqueta, cadena_respuesta) para toda la rejilla."""
    for ybp in YBP:
        piezas_base = [ybp, MSL, LW] if ybp else [MSL, LW]
        for perm in set(itertools.permutations(piezas_base)):
            for sep in SEPS:
                s = sep.join(perm)
                orden = "autor" if list(perm) == piezas_base else "perm"
                yield (f"ybp={ybp[:24]!r} sep={sep!r} {orden}", s)


RECETAS = list(dict.fromkeys((lbl, s) for lbl, s in recetas()))
print(f"  recetas unicas: {len(RECETAS)}")

# ------------------------------------- C2: control plantado DENTRO del barrido
CONTROL_RECETA = RECETAS[len(RECETAS) // 3][1]
control_pw = hashlib.sha256(CONTROL_RECETA.encode()).hexdigest()
control_salt = bytes.fromhex("00112233445566 77".replace(" ", ""))
control_plano = b"5KYZdUEo39z3FPrtuX2QbbwGnNP5zTd7yyr2SC1j299sBCnWjss"  # WIF real de ejemplo
k, iv = evp_bytes_to_key(control_pw, control_salt, "sha256")
pad = 16 - (len(control_plano) % 16)
enc = Cipher(algorithms.AES(k), modes.CBC(iv), backend=default_backend()).encryptor()
control_ct = enc.update(control_plano + bytes([pad]) * pad) + enc.finalize()
TARGETS["CONTROL_PLANTADO"] = (control_salt, control_ct)
print(f"  control plantado: receta #{len(RECETAS)//3}, {len(control_ct)} B\n")

# ------------------------------------------------------------------ el barrido
PW_FORMS = ["sha256hex", "sha256HEX", "literal"]
MDS = ["sha256", "md5"]

n_dec = 0
n_pad = 0
hits = []
control_visto = False

print("=" * 78)
print("BARRIDO")
print("=" * 78)

for lbl, respuesta in RECETAS:
    formas = {
        "sha256hex": hashlib.sha256(respuesta.encode()).hexdigest(),
        "sha256HEX": hashlib.sha256(respuesta.encode()).hexdigest().upper(),
        "literal": respuesta,
    }
    for fname, pw in formas.items():
        for md in MDS:
            for tname, (salt, ct) in TARGETS.items():
                n_dec += 1
                try:
                    k, iv = evp_bytes_to_key(pw, salt, md)
                    clean = unpad(aes_dec(k, iv, ct))
                except Exception:
                    continue
                if clean is None:
                    continue
                n_pad += 1
                r = printable_ratio(clean)
                run = longest_printable_run(clean)
                txt = clean.decode("latin1", errors="replace")
                kind = looks_like_key(txt)
                pal = palabras_en(clean)
                if run >= 20 or kind or pal:
                    kind = f"{kind or ''} run={run} pal={pal}"
                    if tname == "CONTROL_PLANTADO":
                        control_visto = True
                    hits.append((tname, lbl, fname, md, r, kind, clean))

# ------------------------------------------------------------------ resultados
print(f"\ndescifrados           : {n_dec:,}")
print(f"padding-ok            : {n_pad}   (esperados por azar: {n_dec/255:.1f})")
print(f"hits etapa 2          : {len(hits)}")
print(f"control plantado      : {'APARECE ✓  (el barrido es valido)' if control_visto else 'NO APARECE ✗  (el cero NO vale)'}")

reales = [h for h in hits if h[0] != "CONTROL_PLANTADO"]
print(f"hits en candados reales: {len(reales)}")
print()
for tname, lbl, fname, md, r, kind, clean in reales:
    print(f"  >>> {tname} | {lbl} | {fname}/{md} | ratio={r:.0%} | {kind}")
    print(f"      {clean[:120]!r}")

if not reales:
    print("  (ninguno)")
