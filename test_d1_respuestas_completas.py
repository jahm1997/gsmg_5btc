#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
test_d1_respuestas_completas.py
Prueba rigurosa de D.1 (Las 4 respuestas concatenadas del puzzle):
- R1: theflowerblossomsthroughwhatseemstobeaconcretesurface (53)
- R2: causality (9)
- R3: 7 partes (227)
- R32: jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple (62)
Evaluadas contra ct_p32_trailing.txt y ct_salphaseion.txt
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

# Las 4 respuestas exactas
R1 = "theflowerblossomsthroughwhatseemstobeaconcretesurface"
R2 = "causality"
R3 = "causalitySafenetLunaHSM111100x736B6E616220726F662074756F6C69616220646E6F63657320666F206B6E697262206E6F20726F6C6C65636E61684320393030322F6E614A2F33302073656D695420656854B5KR/1r5B/2R5/2b1p1p1/2P1k1P1/1p2P2p/1P2P2P/3N1N2 b - - 0 1"
# R3 sin causality inicial (las 6 partes restantes)
R3_no_causality = "SafenetLunaHSM111100x736B6E616220726F662074756F6C69616220646E6F63657320666F206B6E697262206E6F20726F6C6C65636E61684320393030322F6E614A2F33302073656D695420656854B5KR/1r5B/2R5/2b1p1p1/2P1k1P1/1p2P2p/1P2P2P/3N1N2 b - - 0 1"
R32 = "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple"
# Variante R32 sin 's' interna
R32_no_s = "jacquefrescogiveitjustonesecondheisenberguncertaintyprinciple"

# Verificamos los hashes canónicos
assert hashlib.sha256(R1.encode()).hexdigest().startswith("5ac40783"), "R1 sha256 incorrecto"
assert hashlib.sha256(R2.encode()).hexdigest().startswith("eb3efb51"), "R2 sha256 incorrecto"
assert hashlib.sha256(R3.encode()).hexdigest().startswith("1a57c572"), "R3 sha256 incorrecto"
assert hashlib.sha256(R32.encode()).hexdigest().startswith("250f3772"), "R32 sha256 incorrecto"
print("✅ Los 4 hashes de fase coinciden al 100% con los canónicos del autor.")

candidatos_D1 = set()

# Individuales
candidatos_D1.add(R3)
candidatos_D1.add(R3_no_causality)
candidatos_D1.add(R32)
candidatos_D1.add(R32_no_s)

# Concatenaciones ordenadas
candidatos_D1.add(f"{R1}{R2}{R3}{R32}")
candidatos_D1.add(f"{R1}{R2}{R3_no_causality}{R32}")
candidatos_D1.add(f"{R2}{R3}{R32}")
candidatos_D1.add(f"{R3}{R32}")
candidatos_D1.add(f"{R32}{R3}")
candidatos_D1.add(f"{R1}{R32}")
candidatos_D1.add(f"{R2}{R32}")

# Con separadores espacio o \n
candidatos_D1.add(f"{R1} {R2} {R3} {R32}")
candidatos_D1.add(f"{R2} {R3} {R32}")
candidatos_D1.add(f"{R3} {R32}")
candidatos_D1.add(f"{R1}\n{R2}\n{R3}\n{R32}")
candidatos_D1.add(f"{R3}\n{R32}")

# Con los hashes sha256 en lugar de textos (la ley del autor en cadena de hashes)
h1 = hashlib.sha256(R1.encode()).hexdigest()
h2 = hashlib.sha256(R2.encode()).hexdigest()
h3 = hashlib.sha256(R3.encode()).hexdigest()
h32 = hashlib.sha256(R32.encode()).hexdigest()

candidatos_D1.add(f"{h1}{h2}{h3}{h32}")
candidatos_D1.add(f"{h2}{h3}{h32}")
candidatos_D1.add(f"{h3}{h32}")
candidatos_D1.add(f"{h32}{h3}")
candidatos_D1.add(h3)
candidatos_D1.add(h32)

# Y variantes con los tokens de 3.2
candidatos_D1.add(f"{R32}halfandbetterhalf")
candidatos_D1.add(f"{h32}halfandbetterhalf")
candidatos_D1.add(f"{R32}theprivatekeysbelongtohalfandbetterhalf")
candidatos_D1.add(f"{h32}theprivatekeysbelongtohalfandbetterhalf")

print(f"Total candidatos D.1 generados: {len(candidatos_D1)}")

def probar_set(cand_set, target_name, ct_raw):
    hits = []
    for cand in cand_set:
        cand_b = cand.encode('utf-8', errors='ignore')
        cand_hex = hashlib.sha256(cand_b).hexdigest().encode('ascii')
        cand_raw = hashlib.sha256(cand_b).digest()
        cand_dhex = hashlib.sha256(cand_hex).hexdigest().encode('ascii')
        
        formas = [
            ("cruda", cand_b),
            ("sha256hex", cand_hex),
            ("sha256raw", cand_raw),
            ("sha_sha_hex", cand_dhex)
        ]
        
        for f_name, pw in formas:
            for md in ("sha256", "md5"):
                res = gsmg_oracle.evaluar_candidato_aes(ct_raw, pw, md=md)
                if res:
                    print(f"\n🎉🎉🎉 ¡¡¡HIT CONFIRMADO EN {target_name}!!!")
                    print(f"  Candidato: '{cand[:60]}...'")
                    print(f"  Forma:     {f_name}")
                    print(f"  KDF:       {md}")
                    print(f"  Tipo:      {res.get('tipo')}")
                    print(f"  Snippet:   {res.get('pt')[:100]!r}")
                    hits.append(res)
    return hits

print("\n--- Evaluando D.1 contra ct_p32_trailing ---")
hits_p32 = probar_set(candidatos_D1, "ct_p32_trailing", ct_p32)
print(f"Hits en p32: {len(hits_p32)}")

print("\n--- Evaluando D.1 contra ct_salphaseion ---")
hits_salph = probar_set(candidatos_D1, "ct_salphaseion", ct_salph)
print(f"Hits en salphaseion: {len(hits_salph)}")
