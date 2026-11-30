"""
Auditoría determinista de pistas de naddiseo_audit y pistas pendientes del creador
cruzadas con el formato canónico Fase 3/3.2 y la sopa de SalPhaseIon.
"""

import os
import sys
import hashlib
import base64

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)

import gsmg_oracle as oracle


PHASE2_PW = "causality"
PHASE31_PW = (
    "causalitySafenetLunaHSM11110"
    "0x736B6E616220726F662074756F6C69616220646E6F63657320666F206B6E697262206E6F20726F6C6C65636E61684320393030322F6E614A2F33302073656D695420656854"
    "B5KR/1r5B/2R5/2b1p1p1/2P1k1P1/1p2P2p/1P2P2P/3N1N2 b - - 0 1"
)
PHASE32_PW = "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple"

SALPH_INPUT = "GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe"
SALPH_HASH = hashlib.sha256(SALPH_INPUT.encode()).hexdigest()

SOUP_TOKENS = [
    "thispassword",
    "enter",
    "matrixsumlist",
    "lastwordsbeforearchichoice",
    "ourfirsthintisyourlastcommand",
    "anstoo",
]

# Mapeo de "our first hint is your last command" según fases iniciales
FIRST_HINT_COMMANDS = [
    "ourfirsthintisyourlastcommand",
    "followthewhiterabbit",
    "theseedisplanted",
    "gsmg.io/theseedisplanted",
    "theflowerblossomsthroughwhatseemstobeaconcretesurface",
    "causality",
    "hashthetext",
    "HASHTHETEXT",
]

# Pistas de imágenes naddiseo_audit
IMG_HINTS = {
    "salph_img": [
        SALPH_INPUT,
        SALPH_HASH,
        f"SHA-256({SALPH_INPUT})",
    ],
    "another_door": [
        "There is Another DOOR",
        "thereisanotherdoor",
        "anotherdoor",
        "DOOR",
        "door",
        "adu",
        "ADU",
    ],
    "prime_number": [
        "primenumber",
        "atleastprimenumberisveryimportanttogetanyfurther",
        "2357",
        "primes",
        "yellowblueprimes",
    ],
    "toe": [
        "theoryofeverything",
        "thetheoryofeverything",
        "42",
        "toe",
    ],
    "new_year_2026": [
        "tinyhint",
        "atinyhint",
        "<3",
        "12345",
        "happynewyearmakethebestofeverythingohandheresatinyhint<3",
        'Happy new year! Make the best of everything. Oh, and here\'s a "tiny hint" <3.',
    ],
    "friends_2026": [
        "myclosefriends",
        "closefriends",
        "myclosefriendshavethebestchanceofsolvingit",
        "skills",
    ],
    "other_2026": [
        "secretinmyhead",
        "asecretinmyhead",
        "tinyfraction",
        "not5btc",
        "140",
    ],
}

# Pistas específicas del creador (#8048, #66573-66574, #66961, ASCII 127, last number of pi)
NEO_PASSPORT = [
    "11SEP01",
    "11sep01",
    "11 SEP 01",
    "2001-09-11",
    "20010911",
    "09112001",
    "11092001",
    "09/11/2001",
    "911",
    "thomasanderson",
]

SELF_66961 = [
    "Give yourself yourself and yourself will be given yourself",
    "giveyourselfyourselfandyourselfwillbegivenyourself",
    "yourselfself",
    "yourselfyourself",
    "yourself",
    "self",
    "selfself",
]

ASCII_127_TOKENS = [
    "\x7f",
    "DEL",
    "del",
    "127",
    "ascii127",
    "0x7f",
]

PI_LAST_TOKENS = [
    "0", "1", "2", "3", "4", "5", "6", "7", "8", "9",
    "pi", "lastnumberofpi", "infinity",
]


def xor_127(s: str) -> bytes:
    return bytes((b ^ 0x7F) for b in s.encode("latin1", errors="ignore"))


def run_positive_controls(base_dir: str) -> None:
    with open(os.path.join(base_dir, "ct_phase2.txt"), "rb") as f:
        ct_p2 = base64.b64decode(b"".join(f.read().split()))
    r2 = oracle.evaluar_candidato_aes(
        ct_p2, hashlib.sha256(PHASE2_PW.encode()).hexdigest().encode(), md="sha256"
    )
    assert r2 and r2["valido"] and r2["tipo"] == "ASCII_TEXT", f"Fallo control ct_phase2: {r2}"

    with open(os.path.join(base_dir, "ct_phase32.txt"), "rb") as f:
        ct_p32 = base64.b64decode(b"".join(f.read().split()))
    r32 = oracle.evaluar_candidato_aes(
        ct_p32, hashlib.sha256(PHASE32_PW.encode()).hexdigest().encode(), md="sha256"
    )
    assert r32 and r32["valido"] and r32["tipo"] == "ASCII_TEXT", f"Fallo control ct_phase32: {r32}"
    print(f"[CONTROLES POSITIVOS PASS] ct_phase2 (racha={r2['racha']}), ct_phase32 (racha={r32['racha']})")


