#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PASO 2a — Extraer la clave pública REAL del premio 1GSMG1JC9... desde la cadena.
Cuando una dirección P2PKH gasta, revela su pubkey en el scriptSig del input.
El premio ya gastó 6 veces (los halvings), así que su pubkey está revelada.
"""
import json
import urllib.request
import hashlib

ADDR = "1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe"

def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode()

def b58check_addr(h160: bytes) -> str:
    B58 = '123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz'
    data = b'\x00' + h160
    cs = hashlib.sha256(hashlib.sha256(data).digest()).digest()[:4]
    x = int.from_bytes(data + cs, 'big')
    out = ''
    while x:
        x, r = divmod(x, 58)
        out = B58[r] + out
    return '1' * (len(data+cs) - len((data+cs).lstrip(b'\x00'))) + out

def pubkey_to_addr(pk_hex: str) -> str:
    pk = bytes.fromhex(pk_hex)
    h = hashlib.new('ripemd160', hashlib.sha256(pk).digest()).digest()
    return b58check_addr(h)

print("Buscando transacciones donde el premio es INPUT (gastos)...")

# mempool.space devuelve todas las txs de una dirección
try:
    txs = json.loads(fetch(f"https://mempool.space/api/address/{ADDR}/txs"))
    print(f"Obtenidas {len(txs)} transacciones (mempool.space).")
except Exception as e:
    print("mempool.space falló:", e)
    txs = None

found = []
if txs:
    for tx in txs:
        for vin in tx.get("vin", []):
            prev = vin.get("prevout", {})
            if prev.get("scriptpubkey_address") == ADDR:
                ss = vin.get("scriptsig", "")
                # El último push del scriptSig P2PKH es la pubkey (33 bytes comprimida 02/03 o 65 04)
                if len(ss) >= 66:
                    # parsear longitud del pubkey en el último byte de tamaño
                    try:
                        raw = bytes.fromhex(ss)
                        # recorrer el script y extraer pushes
                        pushes = []
                        i = 0
                        while i < len(raw):
                            op = raw[i]
                            if op <= 0x4b:
                                pushes.append(raw[i+1:i+1+op]); i += 1 + op
                            else:
                                i += 1
                        for p in pushes:
                            if len(p) in (33, 65) and p[0] in (0x02, 0x03, 0x04):
                                found.append((tx["txid"], p.hex()))
                    except Exception:
                        pass

if found:
    print(f"\nEncontrados {len(found)} inputs de gasto con pubkey.")
    seen = {}
    for txid, pk in found:
        seen.setdefault(pk, txid)
    for pk, txid in seen.items():
        addr_from_pk = pubkey_to_addr(pk)
        ok = "SÍ ✅" if addr_from_pk == ADDR else "NO ❌"
        print(f"\n  pubkey : {pk}")
        print(f"  txid   : {txid}")
        print(f"  deriva : {addr_from_pk}  (== premio? {ok})")
else:
    print("No se encontraron gastos (o sin red). Probando blockstream...")
    # fallback blockstream paginado
    url = f"https://blockstream.info/api/address/{ADDR}/txs/chain"
    for _ in range(8):
        try:
            txs = json.loads(fetch(url))
        except Exception as e:
            print("blockstream falló:", e); break
        for tx in txs:
            for vin in tx.get("vin", []):
                if vin.get("prevout", {}).get("scriptpubkey_address") == ADDR:
                    ss = vin.get("scriptsig", "")
                    raw = bytes.fromhex(ss) if ss else b""
                    pushes, i = [], 0
                    while i < len(raw):
                        op = raw[i]
                        if op <= 0x4b:
                            pushes.append(raw[i+1:i+1+op]); i += 1+op
                        else:
                            i += 1
                    for p in pushes:
                        if len(p) in (33,65) and p[0] in (2,3,4):
                            print("  pubkey:", p.hex(), "deriva:", pubkey_to_addr(p.hex()), "== premio?", pubkey_to_addr(p.hex())==ADDR)
        if txs:
            oldest = txs[-1]["txid"]
            url = f"https://blockstream.info/api/address/{ADDR}/txs/chain/{oldest}"
        else:
            break
