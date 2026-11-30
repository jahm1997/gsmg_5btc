#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Experimento 148 (terreno nuevo 4): forense on-chain del funding tx.
 Analiza locktime, nSequence, scriptSig, valores, timestamps y orden de outputs
 de las transacciones de la direccion premio y de Lucy, buscando numeros ocultos.
"""
import urllib.request, json

def get(url):
    req=urllib.request.Request(url, headers={"User-Agent":"Mozilla/5.0"})
    return urllib.request.urlopen(req, timeout=30).read()

PRIZE="1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe"
LUCY="17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa"

for name,addr in (("PRIZE",PRIZE),("LUCY",LUCY)):
    print(f"\n========== {name} {addr} ==========")
    try:
        d=json.loads(get(f"https://blockstream.info/api/address/{addr}"))
        print(f"balance confirmado: {d.get('chain_stats',{}).get('funded_txo_sum')} sats")
        print(f"spent: {d.get('chain_stats',{}).get('spent_txo_sum')} sats")
        print(f"tx count: {d.get('chain_stats',{}).get('tx_count')}")
    except Exception as e:
        print("error address:",e); continue
    try:
        txs=json.loads(get(f"https://blockstream.info/api/address/{addr}/txs"))
        for tx in txs[:6]:
            txid=tx["txid"]
            print(f"\n--- tx {txid}  (block {tx.get('status',{}).get('block_height')}, time {tx.get('status',{}).get('block_time')}) ---")
            hexraw=get(f"https://blockstream.info/api/tx/{txid}/hex").decode().strip()
            print(f"  hex len: {len(hexraw)}")
            print(f"  primeros 120 hex: {hexraw[:120]}")
            # version (4 bytes LE)
            ver=int(hexraw[:8][::-1],16) if len(hexraw)>=8 else None
            print(f"  version: {ver}")
            # locktime = ultimos 4 bytes LE
            if len(hexraw)>=8:
                lock=int(hexraw[-8:][::-1],16)
                print(f"  LOCKTIME: {lock}  (0x{lock:08x})  -> ASCII? {bytes.fromhex(hexraw[-8:])!r}")
    except Exception as e:
        print("error txs:",e)