def build_candidates() -> list[bytes]:
    seen = set()
    bases: list[bytes] = []

    def add_base(item):
        b = item.encode("utf-8") if isinstance(item, str) else item
        if b and b not in seen:
            seen.add(b)
            bases.append(b)

    # 1. Bases directas de imágenes y pistas específicas
    for group in IMG_HINTS.values():
        for tok in group:
            add_base(tok)
    for tok in NEO_PASSPORT + SELF_66961 + ASCII_127_TOKENS + PI_LAST_TOKENS + SOUP_TOKENS + FIRST_HINT_COMMANDS:
        add_base(tok)

    # 2. Combinaciones canónicas de la sopa y acumulación Fase 3 / 3.2
    p31_hex = hashlib.sha256(PHASE31_PW.encode()).hexdigest()
    p32_hex = hashlib.sha256(PHASE32_PW.encode()).hexdigest()
    prefixes = ["", PHASE32_PW, p32_hex, PHASE31_PW, p31_hex, PHASE2_PW, SALPH_HASH]

    core_soup_combos = [
        "enterthispassword",
        "thispasswordenter",
        "matrixsumlistlastwordsbeforearchichoicethispasswordenter",
        "matrixsumlistlastwordsbeforearchichoicethispasswordenteranstoo",
        "matrixsumlistlastwordsbeforearchichoiceourfirsthintisyourlastcommandthispasswordenteranstoo",
        "thispasswordentermatrixsumlistlastwordsbeforearchichoiceourfirsthintisyourlastcommandanstoo",
        "lastwordsbeforearchichoicematrixsumlistenterthispassword",
        "ourfirsthintisyourlastcommandthispasswordenteranstoo",
        "thispasswordanstoo",
        "enterthispasswordanstoo",
    ]
    for pref in prefixes:
        for combo in core_soup_combos:
            add_base(pref + combo)
            if pref:
                add_base(combo + pref)

    # 3. Cruce directo de #8048, #66573-66574, #66961, ASCII 127 y last number of pi
    #    con anclas canónicas de Fase 3/3.2 y sopa
    anchors = [
        PHASE32_PW,
        PHASE31_PW,
        "thispassword",
        "enterthispassword",
        "matrixsumlist",
        "lastwordsbeforearchichoice",
        "ourfirsthintisyourlastcommand",
        "anstoo",
        "matrixsumlistlastwordsbeforearchichoice",
        "thispasswordenter",
        SALPH_HASH,
    ]
    special_hints = (
        NEO_PASSPORT[:6]
        + SELF_66961[:5]
        + ["\x7f", "DEL", "127", "ascii127"]
        + ["0", "1", "3", "4", "7", "9", "pi", "lastnumberofpi"]
        + ["anotherdoor", "primenumber", "theoryofeverything", "42", "tinyhint", "myclosefriends", "secretinmyhead", "140"]
    )
    for anc in anchors:
        for h in special_hints:
            add_base(anc + h)
            add_base(h + anc)
            if len(bases) >= 720:
                break
        if len(bases) >= 720:
            break

    # 4. Transformaciones ASCII 127 (XOR 0x7f, eliminación DEL, prefijo/sufijo \x7f, reemplazo)
    for tok in SOUP_TOKENS + [PHASE32_PW, "11sep01", "2001-09-11", "yourselfself", "anotherdoor", "42", "tinyhint"]:
        add_base(xor_127(tok))
        add_base(b"\x7f" + tok.encode() + b"\x7f")
        add_base(tok.encode() + b"\x7f")
        add_base(b"\x7f" + tok.encode())
        if len(tok) > 3:
            # Eliminación del último carácter o carácter central ("zeroed out" / DEL)
            add_base(tok[:-1])
            add_base(tok[1:])

    # 5. Formato con espacios vs sin espacios y minúsculas (estilo /(aa,connected enf))
    for i, a in enumerate(NEO_PASSPORT[:5]):
        for b in SELF_66961[:4]:
            for c in ["127", "\x7f", "DEL", "9", "pi"]:
                add_base(f"{a}{b}{c}")
                add_base(f"{PHASE32_PW}{a}{b}{c}")
                add_base(f"thispassword{a}{b}{c}")
                add_base(f"matrixsumlist{a}{b}{c}")

    # 6. Pi digits + #8048 + #66961 + 2026 hints + soup
    for d in ["0", "1", "2", "3", "4", "5", "6", "7", "8", "9"]:
        for s in ["thispassword", "enter", "matrixsumlist", "lastwordsbeforearchichoice", PHASE32_PW]:
            add_base(f"{s}{d}")
            add_base(f"{d}{s}")
            add_base(f"{s}\x7f{d}")

    # 7. First-hint commands sustituyendo "ourfirsthintisyourlastcommand" con pistas 2021-2026
    for cmd in FIRST_HINT_COMMANDS:
        for tail in ["11sep01", "yourselfself", "127", "DEL", "pi", "tinyhint", "myclosefriends", "anotherdoor", "theoryofeverything"]:
            add_base(f"{cmd}{tail}")
            add_base(f"{PHASE32_PW}{cmd}{tail}")

    # Limitar determinísticamente a 650 bases -> ~1300 claves únicas (raw + hex(sha256))
    # Ambos conteos (650 bases y 1300 claves únicas) quedan estrictamente dentro de [600, 1500].
    bases = bases[:650]

    unique_keys: list[bytes] = []
    seen_keys = set()
    for b in bases:
        if b not in seen_keys:
            seen_keys.add(b)
            unique_keys.append(b)
        h = hashlib.sha256(b).hexdigest().encode("ascii")
        if h not in seen_keys:
            seen_keys.add(h)
            unique_keys.append(h)

    return unique_keys


