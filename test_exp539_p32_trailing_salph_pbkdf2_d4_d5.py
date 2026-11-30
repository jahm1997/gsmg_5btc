"""
Exp 539: Auditoria de los 3 huecos virgenes de MAPA_ATAQUE_P32_TRAILING.md
sobre ct_p32_trailing.txt y ct_salphaseion.txt:
  1) OpenSSL -pbkdf2 (10,000 iteraciones: sha256, md5, sha1, sha512)
  2) D4 x D3: AES-128/192-CBC, AES-256-ECB, Blowfish-CBC, DES3-CBC, CAST-CBC, ARC2-CBC
     con EVP_BytesToKey (sha256, md5, sha1, sha512) sobre el vocabulario canonico del puzzle.
  3) Oraculo D5 dual: texto ASCII legible (>=90% imprimible) y payload binario exacto de 64 B.
"""

import base64
import hashlib
import time
from pathlib import Path
from Crypto.Cipher import AES, DES3, Blowfish, CAST, ARC2
from Crypto.Util.Padding import pad, unpad
import gsmg_oracle

BASE_DIR = Path(__file__).resolve().parent
SECP256K1_N = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141


def load_ct(name: str) -> bytes:
    return base64.b64decode(b"".join((BASE_DIR / name).read_bytes().split()))


def evp_bytes_to_key(password: bytes, salt: bytes, key_len: int, iv_len: int, md_name: str) -> tuple:
    total = key_len + iv_len
    d = b""
    prev = b""
    while len(d) < total:
        h = hashlib.new(md_name)
        h.update(prev + password + salt)
        prev = h.digest()
        d += prev
    return d[:key_len], d[key_len:total]


def decrypt_blob(ct_full: bytes, cipher_cls, mode: int, key: bytes, iv: bytes, blk: int):
    ct = ct_full[16:]
    if len(ct) % blk != 0:
        return None
    if mode == cipher_cls.MODE_ECB:
        raw = cipher_cls.new(key, mode).decrypt(ct)
    else:
        raw = cipher_cls.new(key, mode, iv=iv).decrypt(ct)
    try:
        return unpad(raw, blk)
    except ValueError:
        return None


def is_valid_64b_pair(pt: bytes) -> bool:
    if len(pt) != 64:
        return False
    a = int.from_bytes(pt[:32], "big")
    b = int.from_bytes(pt[32:], "big")
    if not (1 <= a < SECP256K1_N and 1 <= b < SECP256K1_N):
        return False
    # Exclude trivial low-entropy ASCII repeats
    if len(set(pt)) < 16:
        return False
    return True


def is_readable_ascii(pt: bytes) -> bool:
    if not pt:
        return False
    good = sum(1 for c in pt if 32 <= c <= 126 or c in (9, 10, 13))
    return (good / len(pt)) >= 0.90


