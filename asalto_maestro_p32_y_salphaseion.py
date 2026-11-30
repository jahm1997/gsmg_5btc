#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
asalto_maestro_p32_y_salphaseion.py
Asalto Criptográfico Sistemático a los Candados de 80 Bytes:
  - ct_p32_trailing.txt (salt b45a5e3d827593ca)
  - ct_salphaseion.txt  (salt 3ab585348552415d)

Protocolo: /strict-compliance (Modo Cognitivo de 3.er Orden)
Oráculo: gsmg_oracle.py (criterios A: secp256k1, B: hex64, C: WIF, D: ASCII >= 24)
"""

import sys
import os
import hashlib
import itertools
import time

sys.path.append(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
import gsmg_oracle

candados = gsmg_oracle.cargar_4_candados()
ct_p32 = candados["ct_p32_trailing.txt"]
ct_salph = candados["ct_salphaseion.txt"]

print(f"Candados cargados:")
print(f"  ct_p32_trailing: {len(ct_p32)}B (salt={ct_p32[8:16].hex()})")
print(f"  ct_salphaseion:  {len(ct_salph)}B (salt={ct_salph[8:16].hex()})")

# ==============================================================================
# FAMILIA 1: Candidatos para ct_p32_trailing (Tablero 14, Ajedrez FEN, Acertijo)
# ==============================================================================
p32_candidatos = set()

# 1.1 Frases y tokens del acertijo de Fase 3.2
textos_acertijo = [
    "Raising the stakes without extra chances of winning. A fubcd-king & oracle-queen, thingky mvps, on a sad board but as wide as the first one seen.",
    "Raising the stakes without extra chances of winning.",
    "A fubcd-king & oracle-queen, thingky mvps, on a sad board but as wide as the first one seen.",
    "A fubcd-king & oracle-queen, thingky mvps, on a sad board but as wide as the first one seen",
    "fubcd-king & oracle-queen, thingky mvps, on a sad board but as wide as the first one seen",
    "a fubcd king and oracle queen thingky mvps on a sad board but as wide as the first one seen",
    "fubcd king oracle queen thingky mvps",
    "fubcdkingoraclequeenthingkymvps",
    "fubcd king",
    "fubcd-king",
    "oracle queen",
    "oracle-queen",
    "thingky mvps",
    "sad board",
    "sadboard",
    "sad board 14",
    "sadboard14",
    "as wide as the first one seen",
    "aswideasthefirstoneseen",
    "board14",
    "14board",
    "14x14",
    "14",
    "the private keys belong to half and better half",
    "the private keys belong to half and better half and they also need funds to live",
    "half and better half",
    "halfandbetterhalf",
    "thehalfandthebetterhalf",
    "half",
    "betterhalf",
    "thehalf",
    "thebetterhalf",
]

for t in textos_acertijo:
    p32_candidatos.add(t)
    p32_candidatos.add(t.lower())
    p32_candidatos.add(t.upper())
    clean = "".join(c for c in t.lower() if c.isalnum())
    if clean:
        p32_candidatos.add(clean)

# 1.2 Alfabeto VIC y subgrupos de 14
# FUBCD ORALE THINGKY MVPS JQZXW (26 letras + 2 puntos)
ALF_VIC_28 = "FUBCDORALETHINGKYMVPSJQZXW.."
p32_candidatos.add("FUBCDORALETHINGKYMVPSJQZXW")
p32_candidatos.add("fubcdoralethingkymvpsjqzxw")
p32_candidatos.add("FUBCDORALETHIN") # primeras 14
p32_candidatos.add("fubcdoralethin")
p32_candidatos.add("GKYMVPSJQZXW..") # segundas 14
p32_candidatos.add("gkymvpsjqzxw")

# 1.3 Notación FEN en tablero de ancho 14
# Un tablero 14x14:
# Rey = K, Reina/Dama = Q (blancas) o k, q (negras).
# Opciones de casillas en fila 1 o fila 14:
# 'fubcd' = 5 chars -> K en pos 5. 'oracle' = 6 chars -> Q en pos 6.
fen_filas_14 = [
    "4K1Q7", "4k1q7", "5K6Q", "5k6q", "4KQ8", "5KQ7", "K5Q8", "k5q8",
    "4K1Q8", "5K1Q7", "4K6Q1", "4k6q1",
    "K13/14/14/14/14/14/14/14/14/14/14/14/14/13Q w - - 0 1",
    "4K1Q7/14/14/14/14/14/14/14/14/14/14/14/14/14 w - - 0 1",
    "4K1Q7/14/14/14/14/14/14/14/14/14/14/14/14/14 b - - 0 1",
    "4K1Q7/14/14/14/14/14/14/14/14/14/14/14/14/14",
    "4k1q7/14/14/14/14/14/14/14/14/14/14/14/14/14",
    "14/14/14/14/14/14/14/14/14/14/14/14/14/4K1Q7 w - - 0 1",
    "14/14/14/14/14/14/14/14/14/14/14/14/14/4K1Q7 b - - 0 1",
]
for f in fen_filas_14:
    p32_candidatos.add(f)

# 1.4 Coordenadas algebraicas en tablero 14x14 (columnas a..n, filas 1..14)
cols = "abcdefghijklmn"
# fubcd = columna e (5), oracle = columna f (6) o k (11)
coordenadas = [
    "e1f1", "e1k1", "e14f14", "e14k14", "e1", "f1", "e14", "f14",
    "Ke1Qf1", "ke1qf1", "Ke14Qf14", "ke14qf14", "Ke1Qk1", "ke1qk1",
    "Ke5Qf6", "ke5qf6"
]
for c in coordenadas:
    p32_candidatos.add(c)
    p32_candidatos.add(c.lower())

# 1.5 Los 149 dígitos VIC y su decodificación M91
vic_149 = "15165943121972409169171213758951813141543131412428154191312181219433121171617137149110916631213131281491109166131412199114371612126021664313711154112"
p32_candidatos.add(vic_149)

# 1.6 Encadenamiento de Fases (F1 + F2 + F3 + F3.2)
f1 = "theflowerblossomsthroughwhatseemstobeaconcretesurface"
f2 = "causality"
f3_fen = "B5KR/1r5B/2R5/2b1p1p1/2P1k1P1/1p2P2p/1P2P2P/3N1N2 b - - 0 1"
f32_ans = "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple"

p32_candidatos.add(f32_ans)
p32_candidatos.add(f"{f2}{f32_ans}")
p32_candidatos.add(f"{f1}{f2}{f32_ans}")
p32_candidatos.add(f"{f32_ans}halfandbetterhalf")
p32_candidatos.add(f"{f32_ans}thehalfandthebetterhalf")

# ==============================================================================
# FAMILIA 2: Candidatos para ct_salphaseion (Poema 2020, Sopa, Tokens, Salvation)
# ==============================================================================
salph_candidatos = set()

# 2.1 El Poema de las Rosas (14-Ene-2020)
versos_poema = [
    "Roses are White but often Red.",
    "Yellow has a number and so does Blue.",
    "Go back to the first puzzle piece without further ado.",
    "It might have shown you only one door, beware that the rabbits nest may contain a whole lot more.",
    "Hush hush.",
    "Roses are White but often Red. Yellow has a number and so does Blue. Go back to the first puzzle piece without further ado. It might have shown you only one door, beware that the rabbits nest may contain a whole lot more. Hush hush.",
]

for v in versos_poema:
    salph_candidatos.add(v)
    salph_candidatos.add(v.lower())
    clean = "".join(c for c in v.lower() if c.isalnum())
    if clean:
        salph_candidatos.add(clean)

# Combinaciones de versos clave
salph_candidatos.add("rosesarewhitebutoftenredyellowhasanumberandsodoesblue")
salph_candidatos.add("yellowhasanumberandsodoesblue")
salph_candidatos.add("gobacktothefirstpuzzlepiecewithoutfurtherado")
salph_candidatos.add("withoutfurtherado")
salph_candidatos.add("bewarethattherabbitsnestmaycontainawholelotmore")
salph_candidatos.add("therabbitsnestmaycontainawholelotmore")
salph_candidatos.add("hushhush")

# 2.2 Tokens de la Sopa de SalPhaseIon
tokens_sopa = [
    "matrixsumlist",
    "enter",
    "lastwordsbeforearchichoice",
    "thispassword",
    "ourfirsthintisyourlastcommand",
    "fourfirsthintisyourlastcommand",
    "our first hint is your last command",
    "four first hint is your last command",
    "firsthintisyourlastcommand",
    "first hint is your last command",
    "salvation",
    "SalPhaseIon",
    "salphaseion",
    "salphation",
    "anstoo",
    "ans too",
    "ans2",
    "secondanswer",
    "yourlastcommand",
]

for t in tokens_sopa:
    salph_candidatos.add(t)
    salph_candidatos.add(t.lower())
    salph_candidatos.add(t.upper())

# 2.3 Pares y combinaciones de tokens en SalPhaseIon
combinaciones_sopa = [
    "enterthispassword",
    "thispasswordenter",
    "thispassword",
    "matrixsumlistenterlastwordsbeforearchichoicethispassword",
    "matrixsumlistenterlastwordsbeforearchichoicethispasswordmatrixsumlist",
    "ourfirsthintisyourlastcommandthispassword",
    "fourfirsthintisyourlastcommandthispassword",
    "thispasswordourfirsthintisyourlastcommand",
    "ourfirsthintisyourlastcommandanstoo",
    "fourfirsthintisyourlastcommandanstoo",
    "ourfirsthintisyourlastcommandcausality",
    "fourfirsthintisyourlastcommandcausality",
    "thispasswordcausality",
    "causalitythispassword",
    "thispasswordans2",
    "salvationthispassword",
    "thispasswordsalvation",
]
for c in combinaciones_sopa:
    salph_candidatos.add(c)
    salph_candidatos.add(c.lower())

# Cruces poema + causality / anstoo
poema_clean = "rosesarewhitebutoftenredyellowhasanumberandsodoesbluegobacktothefirstpuzzlepiecewithoutfurtheradoitmighthaveshownyouonlyonedoorbewarethattherabbitsnestmaycontainawholelotmorehushhush"
salph_candidatos.add(f"{poema_clean}causality")
salph_candidatos.add(f"causality{poema_clean}")
salph_candidatos.add(f"{poema_clean}anstoo")
salph_candidatos.add(f"anstoo{poema_clean}")
salph_candidatos.add("gobacktothefirstpuzzlepiecewithoutfurtheradocausality")
salph_candidatos.add("yellowhasanumberandsodoesbluecausality")

print(f"Candidatos generados para ct_p32_trailing: {len(p32_candidatos)}")
print(f"Candidatos generados para ct_salphaseion:  {len(salph_candidatos)}")

# ==============================================================================
# MOTOR DE EVALUACIÓN MULTI-FORMA Y MULTI-KDF
# ==============================================================================
def probar_candidatos_oraculo(candidatos, target_name, ct_raw):
    print(f"\n========================================================")
    print(f"INICIANDO ASALTO SOBRE: {target_name} ({len(candidatos)} candidatos base)")
    print(f"========================================================")
    t0 = time.time()
    total_evals = 0
    hits = []
    
    for cand in candidatos:
        cand_bytes = cand.encode('utf-8', errors='ignore')
        cand_hex_sha = hashlib.sha256(cand_bytes).hexdigest().encode('ascii')
        cand_raw_sha = hashlib.sha256(cand_bytes).digest()
        cand_sha_sha = hashlib.sha256(cand_hex_sha).hexdigest().encode('ascii')
        
        # 4 Formas estándar del autor
        formas = [
            ("cruda", cand_bytes),
            ("sha256hex", cand_hex_sha),
            ("sha256raw", cand_raw_sha),
            ("sha_sha_hex", cand_sha_sha)
        ]
        
        for f_name, pw in formas:
            for md in ("sha256", "md5"):
                total_evals += 1
                res = gsmg_oracle.evaluar_candidato_aes(ct_raw, pw, md=md)
                if res:
                    print(f"\n🎉🎉🎉 ¡¡¡HIT CONFIRMADO EN {target_name}!!!")
                    print(f"  Candidato: '{cand}'")
                    print(f"  Forma:     {f_name}")
                    print(f"  KDF:       {md}")
                    print(f"  Tipo:      {res.get('tipo')}")
                    print(f"  Modo:      {res.get('modo')}")
                    print(f"  Wallet:    {res.get('wallet')}")
                    print(f"  Snippet:   {res.get('pt')[:100]!r}")
                    hits.append({
                        "target": target_name,
                        "cand": cand,
                        "forma": f_name,
                        "md": md,
                        "res": res
                    })
                    
    dt = time.time() - t0
    print(f"\nFinalizado {target_name}: {total_evals} evaluaciones AES en {dt:.2f}s ({total_evals/max(dt,0.001):.0f} evals/s). Hits: {len(hits)}")
    return hits

# Ejecución sobre ambos candados
hits_p32 = probar_candidatos_oraculo(p32_candidatos, "ct_p32_trailing", ct_p32)
hits_salph = probar_candidatos_oraculo(salph_candidatos, "ct_salphaseion", ct_salph)

print("\n========================================================")
print(f"RESUMEN FINAL: {len(hits_p32)} hits en p32, {len(hits_salph)} hits en salphaseion")
print("========================================================")
