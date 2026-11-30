import os, sys, hashlib

sys.path.append(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
from experimento_174_harness import test_candidate, hits

print("=== EXPERIMENTO 175: NÚMEROS FORENSES ON-CHAIN Y FECHAS DE HALVING ===")

cands = set()

# 1. Bloques de Halving
blocks = ["630000", "630001", "840000", "840725"]
for b in blocks:
    cands.add(b)
cands.add("630001+840725")
cands.add("630001840725")
cands.add("840725630001")

# 2. Fechas de los dos Halvings en todos los formatos
# Halving 1: 11 de Mayo de 2020
# Halving 2: 24 de Abril de 2024
dates = [
    "11052020", "20200511", "11-05-2020", "2020-05-11", "11/05/2020",
    "24042024", "20240424", "24-04-2024", "2024-04-24", "24/04/2024",
    "May 11 2020", "11 May 2020", "April 24 2024", "24 April 2024"
]
for d in dates:
    cands.add(d)

# Cruces de fecha con nombres
for d in ["11052020", "20200511", "24042024", "630001"]:
    for n in ["lucy", "betterhalf", "gsmg", "jrk", "jork", "halving"]:
        cands.add(f"{n}{d}")
        cands.add(f"{d}{n}")
        cands.add(f"{n}_{d}")
        cands.add(f"{n}+{d}")

# 3. Timestamps exactos
cands.add("1589227370") # 2020-05-11 20:02:50
cands.add("1713995247") # 2024-04-24

# 4. Montos exactos
cands.add("250000000")
cands.add("125000000")
cands.add("375000000")
cands.add("2.5")
cands.add("1.25")
cands.add("3.75")
cands.add("2.5btc")
cands.add("1.25btc")
cands.add("3.75btc")

# 5. La frase holandesa exacta de la transacción:
# "De helft ging naar de betere helft" / "wederhelft" / "mijn wederhelft"
dutch_phrases = [
    "wederhelft", "betere helft", "de betere helft", "mijn betere helft",
    "mijn wederhelft", "halvering", "gelukkige halvering", "happy halving",
    "half en betere helft", "half en wederhelft"
]
for dp in dutch_phrases:
    cands.add(dp)
    cands.add(dp.replace(" ", ""))
    cands.add(dp.title())

# 6. TxID de la primera transacción hacia Lucy
# 2aa9a4a90be819d5122d70c993280785a0508f163521e7b38cebb4db0b071b13
txid1 = "2aa9a4a90be819d5122d70c993280785a0508f163521e7b38cebb4db0b071b13"
cands.add(txid1)
cands.add(bytes.fromhex(txid1)) # raw 32 bytes!

txid2 = "88cdb3cdca12b471551b1b26188508a14ca5fd8a415223ffb7c190381c9b9df3"
cands.add(txid2)
cands.add(bytes.fromhex(txid2))

# Cruce de TxID1 XOR TxID2
xor_txids = bytes(a ^ b for a, b in zip(bytes.fromhex(txid1), bytes.fromhex(txid2)))
cands.add(xor_txids)
cands.add(xor_txids.hex())

print(f"Probando {len(cands)} candidatos forenses de blockchain...")
for c in cands:
    test_candidate(c, "onchain_halving")

print(f"Batería terminada. Total hits válidos: {len(hits)}")

