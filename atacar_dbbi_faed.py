#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Extraer y atacar los bloques 'dbbi' (91) y 'faed' (570) de la sopa SalPhaseIon.
"""
import re, math, itertools

# ---- Extraer la sopa desde el README local ----
path = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\gsmg_repo\README.md"
lines = open(path, encoding='utf-8').read().splitlines()

# la sopa está en la línea que empieza con "> d b b i"
soup_line = None
for ln in lines:
    if ln.strip().startswith("> d b b i"):
        soup_line = ln
        break
assert soup_line, "no encontré la sopa"

# quitar '>', espacios, y marcadores markdown ** ; quedarnos con letras a-i, o, y z (separador)
clean = soup_line.replace('>', '').replace(' ', '').replace('**', '')
# solo conservar [a-i o z]
letters = [c for c in clean if c in 'abcdefghioz']

print(f"Total símbolos en la sopa: {len(letters)}")
print(f"Secuencia: {''.join(letters)}")

# separar por 'z'
chunks = []
cur = []
for c in letters:
    if c == 'z':
        if cur: chunks.append(''.join(cur)); cur = []
    else:
        cur.append(c)
if cur: chunks.append(''.join(cur))

print(f"\n{len(chunks)} chunks separados por 'z':")
for i, ch in enumerate(chunks):
    print(f"  chunk[{i}] ({len(ch)}): {ch[:50]}{'...' if len(ch)>50 else ''}")

# identificar dbbi y faed por sus prefijos
dbbi = next((c for c in chunks if c.startswith('dbbi')), None)
faed = next((c for c in chunks if c.startswith('faed')), None)
print(f"\ndbbi = {len(dbbi)} símbolos: {dbbi}")
print(f"faed = {len(faed)} símbolos (primeros 80): {faed[:80]}...")

# ---- utilidades de decodificación ----
def as_ascii_hex(big_int):
    h = hex(big_int)[2:]
    if len(h) % 2: h = '0' + h
    try:
        return bytes.fromhex(h).decode('utf-8', 'replace')
    except Exception:
        return None

def try_bases(block, label):
    """Prueba varios mapeos a dígitos y conversiones a texto."""
    print(f"\n--- {label} ({len(block)} sym) ---")
    results = []
    # mapeos: a=1..i=9 (o=0), y a=0..i=8
    for name, m in [("a=1..i=9,o=0", dict(zip('abcdefghio', '1234567890'))),
                    ("a=0..i=8", dict(zip('abcdefghi', '012345678')))]:
        digits = ''.join(m[c] for c in block if c in m)
        # interpretar como número en base b (b=9 o 10) y convertir
        for b in (9, 10, 16):
            try:
                num = int(digits, b) if all(d in '0123456789abcdefABCDEF' for d in digits) else None
            except Exception:
                num = None
            # en realidad: interpretar 'digits' como número en base b
            try:
                num = int(digits, b)
                # probar: big-int -> bytes (raw), y big-int -> hex -> ascii
                raw = num.to_bytes((num.bit_length()+7)//8, 'big')
                txt = raw.decode('utf-8','replace')
                printable = sum(1 for x in raw if 32<=x<127)/max(1,len(raw))
                if printable > 0.7 and len(raw) >= 4:
                    results.append((name, b, 'raw', txt[:60], printable))
                ah = as_ascii_hex(num)
                if ah and sum(1 for x in ah if x.isprintable())/max(1,len(ah)) > 0.7:
                    results.append((name, b, 'hex-ascii', ah[:60], None))
            except Exception:
                pass
    for r in results:
        print(f"  {r}")
    if not results:
        print("  (sin resultado legible en los mapeos/bases probados)")

# ---- decodificar ----
try_bases(dbbi, "dbbi")
try_bases(faed, "faed")

# ---- ¿dbbi es binario a/b? ----
for name, block in [("dbbi", dbbi), ("faed", faed)]:
    if set(block) <= set('ab'):
        bits = ''.join('1' if c=='b' else '0' for c in block)
        txt = ''.join(chr(int(bits[i:i+8],2)) for i in range(0, len(bits)-7, 8))
        print(f"\n{name} como binario a/b -> {txt!r}")

# ---- rejilla 7x13 para dbbi ----
if dbbi and len(dbbi) == 91:
    print("\ndbbi como rejilla 7x13:")
    for r in range(7):
        print("  ", ' '.join(dbbi[r*13:(r+1)*13]))
    print("dbbi como rejilla 13x7:")
    for r in range(13):
        print("  ", ' '.join(dbbi[r*7:(r+1)*7]))

# ---- verificar hipótesis 'yellowblueprimes' / 'yinyang' ----
targets = ['yellowblueprimes', 'yinyang']
print("\n--- ¿los bloques codifican las hipótesis? ---")
for t in targets:
    th = t.encode().hex()
    print(f"  {t!r} -> hex {th}")
