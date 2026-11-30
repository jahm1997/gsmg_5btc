import json
import base64
import hashlib
from collections import defaultdict
from Crypto.Cipher import AES

# 1. Cargar bloques
with open('bloques_salphaseion.json', 'r') as f:
    bloques = json.load(f)

dbbi = bloques['dbbi'] # 91 chars
M91_real = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"

# Candados oficiales
candados = {}
for fname, cname in [('ct_salphaseion.txt', 'salph_inner'), ('ct_p32_trailing.txt', 'p32_trailing')]:
    with open(fname, 'rb') as f:
        candados[cname] = base64.b64decode(f.read().strip())

def decrypt_openssl(ct_raw, pwd):
    salt = ct_raw[8:16]
    ciphertext = ct_raw[16:]
    pwd_bytes = pwd.encode('utf-8')
    for hname in ['sha256', 'md5']:
        d = b''
        d_i = b''
        while len(d) < 48:
            h = hashlib.new(hname)
            h.update(d_i + pwd_bytes + salt)
            d_i = h.digest()
            d += d_i
        cipher = AES.new(d[:32], AES.MODE_CBC, d[32:48])
        try:
            pt = cipher.decrypt(ciphertext)
            pad = pt[-1]
            if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
                pt_clean = pt[:-pad]
                printable = sum(1 for b in pt_clean if 32 <= b <= 126 or b in (10, 13))
                if len(pt_clean) > 0 and printable / len(pt_clean) >= 0.85:
                    return (hname, pt_clean.decode('utf-8', errors='ignore'))
        except:
            pass
    return None

print("="*80)
print("RESOLVIENDO EL PUENTE CARDANO DE DBBI (POS 27..70: 44 CARACTERES)")
print("="*80)

# Opciones por posicion en dbbi mod 26 (+0, +9, +18)
# P[i] in {(dbbi[i] + 9*k - M91[i]) % 26}
opciones = []
for i in range(len(dbbi)):
    d = ord(dbbi[i]) - ord('a')
    m = ord(M91_real[i].lower()) - ord('a')
    opts = set()
    for k in (0, 1, 2):
        letter = chr(ord('a') + (d + 9*k - m) % 26)
        opts.add(letter)
    opciones.append(sorted(list(opts)))

# Anclas fijadas por el autor:
# pos 0..2: voz
# pos 21..26: youwon
# pos 71..74: desk
print(f"Ancla 1 (pos  0.. 2): {''.join(opciones[i][0] for i in range(3))}")
print(f"Ancla 2 (pos 21..26): {''.join(opciones[i][0] for i in range(21, 27))}")
print(f"Ancla 3 (pos 71..74): {''.join(opciones[i][0] for i in range(71, 75))}")

# Mirar el segmento intermedio 27..70
print("\nOpciones de 3 letras para el tramo 27..70 (44 letras):")
for idx in range(27, 71):
    print(f"pos {idx:2d} (M91={M91_real[idx]}, dbbi={dbbi[idx]}): {opciones[idx]}")

# Vocabulario tematico del creador para crib-dragging en este segmento:
# Temas del puzzle: terminal, seed, keys, btc, bitcoin, login, password, claim, funds, prize, half, enter, phase
cribs = [
    "takeyourprize",
    "theprivatekeys",
    "gotoyourdesk",
    "checkyourdesk",
    "onthedesk",
    "theseedisplanted",
    "lookatthedesk",
    "openwiththispassword",
    "findthekeys",
    "thehalfandbetterhalf",
    "claimyourbtc",
    "yourlastcommand",
    "nowgotodesk",
    "andgotodesk",
    "thengotodesk",
    "andquitdesk",
    "terminaldesk",
    "commanddesk"
]

print("\n--- Buscando encajes exactos de frases del autor en las opciones mod 9 ---")
for c in cribs:
    c_clean = c.replace(" ", "")
    L = len(c_clean)
    for start in range(27, 71 - L + 1):
        match = True
        for j, char in enumerate(c_clean):
            if char not in opciones[start + j]:
                match = False
                break
        if match:
            print(f"  [ENCAJE EXACTO] Frase '{c_clean}' cabe perfectamente en pos {start}..{start+L-1}!")

print("\n" + "="*80)
print("AUDITORIA DEL PUENTE FINALIZADA")
print("="*80)

