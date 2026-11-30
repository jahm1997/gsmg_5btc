"""
EXP 628 - Las DOS instrucciones de la Fase 3.2 que no intervinieron en M91.

Contexto medido (ver INDICE_CANONICO_OBJETOS.md):
  - "One for one, four for one"            -> escapes VIC 1 y 4        [CONSUMIDO]
  - "A fubcd-king & oracle-queen, thingky mvps" -> tablero VIC 28 celdas [CONSUMIDO]
  - Esos dos producen M91 desde VIC_DIGITS. Verificado: 21 de 28 codigos usados,
    los 7 codigos 10(.) y 44..49(.JQZXW) con 0 apariciones.

Quedan SIN CONSUMIR exactamente dos instrucciones:
  (I1) Zona B, de puno del autor: "the function of the you is now to return to the
       source codes allowing a temporary dissemination of the code you hopefully
       carry reinserting the prime basics"  + la anomalia final "yourselfself".
  (I2) Zona C: "Raising the stakes without extra chances of winning... on a sad
       board but as wide as the first one seen."

Tres frentes deterministas:
  FRENTE 1  diseminacion a ancho 14 + reinsercion de los "prime basics"
  FRENTE 2  el propio VIC_ALPHA_28 transpuesto a 2x14 como tabla de re-decodificacion
  FRENTE 3  "raising the stakes" = duplicacion, por la anomalia "yourselfself"

/strict-compliance:
  - Controles positivos OBLIGATORIOS con gsmg_oracle.py: ct_phase2 (racha=648) y
    ct_phase32 (racha=447). Si alguno falla, el script aborta.
  - Control positivo PLANTADO DENTRO del propio barrido (un candado sintetico
    cifrado con un candidato que la generacion produce).
  - Criba PKCS#7 sin perdida por el truco del ultimo bloque CBC.
"""
from __future__ import annotations

import base64
import hashlib
import os
import sys

from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE)

# --------------------------------------------------------------------------- #
# Objetos canonicos (todos verificados; ver INDICE_CANONICO_OBJETOS.md)
# --------------------------------------------------------------------------- #
VIC_ALPHA_28 = "FUBCDORA.LETHINGKYMVPS.JQZXW"
VIC_DIGITS = (
    "15165943121972409169171213758951813141543131412428154191312181219433121171617137"
    "149110916631213131281491109166131412199114371612126021664313711154112"
)
M91 = ("INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALF"
       "ANDTHEYALSONEEDFUNDSTOLIVE")
PHASE31_ANS = ("causalitySafenetLunaHSM11110"
               "0x736B6E616220726F662074756F6C69616220646E6F63657320666F206B6E697262"
               "206E6F20726F6C6C65636E61684320393030322F6E614A2F33302073656D695420656854"
               "B5KR/1r5B/2R5/2b1p1p1/2P1k1P1/1p2P2p/1P2P2P/3N1N2 b - - 0 1")
PHASE32_ANS = "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple"
ESC = ("1", "4")
ANCHO_PRIMER_TABLERO = 14          # "as wide as the first one seen" = tablero Genesis 14x14

# Las 21 letras realmente usadas, EN ORDEN DE TABLERO. La lista del encargo decia
# "FUBCDORALTHINGKYMVPS" (20, sin la E); la derivamos del tablero para no heredar la errata.
_cells = list(VIC_ALPHA_28)
VIC_ALPHA_21 = "".join(c for c in _cells if c != ".")
assert len(VIC_ALPHA_21) == 26, len(VIC_ALPHA_21)        # las 26 letras del tablero
VIC_USADAS_21 = "".join(dict.fromkeys(                   # las 21 que SI aparecen en VIC_DIGITS
    c for c in (_cells[:8] + _cells[9:18] + _cells[18:22])))


def board_maps():
    top = [d for d in "0123456789" if d not in ESC]
    dec = {d: _cells[i] for i, d in enumerate(top)}
    for i in range(10):
        dec[ESC[0] + str(i)] = _cells[8 + i]
        dec[ESC[1] + str(i)] = _cells[18 + i]
    return dec


DEC = board_maps()


def vic_decode(digits: str, dec: dict[str, str]) -> str:
    out, i = [], 0
    while i < len(digits):
        d = digits[i]
        if not d.isdigit():
            i += 1
            continue
        if d in ESC:
            if i + 1 < len(digits) and digits[i + 1].isdigit():
                out.append(dec.get(digits[i:i + 2], "")); i += 2
            else:
                i += 1                       # escape sin pareja: no tiene celda
        else:
            out.append(dec.get(d, "")); i += 1
    return "".join(out)