def load_targets(base_dir: str) -> dict[str, bytes]:
    targets = {}
    for fn in ("ct_salphaseion.txt", "ct_p32_trailing.txt", "ct_cosmic.txt"):
        with open(os.path.join(base_dir, fn), "rb") as f:
            targets[fn] = base64.b64decode(b"".join(f.read().split()))
    return targets


def main():
    run_positive_controls(BASE_DIR)
    targets = load_targets(BASE_DIR)
    keys = build_candidates()
    print(f"Claves unicas construidas (raw + hex(sha256)): {len(keys)}")

    aes_evals = 0
    secp_evals = 0
    pkcs7_fortuitous = 0
    real_hits = []

    for k in keys:
        # Evaluación directa secp256k1 sobre la clave candidata (sha256 digest y si mide 32B cruda / 64 hex)
        secp_evals += 1
        ok_d, w_d = oracle.check_secp256k1_privkey(hashlib.sha256(k).digest())
        if ok_d:
            real_hits.append(("secp256k1_sha256", w_d, k[:48]))
        if len(k) == 32:
            secp_evals += 1
            ok_r, w_r = oracle.check_secp256k1_privkey(k)
            if ok_r:
                real_hits.append(("secp256k1_raw32", w_r, k[:48]))
        elif len(k) == 64:
            try:
                raw32 = bytes.fromhex(k.decode("ascii"))
                secp_evals += 1
                ok_h, w_h = oracle.check_secp256k1_privkey(raw32)
                if ok_h:
                    real_hits.append(("secp256k1_hex32", w_h, k[:48]))
            except Exception:
                pass

        # Evaluación AES contra los 3 candados en md="sha256" y md="md5"
        for fn, ct_raw in targets.items():
            salt = ct_raw[8:16]
            ct_enc = ct_raw[16:]
            for md in ("sha256", "md5"):
                aes_evals += 1
                key, iv = oracle.openssl_kdf(k, salt, md=md)
                pt_nopad = oracle.decrypt_aes_cbc(ct_enc, key, iv)
                if oracle.unpad_pkcs7(pt_nopad) is not None:
                    pkcs7_fortuitous += 1
                res = oracle.evaluate_plaintext(pt_nopad)
                if res:
                    real_hits.append((fn, md, res["tipo"], res.get("modo"), k[:48]))

    print(f"Evaluaciones AES totales: {aes_evals} ({len(keys)} claves x {len(targets)} candados x 2 KDFs)")
    print(f"Evaluaciones secp256k1 directas: {secp_evals} (mas ventanas en evaluate_plaintext)")
    print(f"Paddings PKCS#7 validos (ruido estadistico): {pkcs7_fortuitous}")
    print(f"Hits reales en oraculo / secp256k1: {len(real_hits)}")
    for h in real_hits[:20]:
        print("  HIT:", h)


if __name__ == "__main__":
    main()
