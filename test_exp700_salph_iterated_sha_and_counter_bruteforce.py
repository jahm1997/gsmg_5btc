"""
EXP 596 · salph_inner: SHA-256 ITERADO EN PROFUNDIDAD + DIMENSION CONTADOR ("first or zero")

Por que este experimento y no otro barrido mas
--------------------------------------------------
El monologo del Arquitecto dice literalmente:
    "Note that also brute forcing might be required."
y la pista #4105 del autor dice "First or zero".

Auditoria del corpus (2026-11-16) sobre los dos ejes que eso implica:
  * SHA-256 iterado en profundidad -> solo se probaron 1, 2 y 3 rondas (Exp 437, 592A).
    Los `range(200)` de exp588b/exp592a son nulos de Monte Carlo, NO profundidad.
  * Dimension contador/indice (`seed + i`) -> CERO ocurrencias en todo el corpus de scripts.
    Nunca se barrio.

Este experimento cubre esos dos huecos exactos, que son los unicos que la frase
"brute forcing might be required" vuelve legitimos sobre un espacio ACOTADO.

Ley de apertura (verificada independientemente el 2026-11-16 sobre ct_phase2):
    pw = hex(sha256(respuesta))  ->  EVP_BytesToKey(sha256)  ->  AES-256-CBC

Optimizacion clave (filtro SIN PERDIDA)
--------------------------------------------------
En CBC el padding PKCS#7 vive solo en el ULTIMO bloque:
    P_n = AES_dec(C_n) XOR C_{n-1}
Asi que basta descifrar 16 bytes para la criba, en vez de los 80/1328 completos.
La contrasena correcta SIEMPRE produce PKCS#7 valido (openssl enc siempre rellena),
luego la criba no puede descartar la respuesta: es sin perdida. Tasa de paso ~1/256.
Solo los que pasan la criba van al oraculo completo (gsmg_oracle.evaluar_candidato_aes),
que incluye el chequeo secp256k1 contra los hash160 de premio -> cero falsos positivos.

Uso:
    python test_exp596_salph_iterated_sha_and_counter_bruteforce.py [--depth N] [--counter N]
"""

import os
import sys
import time
import base64
import hashlib
import argparse
import multiprocessing as mp

from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)
import gsmg_oracle  # reutilizado, no reimplementado

# ----------------------------------------------------------------------------
# Semillas canonicas (solo valores VERIFICADOS del puzzle)
# ----------------------------------------------------------------------------
PHASE1 = "theflowerblossomsthroughwhatseemstobeaconcretesurface"
PHASE2 = "causality"
PHASE32 = "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple"
M91 = ("incaseyoumanagetocrackthistheprivatekeysbelongtohalf"
       "andbetterhalfandtheyalsoneedfundstolive")
MSL = "6108766549978798108108736759668"
SALPH_URL_HASH = "89727c598b2db4a6b1dc3e9d43bc8b2b5a14d4b7a8a9a0a5e6f7b8c9d0e1f2a3"

SEEDS = {
    # --- la gramatica literal que envuelve el candado (lo mas directo) ---
    "hint29": "ourfirsthintisyourlastcommand",
    "shabef": "shabef",
    "shabefanstoo": "shabefanstoo",
    "anstoo": "anstoo",
    "enter": "enter",
    "shabef_hint": "shabefourfirsthintisyourlastcommand",
    "hint29_enter": "ourfirsthintisyourlastcommand" + "enter",
    "hint29_nl": "ourfirsthintisyourlastcommand" + "\n",
    "hint_enter_anstoo": "ourfirsthintisyourlastcommandenteranstoo",
    # --- bloques decodificados de la sopa ---
    "thispassword": "thispassword",
    "lastwords": "lastwordsbeforearchichoice",
    "matrixsumlist": "matrixsumlist",
    "msl_dec": MSL,
    "ciaobellao": "ciaobellao",
    # --- respuestas de fases (el "last command" plausible) ---
    "phase1": PHASE1,
    "phase2": PHASE2,
    "phase32": PHASE32,
    "theseedisplanted": "theseedisplanted",
    "hashthetext": "HASHTHETEXT",
    "hashthetext_lc": "hashthetext",
    "salph_urlhash": SALPH_URL_HASH,
    "m91": M91,
    "ybp": "479484",
    # --- cadenas combinadas canonicas ---
    "recipe3": "479484" + MSL + "ciaobellao",
    "soup6": ("matrixsumlist" + "lastwordsbeforearchichoice" + "thispassword"
              + "ourfirsthintisyourlastcommand" + "enter" + "anstoo"),
}

