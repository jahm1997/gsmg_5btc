import json, os

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"
d = json.load(open(os.path.join(BASE_DIR, "bloques_salphaseion.json")))
dbbi = d["dbbi"]
faed = d["faed"]

# El método exacto de agda y cfob:
# 1. Mapear letras a dígitos
# 2. Interpretar como entero en Base 10
# 3. Convertir a hex
# 4. Decodificar hex como ASCII

def decode_base16_method(text, name=""):
    print(f"\n=== PROBANDO MÉTODO AGDA/CFOB SOBRE {name} ({len(text)} chars) ===")
    m = {c: str(i+1) for i, c in enumerate("abcdefghi")}
    m['o'] = '0'
    
    # Variante 1: a=1..i=9 (sin cero)
    digits_19 = ''.join(m.get(c, '0') for c in text)
    num_19 = int(digits_19)
    hex_19 = hex(num_19)[2:]
    if len(hex_19) % 2 != 0: hex_19 = '0' + hex_19
    try:
        raw_bytes_19 = bytes.fromhex(hex_19)
        printable_19 = sum(1 for b in raw_bytes_19 if 32 <= b <= 126) / len(raw_bytes_19)
        sample_19 = raw_bytes_19.decode('latin1', errors='ignore')
        print(f"Variante 1-9 (Base 10 -> Base 16): ratio printable={printable_19:.1%}")
        print(f"  Primeros 60 bytes ASCII: {sample_19[:60]!r}")
    except Exception as e:
        print("Error variante 1-9:", e)

    # Variante 2: ¿Y si a=0..h=7, i=8? (Base 9)
    try:
        m_base9 = {c: str(i) for i, c in enumerate("abcdefghi")}
        digits_b9 = ''.join(m_base9.get(c, '0') for c in text)
        num_b9 = int(digits_b9, 9)
        hex_b9 = hex(num_b9)[2:]
        if len(hex_b9) % 2 != 0: hex_b9 = '0' + hex_b9
        raw_bytes_b9 = bytes.fromhex(hex_b9)
        printable_b9 = sum(1 for b in raw_bytes_b9 if 32 <= b <= 126) / len(raw_bytes_b9)
        sample_b9 = raw_bytes_b9.decode('latin1', errors='ignore')
        print(f"Variante Base 9 -> Base 16: ratio printable={printable_b9:.1%}")
        print(f"  Primeros 60 bytes ASCII: {sample_b9[:60]!r}")
    except Exception as e:
        print("Error variante base 9:", e)

decode_base16_method(dbbi, "dbbi")
decode_base16_method(faed, "faed")