def main():
    t0 = time.time()
    print("Hola jahm1997!")

    # 1) Controles positivos oficiales AES
    res_p2 = gsmg_oracle.evaluar_candidato_aes(
        load_ct("ct_phase2.txt"), hashlib.sha256(b"causality").hexdigest().encode("ascii"), md="sha256"
    )
    res_p32 = gsmg_oracle.evaluar_candidato_aes(
        load_ct("ct_phase32.txt"),
        hashlib.sha256(b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple").hexdigest().encode("ascii"),
        md="sha256",
    )
    assert res_p2 and res_p32
    print(f"[OK] Controles positivos oficiales: Phase2={res_p2['racha']} chars, Phase3.2={res_p32['racha']} chars")

    # 2) Controles positivos sinteticos para PBKDF2-10000 y cada algoritmo D4
    test_salt = b"12345678"
    test_pw = b"test_positive_control"
    test_msg = b"POSITIVE_CONTROL_64_BYTES_PAYLOAD_FOR_GSMG_ORACLE_VERIFICATION!!"
    assert len(test_msg) == 64

    # PBKDF2-10000 control
    dk = hashlib.pbkdf2_hmac("sha256", test_pw, test_salt, 10000, 48)
    ct_pbkdf2 = b"Salted__" + test_salt + AES.new(dk[:32], AES.MODE_CBC, iv=dk[32:48]).encrypt(pad(test_msg, 16))
    pt_pbkdf2 = decrypt_blob(ct_pbkdf2, AES, AES.MODE_CBC, dk[:32], dk[32:48], 16)
    assert pt_pbkdf2 == test_msg and is_readable_ascii(pt_pbkdf2)

    algos = [
        ("AES-256-CBC", AES, AES.MODE_CBC, 32, 16, 16),
        ("AES-192-CBC", AES, AES.MODE_CBC, 24, 16, 16),
        ("AES-128-CBC", AES, AES.MODE_CBC, 16, 16, 16),
        ("AES-256-ECB", AES, AES.MODE_ECB, 32, 0, 16),
        ("Blowfish-CBC", Blowfish, Blowfish.MODE_CBC, 16, 8, 8),
        ("DES3-CBC", DES3, DES3.MODE_CBC, 24, 8, 8),
        ("CAST-CBC", CAST, CAST.MODE_CBC, 16, 8, 8),
        ("ARC2-CBC", ARC2, ARC2.MODE_CBC, 16, 8, 8),
    ]
    for aname, cls, mode, klen, ivlen, blk in algos:
        k, iv = evp_bytes_to_key(test_pw, test_salt, klen, ivlen, "sha256")
        if cls is DES3:
            k = DES3.adjust_key_parity(k)
        enc = cls.new(k, mode) if mode == cls.MODE_ECB else cls.new(k, mode, iv=iv)
        syn = b"Salted__" + test_salt + enc.encrypt(pad(test_msg, blk))
        dec = decrypt_blob(syn, cls, mode, k, iv, blk)
        assert dec == test_msg, f"Fallo control positivo en {aname}"
    print(f"[OK] Controles positivos sinteticos PBKDF2-10000 + {len(algos)} cifrados D4 verificados")

    # 3) Vocabulario canonico del puzzle
    base_words = [
        "causality", "thematrixhasyou", "followthewhiterabbit", "theseedisplanted",
        "matrixsumlist", "lastwordsbeforearchichoice", "thispassword", "enter",
        "shabef", "anstoo", "shabefanstoo", "ourfirsthintisyourlastcommand",
        "shabefourfirsthintisyourlastcommand", "yinyang", "yingyang", "cosmicduality",
        "salphaseion", "salvation", "yellowblueprimes", "ciaobellao", "fubcdora",
        "fubcdking", "oraclequeen", "thingkymvps", "sadboard", "fubcdoraclethingkymvps",
        "fubcdkingoraclequeen", "fubcdkingoraclequeenthingkymvps",
        "raisingthestakeswithoutextrachancesofwinning",
        "afubcdkingoraclequeenthingkymvpsonasadboardbutaswideasthefirstoneseen",
        "6108766549978798108108736759668", "713", "137", "91", "479484", "51923711131723",
        "42", "101010", "fefefe", "8686", "41454542", "514", "196", "14",
        "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple",
        "safenetlunahsm11110", "11110", "eternity", "choice", "architect", "oracle",
        "nebuchadnezzar", "merovingian", "keymaker", "oneforonefourforone",
        "iamhere", "wakeupyou", "royalfork", "checkmate", "knightfork",
    ]
    pws = set()
    for w in base_words:
        b = w.encode("utf-8")
        h1 = hashlib.sha256(b).hexdigest().encode("ascii")
        h1_bin = hashlib.sha256(b).digest()
        h2 = hashlib.sha256(h1).hexdigest().encode("ascii")
        pws.update([b, h1, h1_bin, h2])

    targets = [
        ("p32_trailing", load_ct("ct_p32_trailing.txt")),
        ("salph_inner", load_ct("ct_salphaseion.txt")),
    ]

    evals = 0
    pad_ok = 0
    hits = 0

    # A) PBKDF2-10000 (AES-256-CBC y AES-128-CBC)
    for tname, blob in targets:
        salt = blob[8:16]
        for pw in sorted(pws):
            for md_name in ("sha256", "md5", "sha1", "sha512"):
                dk = hashlib.pbkdf2_hmac(md_name, pw, salt, 10000, 48)
                for klen in (32, 16):
                    evals += 1
                    pt = decrypt_blob(blob, AES, AES.MODE_CBC, dk[:klen], dk[klen:klen + 16], 16)
                    if pt is not None:
                        pad_ok += 1
                        if is_readable_ascii(pt) or is_valid_64b_pair(pt):
                            hits += 1
                            print(f"[HIT PBKDF2] {tname} AES-{klen*8} {md_name} pw={pw[:40]} -> {pt[:80]!r}")

    # B) D4 x D3 (EVP_BytesToKey con sha256, md5, sha1, sha512)
    for tname, blob in targets:
        salt = blob[8:16]
        for pw in sorted(pws):
            for md_name in ("sha256", "md5", "sha1", "sha512"):
                for aname, cls, mode, klen, ivlen, blk in algos:
                    evals += 1
                    k, iv = evp_bytes_to_key(pw, salt, klen, ivlen, md_name)
                    if cls is DES3:
                        try:
                            k = DES3.adjust_key_parity(k)
                        except ValueError:
                            continue
                    pt = decrypt_blob(blob, cls, mode, k, iv, blk)
                    if pt is not None:
                        pad_ok += 1
                        if is_readable_ascii(pt) or is_valid_64b_pair(pt):
                            hits += 1
                            print(f"[HIT D4xD3] {tname} {aname} {md_name} pw={pw[:40]} -> {pt[:80]!r}")

    exp_pad = evals / 256.0
    print("\n=== RESULTADOS EXP 539 (PBKDF2-10000 + D4 x D3 + ORACULO DUAL D5) ===")
    print(f"Passphrases unicas: {len(pws)} | Evaluaciones totales: {evals}")
    print(f"Padding PKCS#7 valido: {pad_ok} (esperado por azar: {exp_pad:.1f})")
    print(f"Hits reales (ASCII >=90% o par 64B secp256k1): {hits}")
    print(f"Tiempo: {time.time() - t0:.2f}s")


if __name__ == "__main__":
    main()
