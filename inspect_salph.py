import base64
from pathlib import Path

BASE_DIR = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
ct_path = BASE_DIR / "ct_salphaseion.txt"
with open(ct_path, "rb") as f:
    ct = f.read()

print("ct_salphaseion len:", len(ct))
print("salt:", ct[8:16].hex())
b64 = base64.b64encode(ct).decode('ascii')
print("b64 len:", len(b64))
print("b64:", b64)