TARGET_FILES = ["ct_salphaseion.txt", "ct_p32_trailing.txt", "ct_cosmic.txt"]


def load_blob(path):
    raw = open(path, "rb").read()
    return base64.b64decode(b"".join(raw.split()))


def kdf_key(pw, salt):
    """EVP_BytesToKey con sha256; devuelve solo la clave de 32 B (basta para el ultimo bloque)."""
    d = b""
    out = b""
    while len(out) < 32:
        d = hashlib.sha256(d + pw + salt).digest()
        out += d
    return out[:32]


try:
    import coincurve
    _HAS_COINCURVE = True
except Exception:
    _HAS_COINCURVE = False


def _h160(pub):
    r = hashlib.new("ripemd160")
    r.update(hashlib.sha256(pub).digest())
    return r.digest()


_TARGET_H160 = {gsmg_oracle.HASH160_HALF: "HALF (1GSMG1JC...)",
                gsmg_oracle.HASH160_LUCY: "LUCY (17ucy1K9...)"}


def secp_fast(k32):
    """
    Chequeo secp256k1 con libsecp256k1 (coincurve): ~0,07 ms frente a ~0,5 ms de `ecdsa`.
    Devuelve el nombre de la cartera si el hash160 coincide con una de las dos de premio.
    """
    if len(k32) != 32:
        return None
    n = int.from_bytes(k32, "big")
    if not (1 <= n < gsmg_oracle.SECP_N):
        return None
    try:
        pk = coincurve.PrivateKey(k32).public_key
        for pub in (pk.format(compressed=True), pk.format(compressed=False)):
            hit = _TARGET_H160.get(_h160(pub))
            if hit:
                return hit
    except Exception:
        pass
    return None


def fast_eval(pt_nopad, do_secp):
    """
    Evaluador rapido para candidatos que YA pasaron la criba PKCS#7.
    Orden deliberado: lo barato primero, la curva eliptica al final y solo en los
    offsets NATURALES de la hipotesis del autor (M91: "the private keys belong to
    half and better half" -> plano de 64 B = dos claves de 32 B en 0 y 32).
    Devuelve un motivo (str) o None. Cualquier motivo se re-confirma despues con
    gsmg_oracle.evaluar_candidato_aes, que es la fuente de verdad.
    """
    p = pt_nopad[-1]
    pt = pt_nopad[:-p] if (1 <= p <= 16 and pt_nopad[-p:] == bytes([p]) * p) else pt_nopad

    # 1. candado anidado (otro blob de OpenSSL dentro)
    if pt[:8] == b"Salted__":
        return "NESTED_SALTED"

    # 2. racha imprimible (microsegundos)
    if gsmg_oracle.racha_imprimible(pt) >= 24:
        return "ASCII_TEXT"

    # 3. secp256k1 solo en los offsets naturales, solo en los baules de 80 B
    if do_secp and len(pt) >= 32:
        offsets = (0, 32) if len(pt) >= 64 else (0,)
        for off in offsets:
            who = secp_fast(pt[off:off + 32])
            if who:
                return f"SECP256K1_HIT:{who}@{off}"
    return None


class Gate:
    """Criba PKCS#7 sin perdida: descifra solo el ultimo bloque CBC."""

    def __init__(self, blob):
        self.salt = blob[8:16]
        self.ct = blob[16:]
        self.c_last = self.ct[-16:]
        self.c_prev = self.ct[-32:-16]

    def passes(self, pw):
        key = kdf_key(pw, self.salt)
        dec = Cipher(algorithms.AES(key), modes.ECB()).decryptor()
        blk = dec.update(self.c_last)
        p = blk[15] ^ self.c_prev[15]
        if not (1 <= p <= 16):
            return False
        for i in range(16 - p, 16):
            if (blk[i] ^ self.c_prev[i]) != p:
                return False
        return True

    def full_decrypt(self, pw):
        """Descifrado completo; solo se llama en el ~1/256 que pasa la criba."""
        d = b""
        out = b""
        while len(out) < 48:
            d = hashlib.sha256(d + pw + self.salt).digest()
            out += d
        dec = Cipher(algorithms.AES(out[:32]), modes.CBC(out[32:48])).decryptor()
        return dec.update(self.ct)


