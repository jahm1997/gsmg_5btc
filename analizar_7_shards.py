import re

shards = [
    {"num": 1, "clip": "polygon(0 0, 52% 0, 42% 34%, 0 50%)", "dx": -72, "dy": -58, "rot": -34},
    {"num": 2, "clip": "polygon(52% 0, 100% 0, 100% 43%, 62% 36%)", "dx": 74, "dy": -62, "rot": 39},
    {"num": 3, "clip": "polygon(0 50%, 42% 34%, 51% 57%, 31% 78%, 0 72%)", "dx": -84, "dy": -8, "rot": -47},
    {"num": 4, "clip": "polygon(42% 34%, 62% 36%, 71% 62%, 51% 57%)", "dx": 12, "dy": -92, "rot": 26},
    {"num": 5, "clip": "polygon(62% 36%, 100% 43%, 100% 76%, 71% 62%)", "dx": 86, "dy": 10, "rot": 51},
    {"num": 6, "clip": "polygon(0 72%, 31% 78%, 52% 100%, 0 100%)", "dx": -76, "dy": 78, "rot": 42},
    {"num": 7, "clip": "polygon(31% 78%, 71% 62%, 100% 76%, 100% 100%, 52% 100%)", "dx": 72, "dy": 82, "rot": -44},
]

print("=== LOS 7 SHARDS DEL LOGO GSMG ===")
for s in shards:
    print(f"Shard {s['num']}: dx={s['dx']:3d}vw, dy={s['dy']:3d}vh, rot={s['rot']:3d}deg | {s['clip']}")

rots = [s['rot'] for s in shards]
dxs = [s['dx'] for s in shards]
dys = [s['dy'] for s in shards]

print("\nRotaciones:", rots)
print("Suma de rotaciones:", sum(rots))
print("Valores absolutos de rotaciones:", [abs(r) for r in rots])
print("Valores absolutos mod 26 (como letras a-z):", [chr((abs(r)-1)%26 + 97) for r in rots])
print("Valores de rot mod 26:", [chr(r%26 + 97) for r in rots])

print("\nDXs:", dxs)
print("DYs:", dys)

# Note: Shard 4 is the central shard!
# polygon(42% 34%, 62% 36%, 71% 62%, 51% 57%)
# dx=12, dy=-92, rot=26
