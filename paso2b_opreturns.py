#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PASO 2b — Recolectar TODAS las pistas OP_RETURN del premio + seguir el "WITNESS".
1) Pagina la historia completa de 1GSMG1JC9... y decodifica cada OP_RETURN.
2) Sigue "GSMG WITNESS BLK 949653 TX 808f812f" hasta la transacción exacta.
"""
import json
import urllib.request

ADDR = "1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe"
UA = {"User-Agent": "Mozilla/5.0"}

def fetch(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode()

def opreturns(tx):
    """Devuelve (bloque, lista de OP_RETURN decodificados) de una tx."""
    outs = []
    for vout in tx.get("vout", []):
        if vout.get("scriptpubkey_type") == "op_return":
            asm = vout.get("scriptpubkey_asm", "")
            # asm: "OP_RETURN OP_PUSHBYTES_XX <hex>"
            parts = asm.split()
            data_hex = parts[-1] if parts and parts[-1] not in ("OP_RETURN",) else ""
            outs.append(data_hex)
    return outs

# 1) Paginar la historia completa
all_txs = []
url = f"https://blockstream.info/api/address/{ADDR}/txs/chain"
for _ in range(12):
    try:
        page = json.loads(fetch(url))
    except Exception as e:
        print("Error paginando:", e); break
    if not page:
        break
    all_txs.extend(page)
    url = f"https://blockstream.info/api/address/{ADDR}/txs/chain/{page[-1]['txid']}"
print(f"Transacciones recolectadas: {len(all_txs)}")

# Ordenar por altura/bloque
all_txs.sort(key=lambda t: (t["status"].get("block_height", 0), t["txid"]))

print("\n=== TODOS LOS OP_RETURN (en orden de bloque) ===")
n = 0
for tx in all_txs:
    outs = opreturns(tx)
    for oh in outs:
        n += 1
        h = tx["status"].get("block_height")
        try:
            ascii_txt = bytes.fromhex(oh).decode("utf-8", "replace")
        except Exception:
            ascii_txt = "(no hex)"
        print(f"[{n:02d}] blk {h} tx {tx['txid'][:8]}..")
        print(f"     hex : {oh}")
        print(f"     ascii: {ascii_txt!r}")

# 2) Seguir el WITNESS: bloque 949653, tx 808f812f...
print("\n=== WITNESS BLK 949653 TX 808f812f ===")
try:
    bhash = fetch("https://blockstream.info/api/block-height/949653")
    print("block hash:", bhash)
    txids = json.loads(fetch(f"https://blockstream.info/api/block/{bhash}/txids"))
    print(f"txs en bloque: {len(txids)}")
    match = [t for t in txids if t.startswith("808f812f")]
    print("candidatos:", match)
    for t in match:
        tx = json.loads(fetch(f"https://blockstream.info/api/tx/{t}"))
        print(f"\n--- tx {t} ---")
        for vout in tx["vout"]:
            print(f"  vout {vout['vout']}: {vout.get('scriptpubkey_type')} asm={vout.get('scriptpubkey_asm')!r}")
        for vin in tx["vin"]:
            print(f"  vin: prev={vin.get('prevout',{}).get('scriptpubkey_address')} scriptSig={vin.get('scriptsig','')[:120]}")
except Exception as e:
    print("Error siguiendo witness:", e)
