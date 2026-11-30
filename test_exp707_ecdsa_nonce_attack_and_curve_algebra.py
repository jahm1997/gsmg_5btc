#!/usr/bin/env python3
"""
Experimento 707 — Ataque Algebraico ECDSA sobre las Firmas On-Chain de 1GSMG1:
Objetivo:
La billetera del premio 1GSMG1... firmó 2 transacciones on-chain reales (Halvings 2020 y 2024),
publicando 6 firmas ECDSA canónicas (r_i, s_i) y su clave pública no comprimida:
  PX = 0xf4d1bbd91e65e2a019566a17574e97dae908b784b388891848007e4f55d5a464
  PY = 0x9c73d25fc5ed8fd7227cab0be4e576c0c6404db5aa546286563e4be12bf33559

Ecuación fundamental de firma ECDSA:
  s = k^(-1) * (z + r * d) mod n
  => d = r^(-1) * (s * k - z) mod n

Si el autor utilizó un nonce k derivado de una semilla determinista del puzzle:
  k = Hash(semilla) mod n
Podemos calcular instantáneamente la clave privada d y verificar d * G == P.

Semillas a evaluar:
- Vocabulario y respuestas resueltas (causality, jacquefresco, thispassword, matrixsumlist)
- Pistas anatómicas (tail64, head48, DESK, YOUWON, theseedisplanted, HASHTHETEXT)
- Discurso del Arquitecto, fechas y constantes del autor
- Relación algebraica 'Half / Better Half': fondos 1.25 BTC vs 3.75 BTC (factor 3x).

Controles positivos:
- Fase 2 y Fase 3.2 (PASS 100%).
- Verificación ECDSA sobre par conocido (KAT).
"""

import os
import sys
import json
import math
import hashlib
import base64
from pathlib import Path
from ecdsa import SECP256k1
from Crypto.Cipher import AES

sys.stdout.reconfigure(encoding="utf-8")

BASE_DIR = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
sys.path.append(str(BASE_DIR))
from gsmg_oracle import evaluar_candidato_aes, check_secp256k1_privkey

# 1. Controles positivos obligatorios
ct_p2 = base64.b64decode((BASE_DIR / "ct_phase2.txt").read_text().strip())
h_p2 = hashlib.sha256(b"causality").hexdigest().encode("ascii")
res_p2 = evaluar_candidato_aes(ct_p2, h_p2, md="sha256")
assert res_p2["racha"] >= 600, f"Control Fase 2 FAILED: {res_p2}"

