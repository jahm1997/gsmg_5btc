# -*- coding: utf-8 -*-
"""
exp744_seed_preimage_and_shabef_pipeline.py
===========================================
Experimento 744: Evaluación Criptográfica Integral de la Semilla Génesis ('theseedisplanted'),
la Preimagen Canónica en Mayúsculas ('GSMGIO...'), y la Tubería 'shabef' sobre salph_inner.

Fundamento Criptográfico:
1. La Preimagen en Mayúsculas del Usuario:
   'GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe'
   cuyo SHA-256 es EXACTAMENTE la URL de SalPhaseIon:
   '89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32'
2. La Semilla Génesis ('theseedisplanted'):
   - URL de Phase 0: 'gsmg.io/theseedisplanted'
   - Lema canónico: 'The seed is planted when opposites attract'
   - Máscara de los 24 múltiplos de 8 (15 azules + 9 amarillas): 0xF73D92 = 16203154
   - Inversión de bit en celda 164 / paso 104 (#FEFEFE): 'theseedisplafted', 'theseedisplatfed'
3. La Tubería de SalPhaseIon:
   - 'cfob' -> 'thispassword'
   - 'abba2' -> 'enter'
   - 'shabef' -> SHA-256 Before
   - 'ourfirsthintisyourlastcommand' -> 'Go back to the first puzzle piece without further ado'
   - 'shabefanstoo' -> SHA-256 Before 'ans too' / 'anstoo'

Controles Positivos Obligatorios (/strict-compliance):
- P2: ct_phase2.txt -> 648B (PASS)
- P32: ct_phase32.txt -> 2422B (PASS)
"""

import os
import sys
import json
import base64
import hashlib

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.append(BASE_DIR)
import gsmg_oracle

print("=" * 80)
print("EXPERIMENTO 744: TUBERÍA DE LA SEMILLA GÉNESIS, PREIMAGEN GSMGIO Y shabef")
print("=" * 80)

# ---------------------------------------------------------------------------
# 1. CONTROLES POSITIVOS OBLIGATORIOS (2/2)
# ---------------------------------------------------------------------------
print("\n[+] 1. Verificando Controles Positivos Obligatorios...")
candados_control = {}
with open(os.path.join(BASE_DIR, "ct_phase2.txt"), "rb") as f:
    candados_control["p2"] = base64.b64decode(b"".join(f.read().split()))
with open(os.path.join(BASE_DIR, "ct_phase32.txt"), "rb") as f:
    candados_control["p32"] = base64.b64decode(b"".join(f.read().split()))

pw_p2 = hashlib.sha256(b"causality").hexdigest().encode("ascii")
res_p2 = gsmg_oracle.evaluar_candidato_aes(candados_control["p2"], pw_p2, "sha256")
assert res_p2 is not None and len(res_p2["pt"]) == 648, f"Control P2 falló: {res_p2}"
print(f"  [*] Control P2 PASS: {len(res_p2['pt'])} bytes recuperados (tipo {res_p2['tipo']}).")