assert vic_decode(VIC_DIGITS, DEC) == M91, "el tablero canonico no reproduce M91"

# --------------------------------------------------------------------------- #
# KDF de OpenSSL y criba PKCS#7 sin perdida
# --------------------------------------------------------------------------- #
_MD = {"sha256": hashlib.sha256, "md5": hashlib.md5}


def openssl_kdf(pw: bytes, salt: bytes, md: str) -> tuple[bytes, bytes]:
    h = _MD[md]
    d, prev = b"", b""
    while len(d) < 48:
        prev = h(prev + pw + salt).digest()
        d += prev
    return d[:32], d[32:48]


class Lock:
    """Un candado AES-256-CBC. passes() descifra solo 16 bytes."""

    def __init__(self, nombre: str, raw: bytes):
        self.nombre = nombre
        self.salt = raw[8:16]
        self.ct = raw[16:]
        self.c_last = self.ct[-16:]
        self.c_prev = self.ct[-32:-16]

    def passes(self, pw: bytes, md: str) -> bool:
        key, _ = openssl_kdf(pw, self.salt, md)
        blk = Cipher(algorithms.AES(key), modes.ECB()).decryptor().update(self.c_last)
        p = blk[15] ^ self.c_prev[15]
        if not 1 <= p <= 16:
            return False
        return all((blk[i] ^ self.c_prev[i]) == p for i in range(16 - p, 16))

    def full(self, pw: bytes, md: str) -> bytes | None:
        key, iv = openssl_kdf(pw, self.salt, md)
        pt = Cipher(algorithms.AES(key), modes.CBC(iv)).decryptor().update(self.ct)
        p = pt[-1]
        if not 1 <= p <= 16 or any(b != p for b in pt[-p:]):
            return None
        return pt[:-p]


def cargar(nombre: str) -> bytes:
    with open(os.path.join(BASE, nombre)) as fh:
        return base64.b64decode("".join(fh.read().split()))


# --------------------------------------------------------------------------- #
# Lecturas de matriz
# --------------------------------------------------------------------------- #
def por_columnas(filas: list[list[str]]) -> str:
    if not filas:
        return ""
    return "".join(filas[r][c] for c in range(len(filas[0])) for r in range(len(filas)))


def por_diagonales(filas: list[list[str]]) -> str:
    h, w = len(filas), len(filas[0])
    out = []
    for s in range(h + w - 1):
        for r in range(h):
            c = s - r
            if 0 <= c < w:
                out.append(filas[r][c])
    return "".join(out)


def espiral_ccw(filas: list[list[str]]) -> str:
    """Espiral antihoraria desde fuera, como el tablero Genesis."""
    m = [list(f) for f in filas]
    out = []
    while m and m[0]:
        for f in m:                      # columna izquierda, de arriba a abajo
            out.append(f.pop(0))
        m = [f for f in m if f]
        if not m:
            break
        out.extend(m.pop())              # fila inferior, izquierda a derecha
        if m and m[0]:
            for f in reversed(m):        # columna derecha, de abajo a arriba
                out.append(f.pop())
            m = [f for f in m if f]
            if m:
                out.extend(reversed(m.pop(0)))
    return "".join(out)


LECTURAS = {"col": por_columnas, "diag": por_diagonales, "spiralccw": espiral_ccw}

# --------------------------------------------------------------------------- #
# FRENTE 1 - diseminacion a ancho 14 + reinsercion de los "prime basics"
# --------------------------------------------------------------------------- #
PRIME_BASICS = {
    "p4":      "2357",
    "p4letra": "bceg",                      # 2,3,5,7 -> b,c,e,g en a=1..i=9
    "p7":      "2 3 5 7 11 13 17".split(),
    "p7j":     "235711317",                 # los 7 primeros primos pegados
}