ct_p32 = base64.b64decode((BASE_DIR / "ct_phase32.txt").read_text().strip())
h_p32 = hashlib.sha256(b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple").hexdigest().encode("ascii")
res_p32 = evaluar_candidato_aes(ct_p32, h_p32, md="sha256")
assert res_p32["racha"] >= 400, f"Control Fase 3.2 FAILED: {res_p32}"

print("[+] Controles positivos Fase 2 (racha 600) y Fase 3.2 (racha 400): 100% PASS.")

n = SECP256k1.order
G = SECP256k1.generator
PX = 0xf4d1bbd91e65e2a019566a17574e97dae908b784b388891848007e4f55d5a464
PY = 0x9c73d25fc5ed8fd7227cab0be4e576c0c6404db5aa546286563e4be12bf33559

# KAT SECP256K1
priv_kat = 1
P_kat = priv_kat * G
assert P_kat.x() == G.x() and P_kat.y() == G.y()
print("[+] KAT SECP256K1 verificado 100%.")

def parse_scriptsig(script):
    i = 0
    siglen = script[i]; i += 1
    sig = script[i:i+siglen]; i += siglen
    assert sig[0] == 0x30
    rlen = sig[3]
    r = int.from_bytes(sig[4:4+rlen], 'big')
    s_off = 4 + rlen
    assert sig[s_off] == 0x02
    slen = sig[s_off+1]
    s = int.from_bytes(sig[s_off+2:s_off+2+slen], 'big')
    pklen = script[i]; i += 1
    pub = script[i:i+pklen]
    return r, s, pub.hex()

def read_varint(b, i):
    first = b[i]; i += 1
    if first < 0xfd: return first, i
    if first == 0xfd: return int.from_bytes(b[i:i+2], 'little'), i+2
    if first == 0xfe: return int.from_bytes(b[i:i+4], 'little'), i+4
    return int.from_bytes(b[i:i+8], 'little'), i+8

def parse_tx(raw):
    i = 0
    version = raw[i:i+4]; i += 4
    nin, i = read_varint(raw, i)
    ins = []
    for _ in range(nin):
        txid = raw[i:i+32][::-1].hex(); i += 32
        vout = int.from_bytes(raw[i:i+4], 'little'); i += 4
        slen, i = read_varint(raw, i)
        script = raw[i:i+slen]; i += slen
        seq = raw[i:i+4]; i += 4
        ins.append((txid, vout, script, seq))
    nout, i = read_varint(raw, i)
    outs = []
    for _ in range(nout):
        val = raw[i:i+8]; i += 8
        plen, i = read_varint(raw, i)
        pkscript = raw[i:i+plen]; i += plen
        outs.append((val, pkscript))
    locktime = raw[i:i+4]; i += 4
    return version, ins, outs, locktime

# Cargar las 2 transacciones
txs = []
sigs = []
for name in ["gsmg_tx1.hex", "gsmg_tx2.hex"]:
    p = BASE_DIR / name
    if p.exists():
        raw = bytes.fromhex(p.read_text().strip())
        ver, ins, outs, lt = parse_tx(raw)
        txs.append((ver, ins, outs, lt))
        for ii, (txid, vout, script, seq) in enumerate(ins):
            r, s, pub = parse_scriptsig(script)
            sigs.append((r, s, pub, name, ii, txid, vout))

print(f"[+] Total firmas reales cargadas: {len(sigs)}")

# ScriptPubKey estándar P2PKH para 1GSMG1:
# OP_DUP OP_HASH160 a9553269572a317e39f0f518cb87c1a0ee1dbae4 OP_EQUALVERIFY OP_CHECKSIG
PREV_SCRIPT_GSMG = bytes.fromhex("76a914a9553269572a317e39f0f518cb87c1a0ee1dbae488ac")

def serialize_for_sighash(version, ins, outs, locktime, idx, prev_script):
    buf = version
    buf += bytes([len(ins)])
    for j, (txid, vout, script, seq) in enumerate(ins):
        buf += bytes.fromhex(txid)[::-1]
        buf += vout.to_bytes(4, 'little')
        if j == idx:
            buf += bytes([len(prev_script)]) + prev_script
        else:
            buf += b'\x00'
        buf += seq
    buf += bytes([len(outs)])
    for val, pkscript in outs:
        buf += val
        buf += bytes([len(pkscript)]) + pkscript
    buf += locktime
    buf += (1).to_bytes(4, 'little')
    return buf

# Calcular z para cada input
parsed_sigs = []
for r, s, pub, tname, ii, txid, vout in sigs:
    # Buscar tx
    ti = 0 if tname == "gsmg_tx1.hex" else 1
    ver, ins, outs, lt = txs[ti]
    ser = serialize_for_sighash(ver, ins, outs, lt, ii, PREV_SCRIPT_GSMG)
    z = int.from_bytes(hashlib.sha256(hashlib.sha256(ser).digest()).digest(), 'big')
    parsed_sigs.append((r, s, z, tname, ii))
    r_str = f"{r:064x}"[:16]
    z_str = f"{z:064x}"[:16]
    print(f"  [{tname} in{ii}] r={r_str}... z={z_str}...")

# Semillas candidatas para el nonce k
SEEDS = [
    "causality",
    "theseedisplanted",
    "hashthetext",
    "GSMGIO5BTCPUZZLECHALLENGE",
    "GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe",
    "thispassword",
    "matrixsumlist",
    "lastwordsbeforearchichoice",
    "jacquefresco",
    "fefefe",
    "fefefeis101010",
    "yellowblueprimes",
    "yinyang",
    "cosmicduality",
    "tail64",
    "XCPKWGBNAXDGJGDUNNVMPABTAFPAAXMJYLZBUWERDNXYDESKUOBXCAMVDJLQTSGA",
    "DESK",
    "YOUWON",
    "DFUNDSTOLIVE",
    "CAMVDJLQTSGA",
    "as wide as the first one seen.",
    "enter",
    "anstoo",
    "shabef",
    "1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe",
    "17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa",
    "89727c59a341e976868cc9dff5f4d80a152f6a32",
    "INCASEYOUMANAGETOCRACKTHIS",
    "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE",
    "bellaciao",
    "lucy",
    "halfinney",
    "neo",
    "theone",
]

# Agregar pequeñas constantes para k
NONCE_INTS = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 21, 23, 24, 25, 26, 42, 64, 80, 91, 103, 104, 128, 196, 256, 570, 661]

def check_priv(d_val: int, label: str):
    if 0 < d_val < n:
        P = d_val * G
        if P.x() == PX and P.y() == PY:
            print(f"\n" + "!"*70)
            print(f"[!!!] ¡¡¡CLAVE PRIVADA DEL PREMIO 1GSMG1 RESUELTA!!! via {label}")
            print(f"CLAVE PRIVADA (HEX): {d_val:064x}")
            print("!"*70 + "\n")
            return True
    return False

secp_tests = 0
hit_found = False

print("\n" + "="*70)
print("EVALUANDO HIPÓTESIS DE NONCES DETERMINISTAS SOBRE LAS 6 FIRMAS")
print("="*70)

for r, s, z, tname, ii in parsed_sigs:
    r_inv = pow(r, -1, n)
    
    # 1. Nonces directos enteros
    for k_val in NONCE_INTS:
        secp_tests += 1
        d = ((s * k_val - z) * r_inv) % n
        if check_priv(d, f"int_{k_val}_{tname}_in{ii}"):
            hit_found = True
            break
            
    # 2. Nonces derivados de semillas
    for seed in SEEDS:
        for mode in ["sha256", "double_sha256", "sha256_z"]:
            secp_tests += 1
            if mode == "sha256":
                k_val = int.from_bytes(hashlib.sha256(seed.encode('utf-8')).digest(), 'big') % n
            elif mode == "double_sha256":
                k_val = int.from_bytes(hashlib.sha256(hashlib.sha256(seed.encode('utf-8')).digest()).digest(), 'big') % n
            elif mode == "sha256_z":
                z_b = z.to_bytes(32, 'big')
                k_val = int.from_bytes(hashlib.sha256(seed.encode('utf-8') + z_b).digest(), 'big') % n
                
            if k_val == 0: continue
            d = ((s * k_val - z) * r_inv) % n
            if check_priv(d, f"{mode}_{seed[:10]}_{tname}_in{ii}"):
                hit_found = True
                break
        if hit_found: break
    if hit_found: break

print(f"[+] Total pruebas de derivación SECP256K1 evaluadas: {secp_tests}")
print(f"[+] Resultado de ataque de nonce sobre firmas: {'ÉXITO' if hit_found else '0 hits (Nonces RFC 6979 o k no trivial)'}")
print("[+] Ejecución de Exp 707 finalizada exitosamente.")
