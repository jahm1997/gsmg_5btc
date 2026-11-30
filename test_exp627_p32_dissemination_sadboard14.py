"""
EXP 627 - Dissemination ancho 14 + primos, Sad Board 2x14 y anomalia "yourselfself".

=========================================================================
  AVISO: ESTE FICHERO ES UNA RECONSTRUCCION, NO EL ORIGINAL
=========================================================================
El script original de este experimento (creado el 2026-11-17 por otra sesion)
fue SOBRESCRITO por error y no era recuperable: no habia copia, el fichero era
untracked, y su ejecucion no dejo salida en disco.

Esta reconstruccion se escribio el 2026-11-17 a partir de la UNICA fuente que
quedo: la descripcion de las transformaciones en la tarjeta Exp 627 del
MAPA_GSMG.html. Es funcionalmente equivalente a lo que la tarjeta describe,
pero NO es el mismo codigo, asi que sus conteos no tienen por que coincidir
con los del original (261 strings base -> 783 candidatos -> 3.132 evals).
Cualquier diferencia de conteo es de la reconstruccion, no un resultado nuevo.

La verificacion independiente de los mismos tres frentes, con su propio codigo
y su propio conteo, esta en test_exp628_p32_dissemination_sadboard14_verificacion.py.
=========================================================================

Las dos instrucciones de la Fase 3.2 que NO intervinieron en producir M91:
  (I1) Zona B, de puno del autor: "...return to the source codes allowing a
       temporary dissemination of the code you hopefully carry reinserting the
       prime basics" + la anomalia final "yourselfself" (offset 1475).
  (I2) Zona C: "Raising the stakes without extra chances of winning... on a sad
       board but as wide as the first one seen."

/strict-compliance:
  - Controles positivos OBLIGATORIOS con gsmg_oracle.py: ct_phase2 (racha=648)
    y ct_phase32 (racha=447). El script ABORTA si alguno falla.
  - Control positivo PLANTADO DENTRO del barrido.
  - Criba PKCS#7 sin perdida por el truco del ultimo bloque CBC.
  - El conteo de evaluaciones se reporta SOLO sobre los 2 candados reales, para
    que sea comparable con el 3.132 del original.
"""
from __future__ import annotations

import base64
import hashlib
import os
import sys
import time

from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE)

# --------------------------------------------------------------------------- #
# Objetos canonicos. Ver INDICE_CANONICO_OBJETOS.md
# --------------------------------------------------------------------------- #
VIC_ALPHA_28 = "FUBCDORA.LETHINGKYMVPS.JQZXW"
# VIC_ALPHA_20 es la forma que usaba el script original. Lleva una errata: le
# falta la E, asi que son 20 letras y no las 21 que de verdad usa VIC_DIGITS.
# Se conserva para que la reconstruccion sea fiel; la correcta esta debajo.
VIC_ALPHA_20 = "FUBCDORALTHINGKYMVPS"
VIC_USADAS_21 = "FUBCDORA" + "LETHINGKY" + "MVPS"      # las 21 reales, del tablero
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
FEN_P3 = "B5KR/1r5B/2R5/2b1p1p1/2P1k1P1/1p2P2p/1P2P2P/3N1N2 b - - 0 1"
ESC = ("1", "4")
ANCHO_PRIMER_TABLERO = 14          # tablero Genesis 14x14
PRIMOS_7 = [2, 3, 5, 7, 11, 13, 17]

_cells = list(VIC_ALPHA_28)


def board_dec(cells: list[str]) -> dict[str, str]:
    top = [d for d in "0123456789" if d not in ESC]
    dec = {d: cells[i] for i, d in enumerate(top)}
    for i in range(10):
        dec[ESC[0] + str(i)] = cells[8 + i]
        dec[ESC[1] + str(i)] = cells[18 + i]
    return dec


def vic_decode(digits: str, dec: dict[str, str], esc: tuple[str, str] = ESC) -> str:
    """Los escapes se pasan como parametro: nada de mutar estado global."""
    out, i = [], 0
    while i < len(digits):
        d = digits[i]
        if not d.isdigit():
            i += 1
            continue
        if d in esc:
            if i + 1 < len(digits) and digits[i + 1].isdigit():
                out.append(dec.get(digits[i:i + 2], "")); i += 2
            else:
                i += 1
        else:
            out.append(dec.get(d, "")); i += 1
    return "".join(out)


