# -*- coding: utf-8 -*-
"""
Evaluación Forense: Cruce de Subcadena B (56 chars) y las Sumas 172/172 de Yin/Yang (56 dígitos)
================================================================================================
Entradas:
  sub_b = "egcdgfgdbebfegbgegbggebaigcbfhgbacifgggihiaefbeididbggca" (56 caracteres, base 9: a-i)
  black (28 dígitos) = "5876564378776778597535657667" (suma = 172)
  white (28 dígitos) = "7467768954666564646797774775" (suma = 172)
  bw_56 = black + white (56 dígitos)
  wb_56 = white + black (56 dígitos)

Operaciones a Evaluar:
  1. Resta modular posicional:
     - (sub_b - bw_56) mod 26 -> Letras mayúsculas A-Z
     - (sub_b + bw_56) mod 26 -> Letras mayúsculas A-Z
     - Mismo cálculo con wb_56
  2. Resta modular mod 9 y mod 10 -> Dígitos -> BigInt Base 10 -> Hex -> ASCII (Método AGDA/CFOB)
  3. Búsqueda de palabras inglesas, palabras de salvación ("salvation", "yinyang", "peace", etc.)
  4. Oráculo OpenSSL EVP (sha256 / md5) sobre ct_salphaseion.txt (candado de salvación)
"""

import sys, os, hashlib, json
from pathlib import Path

BASE_DIR = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
sys.path.append(str(BASE_DIR))
from gsmg_oracle import evaluar_candidato_aes, check_secp256k1_privkey, cargar_4_candados

candados = cargar_4_candados(str(BASE_DIR))
ct_salph = candados["ct_salphaseion.txt"]
ct_cosmic = candados["ct_cosmic.txt"]
ct_p32 = candados["ct_p32_trailing.txt"]

sub_b = "egcdgfgdbebfegbgegbggebaigcbfhgbacifgggihiaefbeididbggca"
assert len(sub_b) == 56

black = "5876564378776778597535657667"
white = "7467768954666564646797774775"
assert len(black) == 28 and len(white) == 28
assert sum(int(d) for d in black) == 172
assert sum(int(d) for d in white) == 172

bw_56 = black + white
wb_56 = white + black

candidatos_texto = []

# 1. Modulación mod 26 (Letras A-Z)
for name_digs, digs in [("black_white", bw_56), ("white_black", wb_56)]:
    # sub - digs
    res_sub = "".join(chr(ord('A') + (ord(sub_b[i]) - ord('a') - int(digs[i])) % 26) for i in range(56))
    res_add = "".join(chr(ord('A') + (ord(sub_b[i]) - ord('a') + int(digs[i])) % 26) for i in range(56))
    candidatos_texto.append((f"{name_digs}_sub_mod26", res_sub))
    candidatos_texto.append((f"{name_digs}_add_mod26", res_add))

# 2. Modulación mod 10 y método AGDA/CFOB (BigInt Base 10 -> Hex -> ASCII)
for name_digs, digs in [("black_white", bw_56), ("white_black", wb_56)]:
    # Dígitos decimales 0-9
    digs_sub = "".join(str((ord(sub_b[i]) - ord('a') - int(digs[i])) % 10) for i in range(56))
    digs_add = "".join(str((ord(sub_b[i]) - ord('a') + int(digs[i])) % 10) for i in range(56))
    
    for d_name, d_seq in [(f"{name_digs}_digs_sub", digs_sub), (f"{name_digs}_digs_add", digs_add)]:
        val_int = int(d_seq)
        h = hex(val_int)[2:]
        if len(h) % 2 != 0: h = "0" + h
        candidatos_texto.append((f"{d_name}_num_str", d_seq))
        candidatos_texto.append((f"{d_name}_hex", h))
        try:
            raw_asc = bytes.fromhex(h).decode('latin1')
            candidatos_texto.append((f"{d_name}_ascii", raw_asc))
        except:
            pass

# 3. Directo con números de equilibrio
candidatos_texto.append(("sub_b_raw", sub_b))
candidatos_texto.append(("sub_b_upper", sub_b.upper()))
candidatos_texto.append(("bw_56_raw", bw_56))
candidatos_texto.append(("wb_56_raw", wb_56))
candidatos_texto.append(("yinyang_172", "172172"))
candidatos_texto.append(("yinyang_344", "344"))

print(f"[+] Total candidatos derivados: {len(candidatos_texto)}")

# Inspección de palabras en textos generados
palabras_interes = ["SALVATION", "YIN", "YANG", "THE", "AND", "KEY", "KEYS", "HALF", "LUCY", "PEACE", "TRUTH", "ONE", "DOOR"]
hits_palabras = []
for name, txt in candidatos_texto:
    for w in palabras_interes:
        if w in txt.upper():
            hits_palabras.append((name, w, txt))

print(f"[+] Palabras de interés encontradas: {len(hits_palabras)}")
for h in hits_palabras[:10]:
    print(f"  - [{h[0]}] Palabra: {h[1]} en: {h[2][:40]}...")

# 4. Evaluación de oráculos AES contra ct_salphaseion.txt y ct_cosmic.txt
hits_aes = []
total_evals = 0

for name, txt in candidatos_texto:
    txt_b = txt.encode('utf-8', errors='ignore')
    forms = [
        (txt_b, "raw"),
        (hashlib.sha256(txt_b).hexdigest().encode('ascii'), "sha256_hex"),
        (hashlib.sha256(txt_b).digest(), "sha256_raw")
    ]
    for cand_input, enc_type in forms:
        for md in ["sha256", "md5"]:
            total_evals += 1
            res_salph = evaluar_candidato_aes(ct_salph, cand_input, md=md)
            if res_salph and (res_salph.get("secp256k1_match") or res_salph.get("racha", 0) >= 20):
                hits_aes.append((name, "ct_salphaseion", enc_type, md, res_salph))
            res_cosmic = evaluar_candidato_aes(ct_cosmic, cand_input, md=md)
            if res_cosmic and (res_cosmic.get("secp256k1_match") or res_cosmic.get("racha", 0) >= 20):
                hits_aes.append((name, "ct_cosmic", enc_type, md, res_cosmic))

output_data = {
    "paso": "cruce_sub_b_yinyang_172",
    "total_candidatos": len(candidatos_texto),
    "total_evaluaciones": total_evals,
    "palabras_detectadas": hits_palabras,
    "hits_aes": hits_aes,
    "muestras": candidatos_texto[:8]
}

out_path = BASE_DIR / "respuestas_re_evaluacion" / "paso_cruce_sub_b_results.json"
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(output_data, f, indent=2)

print(f"\n[+] Paso completado.")
print(f"    - Evaluaciones AES: {total_evals} | Hits AES: {len(hits_aes)}")
print("\nMuestras de cadenas generadas por modulación 56 <-> 56:")
for name, txt in candidatos_texto[:6]:
    print(f"  {name:<24}: {txt[:45]}...")
