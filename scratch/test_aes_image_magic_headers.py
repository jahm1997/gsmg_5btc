import base64
import hashlib
import itertools
import sys
from pathlib import Path

BASE = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
sys.path.insert(0, str(BASE))
import gsmg_oracle

BLOBS = {
    "cosmic":       base64.b64decode("".join((BASE / "ct_cosmic.txt").read_text().split())),
    "salph_inner":  base64.b64decode("".join((BASE / "ct_salphaseion.txt").read_text().split())),
    "p32_trailing": base64.b64decode("".join((BASE / "ct_p32_trailing.txt").read_text().split())),
}

# Binary file & image magic headers that high-entropy filters in gsmg_oracle.py would MISS!
MAGIC_SIGS = [
    (b"\x89PNG\r\n\x1a\n", "PNG"),
    (b"GIF87a", "GIF87a"),
    (b"GIF89a", "GIF89a"),
    (b"\xff\xd8\xff", "JPEG"),
    (b"BM", "BMP"),
    (b"PK\x03\x04", "ZIP"),
    (b"\x1f\x8b\x08", "GZIP"),
    (b"\x78\x9c", "ZLIB_DEF"),
    (b"\x78\xda", "ZLIB_BEST"),
    (b"RIFF", "RIFF/WEBP/WAV"),
    (b"BZh", "BZIP2"),
    (b"\xfd7zXZ\x00", "XZ"),
    (b"%PDF-", "PDF"),
    (b"<svg", "SVG"),
    (b"<?xml", "XML"),
    (b"P1\n", "PBM_ASCII"),
    (b"P4\n", "PBM_BIN"),
    (b"P5\n", "PGM_BIN"),
    (b"P6\n", "PPM_BIN"),
    (b"ID3", "MP3_ID3"),
    (b"OggS", "OGG"),
    (b"Salted__", "NESTED_OPENSSL"),
    (b"U2FsdGVkX1", "NESTED_B64_OPENSSL"),
]

# POSITIVE CONTROL: Encrypt a real PNG header with OpenSSL EVP-SHA256 + AES-256-CBC and verify detection!
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend
from Crypto.Util.Padding import pad

def check_magic(pt_nopad: bytes):
    pt = gsmg_oracle.unpad_pkcs7(pt_nopad)
    if pt is None:
        return None
    for sig, name in MAGIC_SIGS:
        if pt.startswith(sig):
            # Extra filter for 2-byte signatures (BM, zlib) to eliminate 1/65536 noise
            if len(sig) == 2:
                if name == "BMP":
                    # BMP file size in bytes 2..6 (little endian) must match len(pt)!
                    if len(pt) >= 14 and int.from_bytes(pt[2:6], "little") == len(pt):
                        return (name, pt[:32])
                elif name.startswith("ZLIB"):
                    import zlib
                    try:
                        dec = zlib.decompress(pt)
                        return (name + f"_DECOMPRESSED({len(dec)}B)", dec[:40])
                    except Exception:
                        pass
            else:
                return (name, pt[:32])
    return None

# Synthetic positive control: fake PNG (random high-entropy IDAT body so gsmg_oracle misses it, but check_magic catches it!)
import os
fake_png = b"\x89PNG\r\n\x1a\n" + os.urandom(120)
k_t, iv_t = gsmg_oracle.openssl_kdf(b"testpw", b"12345678", "sha256")
c_enc = Cipher(algorithms.AES(k_t), modes.CBC(iv_t), backend=default_backend()).encryptor().update(pad(fake_png, 16))
pt_test = gsmg_oracle.decrypt_aes_cbc(c_enc, k_t, iv_t)
assert gsmg_oracle.evaluate_plaintext(pt_test) is None, "Expected gsmg_oracle to miss high-entropy PNG!"
assert check_magic(pt_test)[0] == "PNG", "Expected check_magic to CATCH high-entropy PNG!"
print("[PASS] Control positivo: gsmg_oracle.py IGNORA un PNG cifrado de alta entropía, pero nuestro detector de cabeceras mágicas LO ATRAPA al 100%!")

# Now test cosmic, salph_inner, and p32_trailing against core recipe & phase passphrases for hidden binary images/archives!
YBP = ["479484", "484479", "963", "338659", "659338", "997", "yellowblueprimes", "2357", "159", "915", "24"]
MSL = ["6108766549978798108108736759668", "matrixsumlist", "101", "101101"]
LW  = ["ciaobellao", "lastwordsbeforearchichoice", "theproblemischoice", "choice", "ireallyhopeyouretheone"]
YY  = ["8686", "8685", "yinyang", "yingyang", "cosmicduality", "101010", "fefefe", "01", "10", "balance", "duality", "salvation", "salphaseion", ""]

cands = set()
# 1. Cosmic 4-ingredient recipes (standard order + reversed)
for ybp in YBP:
    for msl in MSL:
        for lw in LW:
            for yy in YY:
                s = ybp + msl + lw + yy
                cands.add(s)
                if yy:
                    cands.add(f"{ybp} {msl} {lw} {yy}")

# 2. All core single/phase tokens
single = [
    "theflowerblossomsthroughwhatseemstobeaconcretesurface",
    "causality",
    "causalitySafenetLunaHSM111100x736B6E616220726F662074756F6C69616220646E6F63657320666F206B6E697262206E6F20726F6C6C65636E61684320393030322F6E614A2F33302073656D695420656854B5KR/1r5B/2R5/2b1p1p1/2P1k1P1/1p2P2p/1P2P2P/3N1N2 b - - 0 1",
    "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple",
    "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE",
    "incaseyoumanagetocrackthistheprivatekeysbelongtohalfandbetterhalfandtheyalsoneedfundstolive",
    "THEMATRIXHASYOU", "thematrixhasyou", "theseedisplanted", "gsmg.io/theseedisplanted",
    "5ac407837447fba24ba2802e4d1e9aecb4580aa29fef1088cc387c180b746f75",
    "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32",
    "HASHTHETEXT", "hashthetext", "thispassword", "enter", "ourfirsthintisyourlastcommand",
    "shabefourfirsthintisyourlastcommand", "shabefanstoo", "anstoo", "FUBCDORA.LETHINGKYMVPS.JQZXW",
    "halfandbetterhalf", "HALFANDBETTERHALF", "sadboard", "oneforonefourforone",
    "15165943121972409169171213758951813141543131412428154191312181219433121171617137149110916631213131281491109166131412199114371612126021664313711154112",
]
for s in single:
    cands.add(s)

pws = set()
for s in cands:
    b = s.encode("utf-8")
    pws.add(b)
    pws.add(hashlib.sha256(b).hexdigest().encode("ascii"))

print(f"Candidatos únicos para detector de cabeceras mágicas (PNG/GIF/JPG/BMP/ZIP/SVG/ZLIB): {len(pws):,}")

ops = 0
hits = []
for bname, ct_raw in BLOBS.items():
    salt = ct_raw[8:16]
    ct_enc = ct_raw[16:]
    for pw in pws:
        for md in ("sha256", "md5"):
            ops += 1
            k, iv = gsmg_oracle.openssl_kdf(pw, salt, md=md)
            pt_nopad = gsmg_oracle.decrypt_aes_cbc(ct_enc, k, iv)
            m = check_magic(pt_nopad)
            if m:
                hits.append((bname, md, pw[:64], m[0], m[1]))

print(f"Total ops AES-Magic: {ops:,} | HITS: {len(hits)}")
for h in hits:
    print("  >>> MAGIC HIT:", h)
