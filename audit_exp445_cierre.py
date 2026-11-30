import hashlib, math, zlib, gzip, bz2, lzma
from collections import Counter

BIN_PATH = "cosmic_decrypted_1327.bin"
K_C1_WIF = "5K2byJMssxFKuTgnk9YQjpBz5FhkwwF2LaZoAyTus8HjGEpz8AT"

def auditar_binario(path):
    with open(path, "rb") as f:
        data = f.read()
    n = len(data)
    counts = Counter(data)
    ent = -sum((c/n) * math.log2(c/n) for c in counts.values())
    chi2 = sum((counts.get(b, 0) - n/256)**2 / (n/256) for b in range(256))
    max_run = cur = 0
    for b in data:
        if 32 <= b <= 126 or b in (9, 10, 13):
            cur += 1; max_run = max(max_run, cur)
        else:
            cur = 0
    print(f"[BIN] len={n} sha256={hashlib.sha256(data).hexdigest()[:16]}...")
    print(f"      entropia={ent:.4f} (ruido~7.86) | chi2={chi2:.1f} (ruido~255±32) | uniq={len(counts)}/256 | racha_ascii={max_run}")
    print(f"      head={data[:24].hex()}")
    for name, fn in [("zlib", zlib.decompress), ("deflate", lambda d: zlib.decompress(d, -15)),
                     ("gzip", gzip.decompress), ("bz2", bz2.decompress), ("lzma", lzma.decompress)]:
        try:
            out = fn(data)
            print(f"  [!] DESCOMPRIMIDO ({name}): {len(out)} B -> {out[:80]!r}")
        except Exception:
            pass

def auditar_wif(wif):
    ALPH = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"
    if any(ch not in ALPH for ch in wif):
        print("[WIF] Inválido: contiene caracteres fuera de Base58.")
        return
    val = 0
    for ch in wif:
        val = val * 58 + ALPH.index(ch)
    raw = val.to_bytes((val.bit_length() + 7) // 8, "big")
    ok = hashlib.sha256(hashlib.sha256(raw[:-4]).digest()).digest()[:4] == raw[-4:]
    print(f"[WIF] len={len(wif)} prefix=0x{raw[0]:02x} checksum_valido={ok}")

if __name__ == "__main__":
    auditar_binario(BIN_PATH)
    if "..." not in K_C1_WIF:
        auditar_wif(K_C1_WIF)
