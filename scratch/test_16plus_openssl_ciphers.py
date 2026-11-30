import base64
import hashlib
import os
import sys
from pathlib import Path
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend
from Crypto.Cipher import AES, DES, DES3, Blowfish, CAST, ARC2, ARC4
from Crypto.Util.Padding import pad, unpad

BASE = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
sys.path.insert(0, str(BASE))
import gsmg_oracle

BLOBS = {
    "p32_trailing": base64.b64decode("".join((BASE / "ct_p32_trailing.txt").read_text().split())),
    "salph_inner":  base64.b64decode("".join((BASE / "ct_salphaseion.txt").read_text().split())),
    "cosmic":       base64.b64decode("".join((BASE / "ct_cosmic.txt").read_text().split())),
}

def evp_kdf(pw: bytes, salt: bytes, klen: int, ivlen: int, md: str):
    dg = hashlib.sha256 if md == "sha256" else hashlib.md5
    d = b""
    out = b""
    while len(out) < klen + ivlen:
        d = dg(d + pw + salt).digest()
        out += d
    return out[:klen], out[klen:klen + ivlen]

# Build 18+ OpenSSL standard ciphers/modes (including STREAM modes CTR/CFB/OFB/RC4 and Camellia/SEED!)
def make_dec_cryptography(alg_cls, mode_cls, klen, ivlen, is_stream=False):
    def fn(ct, k, iv):
        m = mode_cls(iv) if ivlen > 0 else mode_cls()
        dec = Cipher(alg_cls(k), m, backend=default_backend()).decryptor()
        return dec.update(ct) + dec.finalize()
    def enc_fn(pt, k, iv):
        m = mode_cls(iv) if ivlen > 0 else mode_cls()
        enc = Cipher(alg_cls(k), m, backend=default_backend()).encryptor()
        data = pt if is_stream else pad(pt, alg_cls.block_size // 8)
        return enc.update(data) + enc.finalize()
    return fn, enc_fn, klen, ivlen, is_stream

def make_dec_pycrypto(cls, mode, klen, ivlen, blk, is_stream=False):
    def fn(ct, k, iv):
        if cls is DES3: k = DES3.adjust_key_parity(k)
        if cls is ARC4:
            return ARC4.new(k).decrypt(ct)
        elif mode == cls.MODE_ECB:
            return cls.new(k, mode).decrypt(ct)
        else:
            return cls.new(k, mode, iv=iv).decrypt(ct)
    def enc_fn(pt, k, iv):
        if cls is DES3: k = DES3.adjust_key_parity(k)
        data = pt if is_stream else pad(pt, blk)
        if cls is ARC4:
            return ARC4.new(k).encrypt(data)
        elif mode == cls.MODE_ECB:
            return cls.new(k, mode).encrypt(data)
        else:
            return cls.new(k, mode, iv=iv).encrypt(data)
    return fn, enc_fn, klen, ivlen, is_stream

CIPHERS = {
    "aes-256-ctr":      make_dec_cryptography(algorithms.AES, modes.CTR, 32, 16, True),
    "aes-256-cfb":      make_dec_cryptography(algorithms.AES, modes.CFB, 32, 16, True),
    "aes-256-ofb":      make_dec_cryptography(algorithms.AES, modes.OFB, 32, 16, True),
    "aes-192-ctr":      make_dec_cryptography(algorithms.AES, modes.CTR, 24, 16, True),
    "aes-192-cfb":      make_dec_cryptography(algorithms.AES, modes.CFB, 24, 16, True),
    "aes-192-ofb":      make_dec_cryptography(algorithms.AES, modes.OFB, 24, 16, True),
    "aes-128-ctr":      make_dec_cryptography(algorithms.AES, modes.CTR, 16, 16, True),
    "aes-128-cfb":      make_dec_cryptography(algorithms.AES, modes.CFB, 16, 16, True),
    "aes-128-ofb":      make_dec_cryptography(algorithms.AES, modes.OFB, 16, 16, True),
    "camellia-256-cbc": make_dec_cryptography(algorithms.Camellia, modes.CBC, 32, 16, False),
    "camellia-256-cfb": make_dec_cryptography(algorithms.Camellia, modes.CFB, 32, 16, True),
    "camellia-256-ofb": make_dec_cryptography(algorithms.Camellia, modes.OFB, 32, 16, True),
    "camellia-128-cbc": make_dec_cryptography(algorithms.Camellia, modes.CBC, 16, 16, False),
    "des-cbc":          make_dec_pycrypto(DES, DES.MODE_CBC, 8, 8, 8, False),
    "des-ede3-cfb":     make_dec_pycrypto(DES3, DES3.MODE_CFB, 24, 8, 8, True),
    "des-ede3-ofb":     make_dec_pycrypto(DES3, DES3.MODE_OFB, 24, 8, 8, True),
    "bf-cfb":           make_dec_pycrypto(Blowfish, Blowfish.MODE_CFB, 16, 8, 8, True),
    "bf-ofb":           make_dec_pycrypto(Blowfish, Blowfish.MODE_OFB, 16, 8, 8, True),
    "rc4":              make_dec_pycrypto(ARC4, 0, 16, 0, 1, True),
}
# Try adding SEED if supported by installed cryptography
try:
    CIPHERS["seed-cbc"] = make_dec_cryptography(algorithms.SEED, modes.CBC, 16, 16, False)
except Exception:
    pass

# POSITIVE CONTROL FOR EVERY SINGLE CIPHER!
test_pt = b"THIS_IS_A_POSITIVE_CONTROL_FOR_ALL_OPENSSL_CIPHERS_AND_MODES_64B"
test_salt = b"87654321"
test_pw = b"control_pw"
for cname, (dec_fn, enc_fn, klen, ivlen, is_st) in CIPHERS.items():
    k, iv = evp_kdf(test_pw, test_salt, klen, ivlen, "sha256")
    ct = enc_fn(test_pt, k, iv)
    out = dec_fn(ct, k, iv)
    if not is_st:
        out = out[:len(test_pt)]
    assert out == test_pt, f"Control falló en {cname}!"
print(f"[PASS] Controles positivos verificados en TODOS los {len(CIPHERS)} cifrados/modos OpenSSL!")

# High-value candidate vocabulary (canonical + anstoo/NL/Cypherpunk/ASN1)
base_cands = [
    "causality", "thematrixhasyou", "THEMATRIXHASYOU", "theseedisplanted",
    "gsmg.io/theseedisplanted", "matrixsumlist", "6108766549978798108108736759668",
    "lastwordsbeforearchichoice", "ciaobellao", "thispassword", "enter",
    "ourfirsthintisyourlastcommand", "shabefourfirsthintisyourlastcommand",
    "shabef", "anstoo", "shabefanstoo", "yinyang", "yingyang", "salphaseion",
    "salvation", "yellowblueprimes", "479484", "HASHTHETEXT", "hashthetext",
    "5ac407837447fba24ba2802e4d1e9aecb4580aa29fef1088cc387c180b746f75",
    "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32",
    "theflowerblossomsthroughwhatseemstobeaconcretesurface",
    "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple",
    "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE",
    "incaseyoumanagetocrackthistheprivatekeysbelongtohalfandbetterhalfandtheyalsoneedfundstolive",
    "halfandbetterhalf", "HALFANDBETTERHALF", "sadboard", "FUBCDORA.LETHINGKYMVPS.JQZXW",
    "oneforonefourforone", "15165943121972409169171213758951813141543131412428154191312181219433121171617137149110916631213131281491109166131412199114371612126021664313711154112",
    # NL / Cypherpunk / ASN.1 / Hal Finney / anstoo hypotheses
    "aanstoot", "aanstonds", "aanstootgeven", "digicash", "davidchaum", "chaum",
    "ecash", "aantonop", "andreasantonopoulos", "asn1", "d2i", "rpow",
    "halfinney", "franfinney", "runningbitcoin", "als", "bmoney", "weidai",
    "bitgold", "nickszabo", "hashcash", "adamback", "cypherpunk", "cypherpunks",
    "anst00", "1nst00", "ans2", "anstwo", "200", "2000",
    "4794846108766549978798108108736759668ciaobellao",
    "4794846108766549978798108108736759668ciaobellao8686",
    "4794846108766549978798108108736759668ciaobellaoyinyang",
]

pws = set()
for s in base_cands:
    b = s.encode("utf-8")
    pws.add(b)
    pws.add(hashlib.sha256(b).hexdigest().encode("ascii"))

print(f"Passphrases: {len(pws)} × {len(CIPHERS)} cifrados × 2 KDF × 2 candados (p32_trailing, salph_inner)...")
MAGIC_PREFIXES = (b"\x89PNG", b"GIF8", b"\xff\xd8\xff", b"PK\x03\x04", b"\x1f\x8b", b"<svg", b"Salted__")

ops = 0
hits = []
for bname in ("p32_trailing", "salph_inner"):
    ct_raw = BLOBS[bname]
    salt = ct_raw[8:16]
    ct_enc = ct_raw[16:]
    for cname, (dec_fn, _, klen, ivlen, is_st) in CIPHERS.items():
        for md in ("sha256", "md5"):
            for pw in pws:
                ops += 1
                k, iv = evp_kdf(pw, salt, klen, ivlen, md)
                pt = dec_fn(ct_enc, k, iv)
                # Check printable run >= 24 (works for BOTH stream and block modes!)
                r = gsmg_oracle.racha_imprimible(pt)
                if r >= 24:
                    hits.append((bname, cname, md, pw[:40], f"ASCII_RUN={r}", pt[:64]))
                elif any(pt.startswith(mp) for mp in MAGIC_PREFIXES):
                    hits.append((bname, cname, md, pw[:40], "MAGIC_IMG", pt[:40]))
                else:
                    # Also check 64-byte secp256k1 pair on block modes ONLY when PKCS#7 padding is valid
                    if not is_st:
                        pt_u = gsmg_oracle.unpad_pkcs7(pt)
                        if pt_u and len(pt_u) >= 32:
                            res = gsmg_oracle.check_secp256k1_matches(pt_u)
                            if res:
                                hits.append((bname, cname, md, pw[:40], "SECP_HIT", res))

print(f"Total ops (19+ cifrados/modos OpenSSL): {ops:,} | HITS: {len(hits)}")
for h in hits:
    print("  >>> HIT:", h)
