import re

with open('puzzles/gsmg_5btc/sopa_salphaseion_cruda.txt', 'r', encoding='utf-8') as f:
    sopa = f.read().strip()

parts = sopa.split('z')
sec0 = parts[0]
print(f"Longitud seccion 0: {len(sec0)}")

m = re.search(r'([ab]{104})', sec0)
if m:
    abba1 = m.group(1)
    start, end = m.span()
    dbbi = sec0[:start]
    faed = sec0[end:]
    print(f"dbbi len: {len(dbbi)}")
    print(f"abba1 len: {len(abba1)}")
    print(f"faed len: {len(faed)}")
    print(f"Total: {len(dbbi)} + {len(abba1)} + {len(faed)} = {len(dbbi)+len(abba1)+len(faed)}")
    
    bits = abba1.replace('a', '0').replace('b', '1')
    decoded = bytes(int(bits[i:i+8], 2) for i in range(0, len(bits), 8)).decode('utf-8', errors='ignore')
    print(f"abba1 decodificado (a=0,b=1): '{decoded}'")
    
    print("\nContenido de dbbi (91 chars):")
    print(dbbi)
    
    print("\nPrimeros 100 chars de faed (570 chars):")
    print(faed[:100])