def frente1():
    """91 = 7x13. Para llegar a ancho 14 faltan 7 celdas: una por fila.
    Reinsertamos los 'prime basics' en esa columna 14 y leemos la matriz."""
    cands = {}
    portadores = {"M91": M91, "PHASE32_ANS": PHASE32_ANS,
                  "VIC_DIGITS": VIC_DIGITS, "VIC_ALPHA_28": VIC_ALPHA_28,
                  "VIC_USADAS_21": VIC_USADAS_21}
    for pn, port in portadores.items():
        n = len(port)
        for ancho in (13, 14, 7):
            filas = [list(port[i:i + ancho]) for i in range(0, n, ancho)]
            if len(filas) < 2:
                continue
            if len(filas[-1]) < ancho:      # ultima fila incompleta: se rellena con '.'
                filas[-1] += ["."] * (ancho - len(filas[-1]))
            for bn, basics in PRIME_BASICS.items():
                seq = list(basics) if isinstance(basics, str) else list(basics)
                for modo in ("col14", "ninguno"):
                    fl = [f[:] for f in filas]
                    if modo == "col14":
                        if ancho >= ANCHO_PRIMER_TABLERO:
                            continue        # ya tiene el ancho: nada que reinsertar
                        for r, f in enumerate(fl):
                            f.extend([str(seq[(r + k) % len(seq)])
                                      for k in range(ANCHO_PRIMER_TABLERO - ancho)])
                    for ln, lf in LECTURAS.items():
                        try:
                            v = lf(fl)
                        except Exception:
                            continue
                        if 8 <= len(v) <= 400:
                            cands.setdefault(v, "F1:%s/a%d/%s/%s/%s" % (pn, ancho, bn, modo, ln))
    return cands


# --------------------------------------------------------------------------- #
# FRENTE 2 - VIC_ALPHA_28 = 2x14, re-decodificar VIC_DIGITS
# --------------------------------------------------------------------------- #
def frente2():
    """28 = 2x14. Se relee el tablero por columnas / espiral / desplazado por los
    escapes y con cada reordenacion se vuelve a decodificar VIC_DIGITS."""
    cands = {}
    base = [list(VIC_ALPHA_28[:14]), list(VIC_ALPHA_28[14:])]
    variantes = {
        "2x14col": por_columnas(base),
        "2x14diag": por_diagonales(base),
        "2x14spiral": espiral_ccw([f[:] for f in base]),
        "14x2col": por_columnas([list(VIC_ALPHA_28[i:i + 2]) for i in range(0, 28, 2)]),
        "rot1": VIC_ALPHA_28[1:] + VIC_ALPHA_28[:1],
        "rot4": VIC_ALPHA_28[4:] + VIC_ALPHA_28[:4],
        "rev": VIC_ALPHA_28[::-1],
    }
    for vn, orden in variantes.items():
        if len(orden) != 28:
            continue
        cells = list(orden)
        top = [d for d in "0123456789" if d not in ESC]
        dec = {d: cells[i] for i, d in enumerate(top)}
        for i in range(10):
            dec[ESC[0] + str(i)] = cells[8 + i]
            dec[ESC[1] + str(i)] = cells[18 + i]
        v = vic_decode(VIC_DIGITS, dec)
        if v and v != M91:
            cands.setdefault(v, "F2:%s" % vn)
            cands.setdefault(v.lower(), "F2:%s/lower" % vn)
    return cands


# --------------------------------------------------------------------------- #
# FRENTE 3 - "raising the stakes" = duplicar, por la anomalia "yourselfself"
# --------------------------------------------------------------------------- #
def frente3():
    cands = {}
    dobles = {
        "M91x2": M91 + M91,
        "M91x2_low": (M91 + M91).lower(),
        "LIVELIVE": "LIVELIVE",
        "livelive": "livelive",
        "principleprinciple": "principleprinciple",
        "ciaobellaociaobellao": "ciaobellaociaobellao",
        "1111011110": "1111011110",
        "yourselfself": "yourselfself",
        "FUNDSTOLIVELIVE": "FUNDSTOLIVELIVE",
        "fundstolivelive": "fundstolivelive",
        "VIC_DIGITSx2": VIC_DIGITS + VIC_DIGITS,
        "sadboardsadboard": "sadboardsadboard",
        "selfself": "selfself",
    }
    for dn, v in dobles.items():
        cands.setdefault(v, "F3:%s" % dn)
        for pre_n, pre in (("P31", PHASE31_ANS), ("P32", PHASE32_ANS)):
            cands.setdefault(pre + v, "F3:%s+%s" % (pre_n, dn))
            cands.setdefault(v + pre, "F3:%s+%s" % (dn, pre_n))
    return cands