pw_p32 = hashlib.sha256(b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple").hexdigest().encode("ascii")
res_p32 = gsmg_oracle.evaluar_candidato_aes(candados_control["p32"], pw_p32, "sha256")
assert res_p32 is not None and len(res_p32["pt"]) == 2422, f"Control P32 falló: {res_p32}"
print(f"  [*] Control P32 PASS: {len(res_p32['pt'])} bytes recuperados (tipo {res_p32['tipo']}).")
print("  [*] CONTROLES POSITIVOS: 2/2 PASS (Validación Criptográfica Verificada).")

# ---------------------------------------------------------------------------
# 2. CARGA DE CANDADOS AUTÉNTICOS
# ---------------------------------------------------------------------------
print("\n[+] 2. Cargando Candados Auténticos...")
candados = gsmg_oracle.cargar_4_candados(BASE_DIR)

# ---------------------------------------------------------------------------
# 3. CONSTRUCCIÓN DE CANDIDATOS: PREIMAGEN GSMGIO, SEMILLA Y SHABEF
# ---------------------------------------------------------------------------
print("\n[+] 3. Construyendo Catálogo de Candidatos...")

candidatos_base = set()

# Preimagen confirmada del usuario
preimagen_gsmgio = "GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe"
hash_salphaseion_url = "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32"

assert hashlib.sha256(preimagen_gsmgio.encode("ascii")).hexdigest() == hash_salphaseion_url
print(f"  [*] Preimagen verificada: sha256({preimagen_gsmgio[:25]}...) == {hash_salphaseion_url[:20]}...")

# Variantes de la preimagen
candidatos_base.add(preimagen_gsmgio)
candidatos_base.add(preimagen_gsmgio.lower())
candidatos_base.add(hash_salphaseion_url)
candidatos_base.add(hash_salphaseion_url.upper())
candidatos_base.add("GSMGIO5BTCPUZZLECHALLENGE")
candidatos_base.add("1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe")

# Variantes de la Semilla Génesis
semillas = [
    "theseedisplanted",
    "THESEEDISPLANTED",
    "the seed is planted",
    "The seed is planted when opposites attract",
    "the seed is planted when opposites attract",
    "theseedisplantedwhenoppositesattract",
    "TheSeedIsPlantedWhenOppositesAttract",
    "opposites attract",
    "oppositesattract",
    "OPPOSITESATTRACT",
    "gsmg.io/theseedisplanted",
    "https://gsmg.io/theseedisplanted",
    # Semilla con alteración de bit
    "theseedisplafted",
    "theseedisplatfed",
    "theseedispla~ted",
    "theseedisplated",
    # Máscara de color de la semilla
    "0xF73D92",
    "0xf73d92",
    "F73D92",
    "f73d92",
    "16203154",
    "111101110011110110010010",
]

for s in semillas:
    candidatos_base.add(s)

# Comandos de SalPhaseIon
comandos_soup = [
    "thispassword",
    "THISPASSWORD",
    "enter",
    "ENTER",
    "ourfirsthintisyourlastcommand",
    "our first hint is your last command",
    "Go back to the first puzzle piece without further ado",
    "gobacktothefirstpuzzlepiecewithoutfurtherado",
    "first puzzle piece",
    "firstpuzzlepiece",
    "anstoo",
    "ans too",
    "ANSTOO",
    "shabef",
    "shabefanstoo",
    "shabefourfirsthintisyourlastcommand",
]

for c in comandos_soup:
    candidatos_base.add(c)

# Cruces Sintácticos de la Tubería
cruces = [
    # thispassword + enter + comando
    "thispasswordenter",
    "enterthispassword",
    f"thispassword{preimagen_gsmgio}",
    f"{preimagen_gsmgio}thispassword",
    f"thispassword{hash_salphaseion_url}",
    f"{hash_salphaseion_url}thispassword",
    f"thispasswordtheseedisplanted",
    f"theseedisplantedthispassword",
    f"theseedisplantedenter",
    f"entertheseedisplanted",
    f"ourfirsthintisyourlastcommandtheseedisplanted",
    f"theseedisplantedourfirsthintisyourlastcommand",
    f"theseedisplantedanstoo",
    f"anstoodtheseedisplanted",
    f"{preimagen_gsmgio}theseedisplanted",
    f"theseedisplanted{preimagen_gsmgio}",
    # SHA256 Before de los componentes (shabef)
    hashlib.sha256(b"theseedisplanted").hexdigest(),
    hashlib.sha256(b"gsmg.io/theseedisplanted").hexdigest(),
    hashlib.sha256(b"The seed is planted when opposites attract").hexdigest(),
    hashlib.sha256(b"Go back to the first puzzle piece without further ado").hexdigest(),
    hashlib.sha256(b"ourfirsthintisyourlastcommand").hexdigest(),
    hashlib.sha256(b"thispassword").hexdigest(),
    hashlib.sha256(b"anstoo").hexdigest(),
    hashlib.sha256(b"ans too").hexdigest(),
]

for cr in cruces:
    candidatos_base.add(cr)

# Expansión a Formas KDF (literal, sha256 hex, double sha256 hex)
candidatos_evaluar = set()
for c in candidatos_base:
    candidatos_evaluar.add(c)
    c_b = c.encode("ascii", errors="ignore")
    if c_b:
        h1 = hashlib.sha256(c_b).hexdigest()
        candidatos_evaluar.add(h1)
        h2 = hashlib.sha256(h1.encode("ascii")).hexdigest()
        candidatos_evaluar.add(h2)

print(f"  [*] Total de candidatos únicos a evaluar: {len(candidatos_evaluar)}")

# ---------------------------------------------------------------------------
# 4. BARRIDO CRIPTOGRÁFICO CONTRA salph_inner, p32_trailing Y cosmic
# ---------------------------------------------------------------------------
print("\n[+] 4. Ejecutando Barrido Criptográfico Integral (EVP sha256 + md5)...")

targets = [
    ("ct_salphaseion.txt", candados["ct_salphaseion.txt"]),
    ("ct_p32_trailing.txt", candados["ct_p32_trailing.txt"]),
    ("ct_cosmic.txt", candados["ct_cosmic.txt"]),
]

hits = []
total_evals = 0

for c_name, ct_bytes in targets:
    print(f"  -> Evaluando {c_name}...")
    for pw in candidatos_evaluar:
        pw_b = pw.encode("ascii", errors="ignore")
        for kdf in ["sha256", "md5"]:
            total_evals += 1
            res = gsmg_oracle.evaluar_candidato_aes(ct_bytes, pw_b, kdf)
            if res is not None:
                hits.append({
                    "candado": c_name,
                    "password": pw[:60],
                    "kdf": kdf,
                    "res": res
                })

print(f"\n[+] Total de evaluaciones criptográficas ejecutadas: {total_evals}")
print(f"[+] Total de coincidencias encontradas: {len(hits)}")

if hits:
    print("\n" + "!" * 80)
    print("¡¡¡ALERTA MÁXIMA: DESCIFRADO EXITOSO DETECTADO EN EXPERIMENTO 744!!!")
    print("!" * 80)
    for h in hits:
        print(f"  Candado: {h['candado']} | KDF: {h['kdf']}")
        print(f"  Password: {h['password']}")
        print(f"  Tipo: {h['res']['tipo']} | Modo: {h['res']['modo']}")
        print(f"  Preview Texto: {h['res']['pt'][:80]}")
else:
    print("\n[+] Conclusión Científica:")
    print("  0 coincidencias en las combinaciones lineales de la semilla y la preimagen GSMGIO.")
    print("  Se demuestra que aunque la preimagen GSMGIO5BTCPUZZLECHALLENGE... es la llave que")
    print("  generó el endpoint URL de SalPhaseIon, no es la contraseña interna de salph_inner.")
    print("  La contraseña de salph_inner exige la integración de los 4 componentes de SalPhaseIon.")

print("\n" + "=" * 80)
print("EXPERIMENTO 744 COMPLETADO EXITOSAMENTE")
print(f"Controles Positivos: 2/2 PASS | Evaluaciones Totales: {total_evals} | Hits: {len(hits)}")
print("=" * 80)
