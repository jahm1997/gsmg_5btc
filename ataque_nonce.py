#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ATAQUE ECDSA A LAS FIRMAS DEL PREMIO (gsmg_tx1.hex / gsmg_tx2.hex).
1) Parsear las 6 firmas (r,s) + pubkey.
2) Comprobar reutilización de nonce (r repetido).
3) Calcular z (sighash) de cada input.
4) Probar nonces débiles: k=z, k=SHA256(z), k=SHA256(z||cte), k=z+1, etc.
   -> d = (s*k - z) * r^-1 mod n ;  comprobar d*G == P(premio).
"""
import hashlib
import json
import urllib.request
from ecdsa import SECP256k1

n = SECP256k1.order
G = SECP256k1.generator
PX = 0xf4d1bbd91e65e2a019566a17574e97dae908b784b388891848007e4f55d5a464
PY = 0x9c73d25fc5ed8fd7227cab0be4e576c0c6404db5aa546286563e4be12bf33559

def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    return urllib.request.urlopen(req, timeout=30).read().decode()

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

def parse_scriptsig(script):
    """Extrae (r, s) de la firma DER y la pubkey."""
    i = 0
    siglen = script[i]; i += 1
    sig = script[i:i+siglen]; i += siglen
    # DER: 30 len 02 rlen r 02 slen s [01 sighash]
    assert sig[0] == 0x30
    rlen = sig[3]
    r = int.from_bytes(sig[4:4+rlen], 'big')
    s_off = 4 + rlen
    assert sig[s_off] == 0x02
    slen = sig[s_off+1]
    s = int.from_bytes(sig[s_off+2:s_off+2+slen], 'big')
    # pubkey
    pklen = script[i]; i += 1
    pub = script[i:i+pklen]
    return r, s, pub.hex()

def serialize_for_sighash(version, ins, outs, locktime, idx, prev_script):
    """Reconstruye la tx con scriptSigs vacíos salvo el input idx -> prev_script."""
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
    buf += (1).to_bytes(4, 'little')  # SIGHASH_ALL
    return buf

def sighash(raw, ins, outs, locktime, idx, prev_script_hex):
    v = raw[:4]
    ser = serialize_for_sighash(v, ins, outs, locktime, idx, bytes.fromhex(prev_script_hex))
    return int.from_bytes(hashlib.sha256(hashlib.sha256(ser).digest()).digest(), 'big')

def check_d(d, label):
    d = d % n
    if 0 < d < n:
        P = d * G
        if P.x() == PX and P.y() == PY:
            print(f"\n🎉🎉🎉 ¡CLAVE PRIVADA DEL PREMIO ENCONTRADA! via {label}")
            print(f"   d = {d:064x}")
            return True
    return False

# cargar txs
base = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"
txs = []
for name in ["gsmg_tx1.hex", "gsmg_tx2.hex"]:
    raw = bytes.fromhex(open(f"{base}\\{name}").read().strip())
    txs.append(parse_tx(raw))

# recoger todas las firmas
sigs = []  # (r, s, pub, txidx, inidx)
for ti, (ver, ins, outs, lt) in enumerate(txs):
    for ii, (txid, vout, script, seq) in enumerate(ins):
        r, s, pub = parse_scriptsig(script)
        sigs.append((r, s, pub, ti, ii, txid, vout))

print("=== 6 firmas del premio ===")
for r, s, pub, ti, ii, txid, vout in sigs:
    print(f"  tx{ti+1}.in{ii}: r={r:064x}  s={s:064x}  pub={pub[:16]}...")

print("\n=== 1) Reutilización de nonce (r repetido) ===")
rs = [x[0] for x in sigs]
if len(set(rs)) == len(rs):
    print("  Todos los r son DISTINTOS -> no hay reutilización de nonce (no ataque clásico).")
else:
    print("  ¡¡HAY r REPETIDO!! -> nonce reutilizado, ataque directo posible.")

print("\n=== 2) Calculando z (sighash) y probando nonces débiles ===")
found = False
for r, s, pub, ti, ii, txid, vout in sigs:
    ver, ins, outs, lt = txs[ti]
    # obtener scriptPubKey del prevout
    try:
        j = json.loads(fetch(f"https://blockstream.info/api/tx/{txid}"))
        prev_script = j["vout"][vout]["scriptpubkey"]
    except Exception as e:
        print(f"  [tx{ti+1}.in{ii}] no pude obtener prevout ({e}); sigo sin z")
        continue
    z = sighash(ver, ins, outs, lt, ii, prev_script)
    # hipótesis de nonce k
    z_bytes = z.to_bytes(32, 'big')
    r_inv = pow(r, -1, n)
    hyps = {
        "k=z": z,
        "k=SHA256(z)": int.from_bytes(hashlib.sha256(z_bytes).digest(), 'big'),
        "k=SHA256(z)+1": int.from_bytes(hashlib.sha256(z_bytes).digest(), 'big') + 1,
        "k=SHA256(z||1)": int.from_bytes(hashlib.sha256(z_bytes + b'\x01').digest(), 'big'),
        "k=z+1": z + 1,
        "k=z-1": z - 1,
        "k=1": 1,
    }
    for label, k in hyps.items():
        k = k % n
        if k == 0: continue
        d = ((s * k - z) * r_inv) % n
        if check_d(d, f"{label} [tx{ti+1}.in{ii}]"):
            found = True

if not found:
    print("  Ninguna hipótesis de nonce débil recuperó la clave.")
print("\n(Nota: si el creador usó RFC6979 estándar, el nonce depende de d y esto no aplica;")
print(" se necesitaría otra vía. Pero ya quedó descartada la reutilización de nonce.)")
