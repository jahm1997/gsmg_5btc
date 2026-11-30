"""
Exp 517 — Auditoría Forense Completa de Imágenes (PNG Chunks, Trailing IEND, Canal Alfa y LSB multi-offset):
Inspecciona todas las imágenes en `gsmg_repo/` más `graphic_salphaseion.png` y `graphic_cosmicduality.png`:
1) Modo nativo, dimensiones, existencia de canal Alfa (RGBA) o paleta (P).
2) Chunks PNG completos (incluyendo `tEXt`, `zTXt`, `iTXt`, `pHYs`, `tIME`, chunks desconocidos y bytes tras `IEND`).
3) Búsqueda de rachas ASCII imprimibles (>= 8 chars) en LSB de canales R, G, B, A,
   por filas y por columnas, y en los 8 offsets de bit (0..7).
"""

import os
import re
import struct
import zlib
import numpy as np
from PIL import Image

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"

def parse_png_chunks(path: str):
    data = open(path, "rb").read()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        return None, 0
    pos = 8
    chunks = []
    iend_end = len(data)
    while pos + 8 <= len(data):
        length = struct.unpack(">I", data[pos:pos+4])[0]
        ctype = data[pos+4:pos+8].decode("latin1")
        cdata = data[pos+8:pos+8+length]
        chunks.append((ctype, length, cdata if ctype in ("tEXt", "zTXt", "iTXt", "IHDR", "pHYs", "tIME") or ctype not in ("IDAT", "IEND", "PLTE") else b""))
        pos += 12 + length
        if ctype == "IEND":
            iend_end = pos
            break
    trailing = len(data) - iend_end
    return chunks, trailing

def find_ascii_runs_in_bits(bits: np.ndarray, min_len: int = 8):
    # Probamos 8 offsets de bit (0..7) con packbits
    best_runs = []
    flat = bits.astype(np.uint8)
    for off in range(8):
        sub = flat[off:]
        n_bytes = len(sub) // 8
        if n_bytes < min_len:
            continue
        arr_b = np.packbits(sub[:n_bytes * 8]).tobytes()
        for m in re.finditer(rb"[\x20-\x7e]{" + str(min_len).encode() + rb",}", arr_b):
            best_runs.append((off, m.start(), m.group().decode("ascii")))
    return best_runs

def main():
    targets = [
        os.path.join(BASE_DIR, "gsmg_repo", "SalPhaselonCosmicDuality.png"),
        os.path.join(BASE_DIR, "gsmg_repo", "puzzle.png"),
        os.path.join(BASE_DIR, "gsmg_repo", "theseedisplanted.png"),
        os.path.join(BASE_DIR, "gsmg_repo", "phase2.png"),
        os.path.join(BASE_DIR, "gsmg_repo", "phase3.png"),
        os.path.join(BASE_DIR, "gsmg_repo", "photo_2020-04-26_09-24-30.jpg"),
        os.path.join(BASE_DIR, "graphic_salphaseion.png"),
        os.path.join(BASE_DIR, "graphic_cosmicduality.png"),
    ]

    print("=" * 80)
    print("EXP 517: AUDITORÍA FORENSE DE IMÁGENES (CHUNKS PNG, IEND, ALFA, LSB MULTI-OFFSET)")
    print("=" * 80)

    for path in targets:
        if not os.path.exists(path):
            print(f"[NO EXISTE] {path}")
            continue
        name = os.path.relpath(path, BASE_DIR)
        im = Image.open(path)
        print(f"\n--- {name} | size={im.size} | mode={im.mode} | format={im.format} ---")

        if path.lower().endswith(".png"):
            chunks, trailing = parse_png_chunks(path)
            chunk_summary = [(ct, ln) for ct, ln, _ in chunks]
            print(f"  PNG chunks: {chunk_summary} | trailing_after_IEND={trailing} bytes")
            for ct, ln, cd in chunks:
                if ct in ("tEXt", "iTXt"):
                    print(f"    [{ct}]: {cd!r}")
                elif ct == "zTXt":
                    try:
                        k, rest = cd.split(b"\x00", 1)
                        dec = zlib.decompress(rest[1:])
                        print(f"    [zTXt {k.decode('latin1')}]: {dec!r}")
                    except Exception as e:
                        print(f"    [zTXt raw]: {cd[:60]!r} ({e})")
                elif ct not in ("IHDR", "IDAT", "IEND", "PLTE", "sRGB", "gAMA", "pHYs", "cHRM"):
                    print(f"    [EXTRA CHUNK {ct} ({ln}B)]: {cd[:80]!r}")

        arr = np.array(im)
        if arr.ndim == 2:
            channels = [("GRAY", arr)]
        else:
            names = ["R", "G", "B", "A"][:arr.shape[2]]
            channels = [(names[i], arr[..., i]) for i in range(arr.shape[2])]
            if "A" in names:
                a_ch = arr[..., 3]
                print(f"  Canal Alfa stats: min={a_ch.min()}, max={a_ch.max()}, unique={len(np.unique(a_ch))}")

        for cname, ch in channels:
            lsb = ch & 1
            ratio = float(lsb.mean())
            runs_row = find_ascii_runs_in_bits(lsb.flatten(), min_len=9)
            runs_col = find_ascii_runs_in_bits(lsb.T.flatten(), min_len=9)
            if runs_row or runs_col or not (0.45 <= ratio <= 0.55):
                print(f"  [{cname}] LSB 1s={ratio:.4f} | runs_row(>=9)={len(runs_row)} | runs_col(>=9)={len(runs_col)}")
                for off, pos, txt in (runs_row + runs_col)[:5]:
                    print(f"     off={off} pos={pos}: {txt!r}")
            else:
                print(f"  [{cname}] LSB 1s={ratio:.4f} | 0 rachas ASCII >= 9")

if __name__ == "__main__":
    main()
