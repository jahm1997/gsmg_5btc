#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Wrapper que intercepta cualquier descifrado AES (PyCryptodome / cryptography)
en un script existente y valida cada salida con las reglas exactas de gsmg_oracle.py:
- secp256k1 (1GSMG1JC... y 17ucy1K9...)
- racha_imprimible >= 24 (ASCII y EBCDIC cp037/cp500)
- entropia baja
"""

import atexit
import math
import os
import runpy
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import gsmg_oracle

ORACLE_STATS = {"ops": 0, "hits": 0}


def eval_pt_bytes(pt_nopad: bytes):
    if not pt_nopad or len(pt_nopad) < 32:
        return
    ORACLE_STATS["ops"] += 1
    pt_unpadded = gsmg_oracle.unpad_pkcs7(pt_nopad)

    # 1. secp256k1
    if pt_unpadded and len(pt_unpadded) >= 32:
        for offset in range(len(pt_unpadded) - 31):
            ok, w = gsmg_oracle.check_secp256k1_privkey(pt_unpadded[offset:offset + 32])
            if ok:
                ORACLE_STATS["hits"] += 1
                print(f"[GSMG_ORACLE_HIT] SECP256K1_HIT wallet={w} modo=unpadded offset={offset}")
                return
    elif len(pt_nopad) >= 32:
        offsets = [0, len(pt_nopad) - 32] if len(pt_nopad) > 64 else range(len(pt_nopad) - 31)
        for offset in set(offsets):
            ok, w = gsmg_oracle.check_secp256k1_privkey(pt_nopad[offset:offset + 32])
            if ok:
                ORACLE_STATS["hits"] += 1
                print(f"[GSMG_ORACLE_HIT] SECP256K1_HIT wallet={w} modo=nopad offset={offset}")
                return

    # 2. ASCII racha >= 24
    if pt_unpadded is not None and gsmg_oracle.racha_imprimible(pt_unpadded) >= 24:
        ORACLE_STATS["hits"] += 1
        print(f"[GSMG_ORACLE_HIT] ASCII_TEXT unpadded pt={pt_unpadded[:100]!r}")
        return
    if gsmg_oracle.racha_imprimible(pt_nopad) >= 24:
        ORACLE_STATS["hits"] += 1
        print(f"[GSMG_ORACLE_HIT] ASCII_TEXT nopad pt={pt_nopad[:100]!r}")
        return

    # 3. EBCDIC cp037 / cp500
    target_p = pt_unpadded if pt_unpadded else pt_nopad
    for enc in ("cp037", "cp500"):
        try:
            eb = target_p.decode(enc, errors="ignore").encode("latin1")
            if gsmg_oracle.racha_imprimible(eb) >= 24:
                ORACLE_STATS["hits"] += 1
                print(f"[GSMG_ORACLE_HIT] EBCDIC_{enc.upper()} pt={target_p[:100]!r}")
                return
        except Exception:
            pass

    # 4. Entropia baja
    if pt_unpadded is not None and len(pt_unpadded) >= 32:
        ent = gsmg_oracle.entropia_shannon(pt_unpadded)
        umbral = min(6.8, math.log2(len(pt_unpadded)) - 0.8)
        if ent < umbral:
            ORACLE_STATS["hits"] += 1
            print(f"[GSMG_ORACLE_HIT] LOW_ENTROPY ent={ent:.2f} pt={pt_unpadded[:100]!r}")


# Patch Crypto.Cipher.AES
try:
    from Crypto.Cipher import AES as _PyAES
    _orig_aes_new = _PyAES.new

    class _WrappedCipher:
        def __init__(self, inner):
            self._inner = inner

        def decrypt(self, ct, *args, **kwargs):
            pt = self._inner.decrypt(ct, *args, **kwargs)
            eval_pt_bytes(pt)
            return pt

        def __getattr__(self, name):
            return getattr(self._inner, name)

    def _patched_aes_new(*args, **kwargs):
        return _WrappedCipher(_orig_aes_new(*args, **kwargs))

    _PyAES.new = _patched_aes_new
except Exception:
    pass

# Patch cryptography Cipher.decryptor
try:
    from cryptography.hazmat.primitives.ciphers import Cipher as _CryptoCipher
    _orig_decryptor = _CryptoCipher.decryptor

    class _WrappedDecryptor:
        def __init__(self, inner):
            self._inner = inner
            self._buf = bytearray()

        def update(self, data):
            out = self._inner.update(data)
            self._buf.extend(out)
            return out

        def finalize(self):
            out = self._inner.finalize()
            self._buf.extend(out)
            eval_pt_bytes(bytes(self._buf))
            return out

        def __getattr__(self, name):
            return getattr(self._inner, name)

    def _patched_decryptor(self):
        return _WrappedDecryptor(_orig_decryptor(self))

    _CryptoCipher.decryptor = _patched_decryptor
except Exception:
    pass


@atexit.register
def _summary():
    print(f"[GSMG_ORACLE_SUMMARY] intercepted_aes_ops={ORACLE_STATS['ops']} oracle_hits={ORACLE_STATS['hits']}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(2)
    target = sys.argv[1]
    sys.argv = sys.argv[1:]
    runpy.run_path(target, run_name="__main__")