assert vic_decode(VIC_DIGITS, board_dec(_cells)) == M91, "el tablero no reproduce M91"

# --------------------------------------------------------------------------- #
# KDF de OpenSSL + criba PKCS#7 sin perdida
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
    def __init__(self, nombre: str, raw: bytes, real: bool = True):
        self.nombre = nombre
        self.real = real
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
# Las 6 lecturas que cita la tarjeta
# --------------------------------------------------------------------------- #
def r_filas(m):      return "".join("".join(f) for f in m)
def r_columnas(m):   return "".join(m[r][c] for c in range(len(m[0])) for r in range(len(m)))


def r_serpiente(m):
    out = []
    for i, f in enumerate(m):
        out.extend(f if i % 2 == 0 else list(reversed(f)))
    return "".join(out)


def r_diagonales(m):
    h, w = len(m), len(m[0])
    return "".join(m[r][s - r] for s in range(h + w - 1)
                   for r in range(h) if 0 <= s - r < w)


def r_espiral_ccw(m):
    g, out = [list(f) for f in m], []
    while g and g[0]:
        for f in g:
            out.append(f.pop(0))
        g = [f for f in g if f]
        if not g:
            break
        out.extend(g.pop())
        if g and g[0]:
            for f in reversed(g):
                out.append(f.pop())
            g = [f for f in g if f]
            if g:
                out.extend(reversed(g.pop(0)))
    return "".join(out)


def r_espiral_cw(m):
    g, out = [list(f) for f in m], []
    while g and g[0]:
        out.extend(g.pop(0))
        if g and g[0]:
            for f in g:
                out.append(f.pop())
            g = [f for f in g if f]
        if g:
            out.extend(reversed(g.pop()))
        if g and g[0]:
            for f in reversed(g):
                out.append(f.pop(0))
            g = [f for f in g if f]
    return "".join(out)


LECTURAS = {"filas": r_filas, "col": r_columnas, "serp": r_serpiente,
            "diag": r_diagonales, "spiralccw": r_espiral_ccw, "spiralcw": r_espiral_cw}


def rejilla(s: str, ancho: int, relleno: str = ".") -> list[list[str]]:
    filas = [list(s[i:i + ancho]) for i in range(0, len(s), ancho)]
    if filas and len(filas[-1]) < ancho:
        filas[-1] += [relleno] * (ancho - len(filas[-1]))
    return filas


# --------------------------------------------------------------------------- #
# FRENTE 1 - diseminacion a ancho 14 + reinsercion de los prime basics
# --------------------------------------------------------------------------- #
def frente1() -> dict[str, str]:
    """91 = 7x13; para llegar al ancho 14 del primer tablero falta 1 celda por
    fila = 7 celdas. Ahi se reinsertan los primos. Tambien el triangulo
    superior T_13 = 91 dentro de una rejilla 14x14."""
    out: dict[str, str] = {}
    portadores = {"M91": M91, "PHASE32_ANS": PHASE32_ANS, "VIC_DIGITS": VIC_DIGITS,
                  "VIC_ALPHA_20": VIC_ALPHA_20, "VIC_ALPHA_28": VIC_ALPHA_28}
    for pn, port in portadores.items():
        # (a) 7x13 -> 7x14 metiendo un primo por fila en la columna 14
        base13 = rejilla(port, 13)
        for etiqueta, seq in (("p7", PRIMOS_7), ("p4", [2, 3, 5, 7])):
            g = [f[:] for f in base13]
            for r, f in enumerate(g):
                f.append(str(seq[r % len(seq)]))
            for ln, lf in LECTURAS.items():
                v = lf(g)
                if 8 <= len(v) <= 420:
                    out.setdefault(v, "F1a:%s/%s/%s" % (pn, etiqueta, ln))
        # (b) triangulo superior T_13 = 91 dentro de 14x14
        tri = [["." for _ in range(14)] for _ in range(14)]
        k = 0
        for r in range(14):
            for c in range(r, 14):
                if k < len(port):
                    tri[r][c] = port[k]; k += 1
        for ln, lf in LECTURAS.items():
            v = lf(tri).replace(".", "")
            if 8 <= len(v) <= 420:
                out.setdefault(v, "F1b:%s/T13/%s" % (pn, ln))
        # (c) ancho 14 directo, sin reinsercion
        for ln, lf in LECTURAS.items():
            v = lf(rejilla(port, 14)).replace(".", "")
            if 8 <= len(v) <= 420:
                out.setdefault(v, "F1c:%s/a14/%s" % (pn, ln))
    return out