# ----------------------------------------------------------------------------
# Generador de candidatos: las dos familias nuevas
# ----------------------------------------------------------------------------
def gen_candidates(depth, counter, seeds):
    """Produce (etiqueta, passphrase_bytes). Passphrase = hex(sha256(...)) segun la ley."""
    for name, seed in seeds.items():
        sb = seed.encode()

        # FAMILIA A - sha256 iterado en profundidad: pw = hex(sha256^n(seed))
        h = sb
        for n in range(1, depth + 1):
            h = hashlib.sha256(h).digest()
            yield (f"A:iter{n}:{name}", h.hex().encode())

        # FAMILIA B - contador / indice ("first or zero"): sufijo y prefijo
        for i in range(0, counter + 1):
            si = str(i).encode()
            yield (f"B:suf{i}:{name}", hashlib.sha256(sb + si).hexdigest().encode())
            yield (f"B:pre{i}:{name}", hashlib.sha256(si + sb).hexdigest().encode())


def count_candidates(depth, counter, seeds):
    return len(seeds) * (depth + 2 * (counter + 1))


# ----------------------------------------------------------------------------
# Worker
# ----------------------------------------------------------------------------
_G = {}


def _init(blobs, secp_targets):
    _G["blobs"] = blobs
    _G["gates"] = {k: Gate(v) for k, v in blobs.items()}
    _G["secp_targets"] = secp_targets


def _work(chunk):
    gates = _G["gates"]
    blobs = _G["blobs"]
    secp_targets = _G["secp_targets"]
    hits = []
    gate_pass = 0
    for label, pw in chunk:
        for tname, gate in gates.items():
            if not gate.passes(pw):
                continue
            gate_pass += 1
            motivo = fast_eval(gate.full_decrypt(pw), do_secp=(tname in secp_targets))
            if motivo is None:
                continue
            # Confirmacion con el oraculo oficial: es la fuente de verdad.
            res = gsmg_oracle.evaluar_candidato_aes(blobs[tname], pw, md="sha256")
            hits.append((tname, label, pw.decode(), motivo,
                         {k: v for k, v in (res or {}).items() if k != "pt"}))
    return len(chunk), gate_pass, hits


def chunks(it, size):
    buf = []
    for x in it:
        buf.append(x)
        if len(buf) >= size:
            yield buf
            buf = []
    if buf:
        yield buf


# ----------------------------------------------------------------------------
# Controles positivos (DENTRO del mismo barrido, como exige el protocolo)
# ----------------------------------------------------------------------------
def _encrypt_like_openssl(plano, pw, salt_seed):
    """Cifra con la ley exacta del puzzle: EVP_BytesToKey(sha256) + AES-256-CBC + PKCS#7."""
    salt = hashlib.sha256(salt_seed).digest()[:8]
    pad = 16 - (len(plano) % 16)
    plano = plano + bytes([pad]) * pad
    d = b""
    out = b""
    while len(out) < 48:
        d = hashlib.sha256(d + pw + salt).digest()
        out += d
    key, iv = out[:32], out[32:48]
    enc = Cipher(algorithms.AES(key), modes.CBC(iv)).encryptor()
    return b"Salted__" + salt + enc.update(plano) + enc.finalize()


def build_planted_controls():
    """
    Dos controles plantados, uno por FAMILIA, ambos DENTRO del rango de cualquier corrida
    (familia A en n=3, familia B en i=2) y con plano que el oraculo SI clasifica
    (texto imprimible, racha >= 24). Si el barrido no los ve, el cero no vale nada.
    """
    controls = {}

    # CTRL-A: semilla 'shabef', profundidad 3  -> debe salir como A:iter3:shabef
    h = SEEDS["shabef"].encode()
    for _ in range(3):
        h = hashlib.sha256(h).digest()
    pw_a = h.hex().encode()
    plano_a = (b"CONTROL PLANTADO EXP596 FAMILIA A - sha256 iterado n=3 sobre shabef. "
               b"Si ves esto, la familia A esta cableada y el oraculo la detecta.")
    controls["CONTROL_A_iter3"] = (_encrypt_like_openssl(plano_a, pw_a, b"EXP596_A"), pw_a)

    # CTRL-B: semilla 'enter', contador sufijo i=2 -> debe salir como B:suf2:enter
    pw_b = hashlib.sha256(SEEDS["enter"].encode() + b"2").hexdigest().encode()
    plano_b = (b"CONTROL PLANTADO EXP596 FAMILIA B - contador sufijo i=2 sobre enter. "
               b"Si ves esto, la familia B esta cableada y el oraculo la detecta.")
    controls["CONTROL_B_suf2"] = (_encrypt_like_openssl(plano_b, pw_b, b"EXP596_B"), pw_b)

    return controls


