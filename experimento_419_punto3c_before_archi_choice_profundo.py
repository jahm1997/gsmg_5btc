# experimento_419_punto3c_before_archi_choice_profundo.py
import sys
import os
import hashlib
import base64
from Crypto.Cipher import AES

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"

with open(os.path.join(BASE_DIR, "ct_cosmic.txt"), "rb") as f:
    raw = f.read().strip()

blob = base64.b64decode(raw) if not raw.startswith(b"Salted__") else raw
salt = blob[8:16]
ct = blob[16:]

# Analicemos exhaustivamente todas las frases de lastwordsbeforearchichoice:
# 1. Frases exactas del discurso del Arquitecto en Matrix Reloaded antes de la eleccion
phrases_matrix = [
    "the problem is choice",
    "there are two doors",
    "the door to your right leads to the source",
    "the door to your left leads back to the matrix",
    "which brings us at last to the moment of truth",
    "the system is worth hundred fourty of the investment",
    "worth hundred fourty of the investment",
    "worth hundred fourty",
    "hundred fourty",
    "hundred forty",
    "twenty three ciphers sixteen encryptions seven intertwined passwords bruteforcing might be required",
    "you have no control",
    "she is going to die",
    "nothing you can do to stop it",
    "ciaobellao",
    "ciao bella",
    "Raising the stakes without extra chances of winning",
    "A fubcd-king & oracle-queen, thingky mvps, on a sad board but as wide as the universe",
    "One for one, four for one",
    "Wake up, you... I've designed you a beautiful strategic position"
]

# Variantes de yellowblueprimes:
ybp_vals = ["1113", "11 13", "143", "479484", "479 484", "479,484"]

# matrixsumlist:
msl_vals = ["6108766549978798108108736759668"]

# yinyang (valores canónicos derivados de la celda F y del balance 86/86):
yy_vals = [
    "F", "f", "e8", "e7", "74", "7,4", "102",
    "8686", "86/86", "86 86", "86", "172",
    "zero", "zeroed", "yinyang", "yin yang"
]

print(f"Total combinaciones a evaluar: {len(ybp_vals)} x {len(msl_vals)} x {len(phrases_matrix)} x {len(yy_vals)} x 2 separadores = {len(ybp_vals)*len(msl_vals)*len(phrases_matrix)*len(yy_vals)*2}")

def evp_key_iv(password_bytes, salt_bytes, kdf_name):
    dg = hashlib.md5 if kdf_name == "md5" else hashlib.sha256
    d = b""
    d_i = b""
    while len(d) < 48:
        h = dg()
        if d_i:
            h.update(d_i)
        h.update(password_bytes)
        h.update(salt_bytes)
        d_i = h.digest()
        d += d_i
    return d[:32], d[32:48]

tested = 0
pads = 0
hits = []

for i1 in ybp_vals:
    for i2 in msl_vals:
        for p in phrases_matrix:
            # Formatos de la frase: directa, minúsculas sin espacios, minúsculas sin puntuación
            p_variants = [
                p.lower(),
                p.lower().replace(" ", "").replace(",", "").replace(".", "").replace("'", "").replace("&", "")
            ]
            for i3 in p_variants:
                for i4 in yy_vals:
                    for sep in ["", " "]:
                        pw_str = f"{i1}{sep}{i2}{sep}{i3}{sep}{i4}"
                        pw_bytes_list = [
                            pw_str.encode('utf-8', errors='ignore'),
                            hashlib.sha256(pw_str.encode()).hexdigest().encode('ascii')
                        ]
                        for b_cand in pw_bytes_list:
                            for kdf in ["sha256", "md5"]:
                                tested += 1
                                k, iv = evp_key_iv(b_cand, salt, kdf)
                                cipher = AES.new(k, AES.MODE_CBC, iv)
                                pt = cipher.decrypt(ct)
                                pad = pt[-1]
                                if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
                                    pads += 1
                                    pt_un = pt[:-pad]
                                    printable = sum(1 for b in pt_un if 32 <= b <= 126 or b in (10, 13))
                                    ratio = printable / len(pt_un)
                                    print(f"[PAD!] KDF={kdf} Ratio={ratio:.2f} PW={b_cand[:40]}")
                                    if ratio > 0.60:
                                        print(f"*** ¡¡¡CRACK EXITOSO DE CT_COSMIC!!! ***")
                                        print(f"Password: {b_cand}")
                                        print(f"Plaintext: {pt_un[:250]}")
                                        hits.append((b_cand, kdf, pt_un))
                                        sys.exit(0)

print(f"\nEvaluacion de Punto 3.C completada. Evaluadas {tested} combinaciones. Paddings: {pads}. Hits legibles: {len(hits)}")