# --------------------------------------------------------------------------- #
# Controles positivos obligatorios con gsmg_oracle.py
# --------------------------------------------------------------------------- #
def controles_oraculo():
    import gsmg_oracle as ora
    casos = [("ct_phase32.txt", PHASE32_ANS, 447), ("ct_phase2.txt", "causality", 648)]
    ok = True
    for fichero, ans, racha_min in casos:
        raw = cargar(fichero)
        pw = hashlib.sha256(ans.encode()).hexdigest().encode()
        res = ora.evaluar_candidato_aes(raw, pw, md="sha256")
        r = res.get("racha") if res else None
        bien = bool(res) and r is not None and r >= racha_min
        print("  %-18s racha=%-5s (minimo %d)  %s"
              % (fichero, r, racha_min, "PASS" if bien else "FALLO"))
        ok = ok and bien
    return ok


# --------------------------------------------------------------------------- #
def main():
    print("=" * 78)
    print("EXP 628 - las dos instrucciones no consumidas de la Fase 3.2")
    print("=" * 78)
    print("\n[0] CONTROLES POSITIVOS OBLIGATORIOS (gsmg_oracle.py)")
    if not controles_oraculo():
        print("\n  ABORTADO: un control positivo del oraculo no pasa. El barrido no valdria nada.")
        return 1

    print("\n[1] GENERACION DE CANDIDATOS")
    cands: dict[str, str] = {}
    for nombre, fn in (("FRENTE 1 (ancho 14 + prime basics)", frente1),
                       ("FRENTE 2 (tablero 2x14 re-decodificado)", frente2),
                       ("FRENTE 3 (duplicacion / yourselfself)", frente3)):
        antes = len(cands)
        for k, v in fn().items():
            cands.setdefault(k, v)
        print("  %-42s +%d candidatos" % (nombre, len(cands) - antes))
    print("  TOTAL unicos: %d" % len(cands))

    # control plantado DENTRO del barrido: un candado sintetico cifrado con un
    # candidato que la generacion produce de verdad
    plantado = next(k for k, v in cands.items() if v.startswith("F3:M91x2"))
    pw_p = hashlib.sha256(plantado.encode()).hexdigest().encode()
    salt = hashlib.sha256(b"EXP628").digest()[:8]
    key, iv = openssl_kdf(pw_p, salt, "sha256")
    cuerpo = b"CONTROL POSITIVO EXP628 OK: la generacion y la criba funcionan."
    pad = 16 - len(cuerpo) % 16
    enc = Cipher(algorithms.AES(key), modes.CBC(iv)).encryptor()
    raw_p = b"Salted__" + salt + enc.update(cuerpo + bytes([pad]) * pad)

    locks = [Lock("ct_p32_trailing.txt", cargar("ct_p32_trailing.txt")),
             Lock("ct_salphaseion.txt", cargar("ct_salphaseion.txt")),
             Lock("CONTROL_PLANTADO", raw_p)]

    print("\n[2] BARRIDO  (3 modos de pw x 2 KDFs x %d candados)" % len(locks))
    modos = {
        "raw": lambda c: c.encode(),
        "sha256_hex": lambda c: hashlib.sha256(c.encode()).hexdigest().encode(),
        "double_sha256_hex": lambda c: hashlib.sha256(
            hashlib.sha256(c.encode()).hexdigest().encode()).hexdigest().encode(),
    }
    evals = criba = hits = 0
    ctrl_visto = False
    for cand, etiqueta in cands.items():
        for mn, mf in modos.items():
            pw = mf(cand)
            for md in ("sha256", "md5"):
                for L in locks:
                    evals += 1
                    if not L.passes(pw, md):
                        continue
                    criba += 1
                    pt = L.full(pw, md)
                    if pt is None:
                        continue
                    pr = sum(1 for b in pt if 32 <= b < 127) / len(pt)
                    if L.nombre == "CONTROL_PLANTADO":
                        if pr > 0.9:
                            ctrl_visto = True
                            print("  [CONTROL] visto con %s / %s / %s" % (etiqueta, mn, md))
                        continue
                    if pr > 0.85 or pt[:8] == b"Salted__":
                        hits += 1
                        print("\n  *** ACIERTO en %s ***\n  candidato=%s (%s, %s, %s)\n  %r"
                              % (L.nombre, cand[:70], etiqueta, mn, md, pt[:120]))

    esperado = evals * 0.003921569
    print("\n" + "=" * 78)
    print("RESULTADO EXP 628")
    print("  candidatos unicos          : %d" % len(cands))
    print("  evaluaciones AES           : %d" % evals)
    print("  criba PKCS#7 superada      : %d  (esperado por azar %.1f)" % (criba, esperado))
    print("  control positivo plantado  : %s" % ("VISTO OK" if ctrl_visto else "NO VISTO - barrido invalido"))
    print("  aciertos reales            : %d" % hits)
    print("=" * 78)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
