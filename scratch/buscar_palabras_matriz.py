import re
from pathlib import Path

tail_64 = "xcpkwgbnaxdgjgdunnvmpabtafpaaxmjylzbuwerdnxydeskuobxcamvdjlqtsga"

rows = [tail_64[i*8:(i+1)*8] for i in range(8)]
cols = [''.join(tail_64[r*8 + c] for r in range(8)) for c in range(8)]
diag1 = ''.join(tail_64[i*8 + i] for i in range(8))
diag2 = ''.join(tail_64[i*8 + (7-i)] for i in range(8))

lines = {}
for i, r in enumerate(rows):
    lines[f"Fila {i}"] = r
    lines[f"Fila {i} Rev"] = r[::-1]
for i, c in enumerate(cols):
    lines[f"Col {i}"] = c
    lines[f"Col {i} Rev"] = c[::-1]
lines["Diag1"] = diag1
lines["Diag1 Rev"] = diag1[::-1]
lines["Diag2"] = diag2
lines["Diag2 Rev"] = diag2[::-1]

# Load an English word list if available, or common Dutch/English words
common_words = {
    # English
    "desk", "smg", "gsmg", "jrk", "you", "won", "vic", "cam", "nut", "dud", "bad", "bed", "red",
    "war", "raw", "man", "pan", "fan", "dan", "box", "fox", "hex", "bit", "byte", "net", "web",
    "sad", "pawn", "king", "rook", "seed", "door", "adu", "rab", "cat", "dog", "key", "half", "lucy",
    "btc", "yin", "yang", "god", "math", "civ", "fresco", "fubcd",
    # Dutch
    "uwer", "mes", "nut", "van", "een", "het", "der", "den", "aan", "bij", "met", "nog", "wel",
    "wie", "wat", "waar", "hoe", "zoek", "vind", "deur", "rood", "wit", "geel", "blauw", "koning"
}

print("=== COINCIDENCIAS LÉXICAS DIRECTAS EN FILAS Y COLUMNAS ===")
for name, s in lines.items():
    found = []
    for l in range(3, len(s)+1):
        for start in range(len(s) - l + 1):
            sub = s[start:start+l]
            if sub in common_words:
                found.append((start, sub))
    if found:
        print(f"{name:12s}: {s:8s} -> {found}")