# --------------------------------------------------------------------------- #
# FRENTE 2 - el sad board: VIC_ALPHA_28 como 2x14, re-decodificando VIC_DIGITS
# --------------------------------------------------------------------------- #
def frente2() -> dict[str, str]:
    out: dict[str, str] = {}
    base2x14 = rejilla(VIC_ALPHA_28, 14)
    variantes: dict[str, str] = {}
    for ln, lf in LECTURAS.items():
        variantes["2x14_" + ln] = lf(base2x14)
    for ln, lf in LECTURAS.items():
        variantes["14x2_" + ln] = lf(rejilla(VIC_ALPHA_28, 2))
    for d in (1, -1, 4, -4, 14):
        variantes["shift%+d" % d] = VIC_ALPHA_28[d % 28:] + VIC_ALPHA_28[:d % 28]
    for vn, orden in variantes.items():
        if len(orden) != 28:
            continue
        cells = list(orden)
        for swap in (False, True):
            esc = ("4", "1") if swap else ESC
            top = [d for d in "0123456789" if d not in esc]
            dec = {d: cells[i] for i, d in enumerate(top)}
            for i in range(10):
                dec[esc[0] + str(i)] = cells[8 + i]
                dec[esc[1] + str(i)] = cells[18 + i]
            v = vic_decode(VIC_DIGITS, dec, esc)
            if v and v != M91 and 8 <= len(v) <= 420:
                tag = "F2:%s%s" % (vn, "/swap14" if swap else "")
                out.setdefault(v, tag)
                out.setdefault(v.lower(), tag + "/lower")
    return out


# --------------------------------------------------------------------------- #
# FRENTE 3 - raising the stakes: duplicar, por la anomalia "yourselfself"
# --------------------------------------------------------------------------- #
def frente3() -> dict[str, str]:
    out: dict[str, str] = {}
    dobles = {
        "M91x2": M91 + M91,
        "M91x2low": (M91 + M91).lower(),
        "LIVELIVE": "LIVELIVE",
        "livelive": "livelive",
        "FUNDSTOLIVELIVE": "FUNDSTOLIVELIVE",
        "principleprinciple": "principleprinciple",
        "ciaobellaociaobellao": "ciaobellaociaobellao",
        "1111011110": "1111011110",
        "yourselfself": "yourselfself",
        "selfself": "selfself",
        "sadboardsadboard": "sadboardsadboard",
        "VIC_DIGITSx2": VIC_DIGITS + VIC_DIGITS,
        "P32x2": PHASE32_ANS + PHASE32_ANS,
    }
    # FEN: variantes de cadena que la tarjeta llama tablas / ahogado / jaque continuo.
    # NOTA: son variantes DETERMINISTAS de la cadena FEN (turno, contadores,
    # duplicacion del sufijo). NO se calcularon jugadas con motor de ajedrez.
    fen = {
        "FEN_tal_cual": FEN_P3,
        "FEN_turno_w": FEN_P3.replace(" b ", " w "),
        "FEN_sufijo_x2": FEN_P3 + " b - - 0 1",
        "FEN_halfmove_50": FEN_P3.replace(" 0 1", " 50 1"),
        "FEN_tablas_75": FEN_P3.replace(" 0 1", " 100 50"),
        "FEN_sin_sufijo_x2": FEN_P3.split(" ")[0] + FEN_P3.split(" ")[0],
    }
    for grupo in (dobles, fen):
        for dn, v in grupo.items():
            out.setdefault(v, "F3:%s" % dn)
            for pn, pre in (("P31", PHASE31_ANS), ("P32", PHASE32_ANS)):
                out.setdefault(pre + v, "F3:%s+%s" % (pn, dn))
                out.setdefault(v + pre, "F3:%s+%s" % (dn, pn))
    return out


# --------------------------------------------------------------------------- #
def controles_oraculo() -> bool:
    import gsmg_oracle as ora
    ok = True
    for fichero, ans, minimo in (("ct_phase32.txt", PHASE32_ANS, 447),
                                 ("ct_phase2.txt", "causality", 648)):
        pw = hashlib.sha256(ans.encode()).hexdigest().encode()
        res = ora.evaluar_candidato_aes(cargar(fichero), pw, md="sha256")
        r = res.get("racha") if res else None
        bien = bool(res) and r is not None and r >= minimo
        print("  %-18s racha=%-5s (minimo %d)  %s"
              % (fichero, r, minimo, "PASS" if bien else "FALLO"))
        ok = ok and bien
    return ok