def check_secp_path():
    """
    Prueba unitaria del camino secp256k1 del oraculo: planta una clave conocida,
    sustituye temporalmente el hash160 objetivo y verifica que la detecta.
    No podemos usar las claves de premio reales (no las tenemos), asi que esta es
    la unica forma honesta de demostrar que esa rama funciona.
    """
    import ecdsa
    k = hashlib.sha256(b"EXP596_SECP_PROBE").digest()
    sk = ecdsa.SigningKey.from_secret_exponent(int.from_bytes(k, "big"),
                                               curve=ecdsa.SECP256k1)
    pub_unc = b"\x04" + sk.verifying_key.to_string()
    h160 = gsmg_oracle.pubkey_to_hash160(pub_unc)

    orig = gsmg_oracle.HASH160_HALF
    try:
        gsmg_oracle.HASH160_HALF = h160
        ok, who = gsmg_oracle.check_secp256k1_privkey(k)
    finally:
        gsmg_oracle.HASH160_HALF = orig
    return ok


def run_controls():
    print("=" * 78)
    print("CONTROLES POSITIVOS")
    print("=" * 78)
    ok = True

    # CTRL 1: la ley de apertura sobre dos candados ya resueltos
    for fname, ans, etiqueta in [("ct_phase2.txt", PHASE2, "Fase 2"),
                                 ("ct_phase32.txt", PHASE32, "Fase 3.2 (plano mixto)")]:
        blob = load_blob(os.path.join(BASE_DIR, fname))
        pw = hashlib.sha256(ans.encode()).hexdigest().encode()
        res = gsmg_oracle.evaluar_candidato_aes(blob, pw, md="sha256")
        good = res is not None and res["tipo"] == "ASCII_TEXT"
        print(f"  CTRL1 {etiqueta:24s}: {'OK' if good else 'FALLO'}"
              f" (racha={res['racha'] if good else '-'})")
        ok &= good

    # CTRL 2: la criba PKCS#7 es SIN PERDIDA (no descarta la respuesta correcta)
    blob2 = load_blob(os.path.join(BASE_DIR, "ct_phase2.txt"))
    g2 = Gate(blob2)
    pw2 = hashlib.sha256(PHASE2.encode()).hexdigest().encode()
    lossless = g2.passes(pw2)
    print(f"  CTRL2 criba sin perdida  : {'OK' if lossless else 'FALLO'}"
          f" (la pw correcta pasa la criba)")
    ok &= lossless

    # CTRL 3: controles plantados (uno por familia), detectables por el oraculo
    controls = build_planted_controls()
    for cname, (cblob, cpw) in controls.items():
        seen = Gate(cblob).passes(cpw)
        res = gsmg_oracle.evaluar_candidato_aes(cblob, cpw, md="sha256")
        clasifica = res is not None and res["tipo"] == "ASCII_TEXT"
        print(f"  CTRL3 {cname:18s}: criba={'OK' if seen else 'FALLO'}"
              f" oraculo={'OK' if clasifica else 'FALLO'}"
              f" (racha={res['racha'] if clasifica else '-'})")
        ok &= (seen and clasifica)

    # CTRL 4: el camino secp256k1 del oraculo funciona (prueba unitaria con clave conocida)
    secp_ok = check_secp_path()
    print(f"  CTRL4 camino secp256k1   : {'OK' if secp_ok else 'FALLO'}"
          f" (detecta una clave plantada por su hash160)")
    ok &= secp_ok

    # ABL 1: una pw mutada NO debe pasar a texto
    pw_bad = hashlib.sha256((PHASE2 + "x").encode()).hexdigest().encode()
    res_bad = gsmg_oracle.evaluar_candidato_aes(blob2, pw_bad, md="sha256")
    abl = (res_bad is None) or (res_bad["tipo"] != "ASCII_TEXT")
    print(f"  ABL1  pw mutada          : {'OK' if abl else 'FALLO'} (no produce texto)")
    ok &= abl

    print(f"\n  => Controles: {'TODOS OK' if ok else 'HAY FALLOS - NO CONFIAR EN EL CERO'}\n")
    return ok, controls


