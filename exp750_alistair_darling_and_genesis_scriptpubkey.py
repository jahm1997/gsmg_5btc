#!/usr/bin/env python3
"""
Exp 750: Alistair Darling, British Genesis Context, and Satoshi's Line 1616/1618 scriptPubKey.

Investigates:
1. The Chancellor in the Genesis Block headline: Alistair Darling (Chancellor of the Exchequer, Jan 2009).
2. The British context: Gary Duncan (Economics Editor), Gordon Brown, Mervyn King (Bank of England), The Times.
3. The Genesis block parameters from main.cpp (lines 1455-1478 / trunk line 1616-1618):
   - Satoshi's pubkey from line 1618: 0x5F1DF16B2B704C8A578D0BBAF74D385CDE12C11EE50455F3C438EF4C3FBCF649B6DE611FEAE06279A60939E028A8D65C10B73071A6F16719274855FEB0FD8A6704
   - Satoshi's scriptPubKey: CScript() << CBigNum("0x5F1DF1...") << OP_CHECKSIG
   - The genesis coinbase transaction hash (4a5e1e...)
   - The genesis block hash with 10 leading zero bits: 000000000019d6689c085ae165831e934ff763ae46a2a6c172b3f1b60a8ce26f
   - nBits (486604799 / 0x1d00ffff), nNonce (2083236893), nTime (1231006505)
4. Bit zeroing ("zero out" / OP_0) applied to:
   - Alistair Darling variations
   - Genesis block parameters
   - Line 1616 little-endian pszTimestamp
   - Thematic passwords and VIC outputs

Protocol Strict-Compliance:
- Mandatory positive controls: ct_phase2.txt -> 648B, ct_phase32.txt -> 2422B
- Tests on: ct_salphaseion.txt, ct_p32_trailing.txt, ct_cosmic.txt
"""

import os
import sys
import base64
import hashlib

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.append(BASE_DIR)
import gsmg_oracle

print("=" * 80)
print("EXPERIMENTO 750: ALISTAIR DARLING, CONTEXTO BRITÁNICO Y SCRIPTPUBKEY GÉNESIS")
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
# 3. GENERACIÓN DE CANDIDATOS
# ---------------------------------------------------------------------------
print("\n[+] 3. Generando Candidatos de Alistair Darling, Génesis y OP_0...")
cands = set()

# A. Alistair Darling variations
darling_bases = [
    "Alistair Darling", "alistair darling", "ALISTAIR DARLING",
    "AlistairDarling", "alistairdarling", "ALISTAIRDARLING",
    "Alistair Maclean Darling", "alistair maclean darling",
    "AlistairMacleanDarling", "alistairmacleandarling",
    "Darling", "darling",
    "Chancellor Alistair Darling", "chancellor alistair darling",
    "ChancellorAlistairDarling", "chancelloralistairdarling",
    "Chancellor", "chancellor",
    "Chancellor of the Exchequer", "chancellor of the exchequer",
    "ChancellorOfTheExchequer", "chancelloroftheexchequer",
    "Baron Darling of Roulnish", "baron darling of roulnish",
    "BaronDarlingOfRoulnish", "barondarlingofroulnish",
    "Lord Darling", "lord darling", "LordDarling", "lorddarling"
]
for b in darling_bases:
    cands.add(b)
    cands.add(hashlib.sha256(b.encode("utf-8")).hexdigest())