def main() -> int:
    print("=" * 78)
    print("EXP 627 (RECONSTRUIDO) - dissemination ancho 14, sad board 2x14, yourselfself")
    print("=" * 78)
    print("\n[0] CONTROLES POSITIVOS OBLIGATORIOS (gsmg_oracle.py)")
    if not controles_oraculo():
        print("\n  ABORTADO: un control positivo no pasa; el barrido no valdria nada.")
        return 1

    print("\n[1] GENERACION")
    cands: dict[str, str] = {}
    for nombre, fn in (("FRENTE 1 (ancho 14 + prime basics)", frente1),
                       ("FRENTE 2 (sad board 2x14)", frente2),
                       ("FRENTE 3 (duplicacion + FEN)", frente3)):
        antes = len(cands)
        for k, v in fn().items():
            cands.setdefault(k, v)
        print("  %-40s +%d" % (nombre, len(cands) - antes))
    print("  strings base unicos: %d" % len(cands))

    plantado = next(k for k, v in cands.items() if v == "F3:M91x2")
    salt = hashlib.sha256(b"EXP627_RECONSTRUIDO").digest()[:8]
    key, iv = openssl_kdf(hashlib.sha256(plantado.encode()).hexdigest().encode(), salt, "sha256")
    cuerpo = b"CONTROL POSITIVO EXP627 RECONSTRUIDO: generacion y criba correctas."
    pad = 16 - len(cuerpo) % 16
    raw_p = b"Salted__" + salt + Cipher(algorithms.AES(key), modes.CBC(iv)).encryptor().update(
        cuerpo + bytes([pad]) * pad)

    locks = [Lock("ct_p32_trailing.txt", cargar("ct_p32_trailing.txt")),
             Lock("ct_salphaseion.txt", cargar("ct_salphaseion.txt")),
             Lock("CONTROL_PLANTADO", raw_p, real=False)]

    modos = {
        "raw": lambda c: c.encode(),
        "sha256_hex": lambda c: hashlib.sha256(c.encode()).hexdigest().encode(),
        "double_sha256_hex": lambda c: hashlib.sha256(
            hashlib.sha256(c.encode()).hexdigest().encode()).hexdigest().encode(),
    }
    print("\n[2] BARRIDO (3 modos de pw x 2 KDFs x 2 candados reales)")
    t0 = time.time()
    ev_real = criba_real = hits = 0
    ctrl = False
    for cand, etiqueta in cands.items():
        for mn, mf in modos.items():
            pw = mf(cand)
            for md in ("sha256", "md5"):
                for L in locks:
                    if L.real:
                        ev_real += 1
                    if not L.passes(pw, md):
                        continue
                    pt = L.full(pw, md)
                    if pt is None:
                        continue
                    if L.real:
                        criba_real += 1
                    pr = sum(1 for b in pt if 32 <= b < 127) / len(pt)
                    if not L.real:
                        if pr > 0.9:
                            ctrl = True
                            print("  [CONTROL] visto con %s / %s / %s" % (etiqueta, mn, md))
                        continue
                    if pr > 0.85 or pt[:8] == b"Salted__":
                        hits += 1
                        print("\n  *** ACIERTO en %s ***\n  %s (%s, %s, %s)\n  %r"
                              % (L.nombre, cand[:70], etiqueta, mn, md, pt[:120]))
    dt = time.time() - t0

    print("\n" + "=" * 78)
    print("RESULTADO EXP 627 (RECONSTRUIDO)")
    print("  strings base unicos            : %d" % len(cands))
    print("  candidatos (base x 3 modos)    : %d" % (len(cands) * 3))
    print("  evaluaciones AES (2 reales)    : %d  en %.2fs" % (ev_real, dt))
    print("  criba PKCS#7 en los reales     : %d  (esperado por azar %.1f)"
          % (criba_real, ev_real * 0.003921569))
    print("  control positivo plantado      : %s" % ("VISTO OK" if ctrl else "NO VISTO - INVALIDO"))
    print("  aciertos reales                : %d" % hits)
    print("-" * 78)
    print("  el original declaraba: 261 strings base -> 783 candidatos -> 3.132 evals.")
    print("  esta reconstruccion no tiene por que dar los mismos conteos (ver cabecera).")
    print("=" * 78)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