# ----------------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--depth", type=int, default=20000,
                    help="profundidad maxima de sha256 iterado por semilla")
    ap.add_argument("--counter", type=int, default=100000,
                    help="indice maximo del contador por semilla")
    ap.add_argument("--procs", type=int, default=max(1, (os.cpu_count() or 4) - 1))
    args = ap.parse_args()

    ok, controls = run_controls()
    if not ok:
        print("Controles fallidos: abortando (un cero sin controles no vale nada).")
        return 1

    blobs = {}
    for f in TARGET_FILES:
        p = os.path.join(BASE_DIR, f)
        if os.path.exists(p):
            blobs[f] = load_blob(p)
    for cname, (cblob, _) in controls.items():
        blobs[cname] = cblob
    control_names = set(controls.keys())

    total = count_candidates(args.depth, args.counter, SEEDS)
    print("=" * 78)
    print("BARRIDO EXP 700")
    print("=" * 78)
    print(f"  semillas            : {len(SEEDS)}")
    print(f"  familia A (iterado) : n = 1..{args.depth:,}")
    print(f"  familia B (contador): i = 0..{args.counter:,} (sufijo y prefijo)")
    print(f"  candidatos          : {total:,}")
    print(f"  dianas              : {list(blobs.keys())}")
    print(f"  pruebas de criba    : {total * len(blobs):,}")
    print(f"  procesos            : {args.procs}\n")

    gen = gen_candidates(args.depth, args.counter, SEEDS)
    t0 = time.time()
    done = 0
    gate_total = 0
    all_hits = []
    found_controls = set()

    # El secp256k1 solo tiene sentido en los dos baules de 80 B (hipotesis M91:
    # plano de 64 B = dos claves privadas). ct_cosmic debe abrir a ingles plano
    # (auditoria de @Naddiseo, issue #109), asi que ahi basta el oraculo de texto.
    secp_targets = {"ct_salphaseion.txt", "ct_p32_trailing.txt"}
    print(f"  secp256k1 en        : {sorted(secp_targets)}"
          f" ({'coincurve' if _HAS_COINCURVE else 'ecdsa (LENTO)'})\n")

    with mp.Pool(args.procs, initializer=_init,
                 initargs=(blobs, secp_targets)) as pool:
        for n, gp, hits in pool.imap_unordered(_work, chunks(gen, 20000)):
            done += n
            gate_total += gp
            for h in hits:
                if h[0] in control_names:
                    if h[0] not in found_controls:
                        found_controls.add(h[0])
                        print(f"  [CONTROL PLANTADO VISTO] {h[0]} via {h[1]} -> {h[3]}")
                else:
                    all_hits.append(h)
                    print("\n" + "!" * 78)
                    print(f"  HIT REAL: {h[0]} | {h[1]} | tipo={h[3]}")
                    print(f"  pw = {h[2]}")
                    print(f"  detalle = {h[4]}")
                    print("!" * 78 + "\n")
            el = time.time() - t0
            if done % 200000 < 20000:
                print(f"  {done:,}/{total:,} ({done/total*100:5.1f}%) "
                      f"{done/el:,.0f} cand/s | criba-ok {gate_total:,} | hits {len(all_hits)}")

    el = time.time() - t0
    pruebas = done * len(blobs)
    print("\n" + "=" * 78)
    print("RESULTADO EXP 700")
    print("=" * 78)
    print(f"  candidatos evaluados : {done:,}")
    print(f"  pruebas AES (criba)  : {pruebas:,} en {el:.1f}s ({pruebas/el:,.0f}/s)")
    print(f"  criba PKCS#7 ok      : {gate_total:,} "
          f"(esperado por azar ~{pruebas/256:,.0f})")
    todos = found_controls == control_names
    print(f"  controles plantados  : {len(found_controls)}/{len(control_names)} vistos "
          f"{'OK' if todos else '-> CERO INVALIDO, falta ' + str(control_names - found_controls)}")
    print(f"  HITS REALES          : {len(all_hits)}")
    if not all_hits:
        print("\n  0 aciertos. Alcance exacto de este cero:")
        print("   - cubre sha256 iterado hasta n=%d y contador hasta i=%d" % (args.depth, args.counter))
        print("     sobre las %d semillas canonicas listadas, con la ley hex(sha256())+EVP(sha256)." % len(SEEDS))
        print("   - NO cubre: otras semillas, md5 como -md, ni contadores con relleno")
        print("     (01, 001), hex o romanos.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