# B. Contexto de The Times y Figuras Británicas
times_bases = [
    "Gary Duncan", "gary duncan", "GaryDuncan", "garyduncan",
    "Gordon Brown", "gordon brown", "GordonBrown", "gordonbrown",
    "Mervyn King", "mervyn king", "MervynKing", "mervynking",
    "The Times", "the times", "TheTimes", "thetimes",
    "The Times 03/Jan/2009", "the times 03/jan/2009",
    "TheTimes03Jan2009", "thetimes03jan2009",
    "03/Jan/2009", "03jan2009", "3 January 2009", "3january2009",
    "Chancellor on brink of second bailout for banks",
    "chancellor on brink of second bailout for banks",
    "ChancellorOnBrinkOfSecondBailoutForBanks",
    "chancelloronbrinkofsecondbailoutforbanks",
    "Billions may be needed as lending drops",
    "billions may be needed as lending drops",
    "BillionsMayBeNeededAsLendingDrops",
    "billionsmaybeeededaslendingdrops"
]
for b in times_bases:
    cands.add(b)
    cands.add(hashlib.sha256(b.encode("utf-8")).hexdigest())

# C. Activos del Código Fuente Génesis (Líneas 1455-1478 / 1616-1618)
satoshi_pubkey_raw = "0x5F1DF16B2B704C8A578D0BBAF74D385CDE12C11EE50455F3C438EF4C3FBCF649B6DE611FEAE06279A60939E028A8D65C10B73071A6F16719274855FEB0FD8A6704"
satoshi_pubkey_hex = "5F1DF16B2B704C8A578D0BBAF74D385CDE12C11EE50455F3C438EF4C3FBCF649B6DE611FEAE06279A60939E028A8D65C10B73071A6F16719274855FEB0FD8A6704"
satoshi_pubkey_lower = satoshi_pubkey_hex.lower()
satoshi_uncompressed_04 = "04" + satoshi_pubkey_hex
satoshi_uncompressed_04_lower = "04" + satoshi_pubkey_lower

genesis_assets = [
    satoshi_pubkey_raw, satoshi_pubkey_hex, satoshi_pubkey_lower,
    satoshi_uncompressed_04, satoshi_uncompressed_04_lower,
    "1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa", # Satoshi genesis address
    "4a5e1e4baab89f3a32518a88c31bc87f618f76673e2cc77ab2127b7afdeda33b", # Merkle root
    "000000000019d6689c085ae165831e934ff763ae46a2a6c172b3f1b60a8ce26f", # Block hash
    "0x000000000019d6689c085ae165831e934ff763ae46a2a6c172b3f1b60a8ce26f",
    "486604799", "0x1d00ffff", "1d00ffff",
    "2083236893", "1231006505",
    "50 * COIN", "5000000000",
    "OP_CHECKSIG", "OP_CHECKSIGVERIFY", "OP_CHECKMULTISIG",
    # Little-endian line 1616 raw string
    "0x736B6E616220726F662074756F6C69616220646E6F63657320666F206B6E697262206E6F20726F6C6C65636E61684320393030322F6E614A2F33302073656D695420656854",
    "736B6E616220726F662074756F6C69616220646E6F63657320666F206B6E697262206E6F20726F6C6C65636E61684320393030322F6E614A2F33302073656D695420656854",
]
for g in genesis_assets:
    cands.add(g)
    cands.add(hashlib.sha256(g.encode("utf-8")).hexdigest())

