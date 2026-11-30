import base64
from collections import Counter
from pathlib import Path

BASE = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
raw = (BASE / "pt_phase32_completo_raw.bin").read_bytes()
lines = raw.split(b"\r\n")
print(f"Total bytes raw: {len(raw)}, total líneas (split CRLF): {len(lines)}")
for idx, ln in enumerate(lines):
    print(f"  Line {idx:2d}: len={len(ln):4d} | preview={ln[:60]!r}")

# Line 4 (0-indexed) is the 1539/1540-byte Beaufort/EBCDIC block!
ct_line = lines[4]
print(f"\n=== AUTOPSIA DE LÍNEA 5 (len={len(ct_line)} bytes) ===")
print(f"Primeros 32 bytes hex: {ct_line[:32].hex()}")
print(f"Últimos 32 bytes hex : {ct_line[-32:].hex()}")
print(f"Caracteres únicos ({len(set(ct_line))}): {sorted(set(ct_line))}")

# Decode using UTF-8 / latin1 -> check how Beaufort EBCDIC decrypts it!
# Let's check exact known decoding from architect_full_monologue.txt
mono_ref = (BASE / "architect_full_monologue.txt").read_text(encoding="utf-8", errors="ignore").strip()
print(f"\nReferencia architect_full_monologue.txt len={len(mono_ref)}")
print(f"Inicio ref: {mono_ref[:80]}")
print(f"Final ref : {mono_ref[-80:]}")

# Let's reproduce the exact decryption from ct_line to mono_ref!
# First decode ct_line as UTF-8 or latin1? Let's check!
try:
    ct_utf8 = ct_line.decode("utf-8")
    print(f"ct_line como UTF-8: len={len(ct_utf8)} chars (¡OJO! vs {len(ct_line)} bytes)")
except UnicodeDecodeError as e:
    ct_utf8 = None
    print(f"ct_line NO es UTF-8 válido: {e}")

ct_lat1 = ct_line.decode("latin1")
print(f"ct_line como latin1: len={len(ct_lat1)} chars")

# In EBCDIC cp037 / cp500, let's check what mapping converts ct_line (or ct_utf8) + key THEMATRIXHASYOU -> mono_ref!
# Wait: compare length of ct_line vs mono_ref!
# ct_line bytes vs mono_ref chars:
print(f"len(ct_line bytes)={len(ct_line)}, len(ct_utf8)={len(ct_utf8) if ct_utf8 else 'N/A'}, len(mono_ref)={len(mono_ref)}")

# If len(ct_line) == 1539 and len(mono_ref) == 1539, check byte-by-byte relationship with key THEMATRIXHASYOU!
key = "THEMATRIXHASYOU"
if len(ct_line) == len(mono_ref):
    # Check EBCDIC cp037 byte values!
    for enc in ("cp037", "cp500", "latin1"):
        diffs_beau = []
        diffs_vig = []
        for i in range(min(40, len(ct_line))):
            c = ct_line[i]
            p = mono_ref[i].encode(enc)[0]
            k = key[i % len(key)].lower().encode(enc)[0]
            k_up = key[i % len(key)].upper().encode(enc)[0]
            diffs_beau.append((c + p - k) % 256)
            diffs_vig.append((c - p - k) % 256)
        print(f"  {enc} (low key) beau_const={len(set(diffs_beau))} unique, vig_const={len(set(diffs_vig))} unique")

# Find exact per-position mapping between ct_line and mono_ref!
# Wait: check if mono_ref[i] is a deterministic function of (ct_line[i], i % 15)!
if len(ct_line) == len(mono_ref):
    # Check byte distribution per key slot (mod 15)
    by_slot = [{} for _ in range(15)]
    conflicts = []
    for i in range(len(ct_line)):
        slot = i % 15
        c = ct_line[i]
        p = mono_ref[i]
        if c in by_slot[slot] and by_slot[slot][c] != p:
            conflicts.append((i, slot, hex(c), by_slot[slot][c], p))
        by_slot[slot][c] = p
    print(f"\nConsistencia biyectiva mod 15 (THEMATRIXHASYOU): conflictos = {len(conflicts)}")
    for cf in conflicts[:20]:
        print("  CONFLICTO:", cf)

    # Check if Beaufort over a custom 26-char EBCDIC or standard table matches 100% of all 1539 bytes!
    # Also check EVERY unusual byte / typo / anomaly in mono_ref!
    print("\n=== INSPECCIÓN DE ANOMALÍAS Y TYPOS EN MONO_REF (1539 chars) ===")
    non_lower = [(i, ch) for i, ch in enumerate(mono_ref) if not ('a' <= ch <= 'z')]
    print(f"Caracteres no a-z en mono_ref: {non_lower}")
    # Check if ct_line has ANY trailing/extra bytes or unusual characters
    print(f"Bytes en ct_line fuera de los vistos en los primeros 1500: {set(ct_line[1500:]) - set(ct_line[:1500])}")
    # Search for double words / typos in mono_ref
    for needle in ["yourselfself", "youyou", "waisting", "prices", "throphies", "fourty", "ciaobellao", "twentythree", "sixteen", "seven", "prime", "source", "brute"]:
        pos = mono_ref.find(needle)
        print(f"  '{needle:14s}' at index {pos:4d} (pos%15={pos%15 if pos>=0 else -1:2d}): ...{mono_ref[max(0,pos-12):pos+len(needle)+12] if pos>=0 else 'NOT FOUND'}...")
else:
    print("Longitudes difieren! Revisando codificación exacta...")
    # Print mapping of first 30 bytes of ct_line vs first 30 chars of mono_ref
    for i in range(30):
        print(f"  i={i:2d}: ct_byte=0x{ct_line[i]:02x} ({chr(ct_line[i])!r}) | ref={mono_ref[i]!r} | key={key[i%15]}")