# D. Cruces de Alistair Darling con Génesis, VIC, OP_0 y Activos Canónicos
combos = [
    # Darling + Genesis
    "Alistair Darling 03/Jan/2009",
    "AlistairDarling03Jan2009",
    "Alistair Darling Chancellor on brink of second bailout for banks",
    "AlistairDarlingChancellorOnBrinkOfSecondBailoutForBanks",
    "The Times 03/Jan/2009 Alistair Darling",
    "TheTimes03Jan2009AlistairDarling",
    "Alistair Darling 486604799",
    "Alistair Darling 0x1d00ffff",
    # Darling + VIC / Chess clue
    "Alistair Darling fubcd",
    "Alistair Darling fubcd-king",
    "Alistair Darling oracle-queen",
    "Alistair Darling thingky mvps",
    "Alistair Darling youwon",
    "Alistair Darling desk",
    "Alistair Darling 91",
    "Alistair Darling 144",
    "Alistair Darling 104",
    # Darling + OP_0 / Zero-out
    "OP_0 Alistair Darling",
    "OP_0AlistairDarling",
    "0x00 Alistair Darling",
    "0x00AlistairDarling",
    "Alistair Darling OP_0",
    "AlistairDarlingOP_0",
    "Alistair Darling 0",
    "AlistairDarling0",
    # Darling + Cosmic duality ingredients
    "479484AlistairDarling",
    "AlistairDarling479484",
    "6108766549978798108108736759668AlistairDarling",
    "AlistairDarling6108766549978798108108736759668",
    "ciaobellaoAlistairDarling",
    "AlistairDarlingciaobellao",
    "reinserting the prime basics Alistair Darling",
    "reinsertingtheprimebasicsAlistairDarling",
    "AlistairDarlingreinsertingtheprimebasics",
    # Darling + GSMG Preimage
    "GSMGIO5BTCPUZZLECHALLENGEAlistairDarling",
    "GSMGIO5BTCPUZZLECHALLENGE Alistair Darling",
    "GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBeAlistairDarling",
    "AlistairDarlingGSMGIO5BTCPUZZLECHALLENGE",
    # Darling + salvation / yinyang
    "salvation Alistair Darling",
    "salvationAlistairDarling",
    "Alistair Darling salvation",
    "AlistairDarlingSalvation",
    "yinyang Alistair Darling",
    "yinyangAlistairDarling",
    "Alistair Darling yinyang",
    "AlistairDarlingYinyang"
]
for c in combos:
    cands.add(c)
    cands.add(hashlib.sha256(c.encode("utf-8")).hexdigest())

# E. Operaciones de Bits a Cero (Zero-Out / Mask) sobre Línea 1616 y DBBI
ts = "The Times 03/Jan/2009 Chancellor on brink of second bailout for banks"
ts_bytes = ts.encode("utf-8")
ts_zero_lsb = bytes([b & 0xFE for b in ts_bytes]).decode("latin1")
ts_zero_msb = bytes([b & 0x7F for b in ts_bytes]).decode("latin1")
cands.add(ts_zero_lsb)
cands.add(ts_zero_msb)
cands.add(hashlib.sha256(ts_zero_lsb.encode("latin1")).hexdigest())
cands.add(hashlib.sha256(ts_zero_msb.encode("latin1")).hexdigest())

dbbi = "dbbibfbhccbebgbihabebiheggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfeeggecbedcibfbffgigbeeeabe"
dbbi_bytes = dbbi.encode("utf-8")
dbbi_zero_lsb = bytes([b & 0xFE for b in dbbi_bytes]).decode("latin1")
dbbi_zero_msb = bytes([b & 0x7F for b in dbbi_bytes]).decode("latin1")
cands.add(dbbi_zero_lsb)
cands.add(dbbi_zero_msb)
cands.add(hashlib.sha256(dbbi_zero_lsb.encode("latin1")).hexdigest())
cands.add(hashlib.sha256(dbbi_zero_msb.encode("latin1")).hexdigest())

candidatos_passwords = list(cands)
print(f"  [*] Total de candidatos únicos a evaluar: {len(candidatos_passwords)}")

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
    for pw in candidatos_passwords:
        pw_b = pw.encode("latin1", errors="ignore")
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
                print(f"\n[HIT] Candado: {c_name} | Password: {pw[:50]} | KDF: {kdf} | Tipo: {res['tipo']}")
                print(f"  Preview: {res['pt'][:64]}")

print(f"\n[+] Total de evaluaciones criptográficas ejecutadas: {total_evals}")
print(f"[+] Total de coincidencias encontradas: {len(hits)}")

if len(hits) == 0:
    print("\n[+] Conclusión Exp 750: 0 hits directos. Ninguna de las variantes de Alistair Darling, contexto británico, o parámetros génesis de línea 1616/1618 abre salph_inner, p32_trailing o cosmic directamente bajo EVP sha256/md5.")
