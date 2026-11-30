import json
import re
from pathlib import Path

BASE = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")

# 1. Parse hj_content_sowut-data.js
raw = (BASE / "hj_content_sowut-data.js").read_text(encoding="utf-8", errors="replace")
idx = raw.find("{")
data, _ = json.JSONDecoder().raw_decode(raw[idx:])
msgs = data["messages"]
print(f"Total mensajes en hj_content_sowut-data.js: {len(msgs)}")

target_ids = {
    60307, 60308, 60309, 60310, 60311, 60312, 60314, 60316, 60317, 60318,
    70303, 70304, 70305, 70306, 70307, 70309, 70311,
    8310, 8311, 8315, 8328, 8438,
    39224, 39229, 39232, 39233, 39234, 39237, 39241
}

print("\n=== MENSAJES OBJETIVO EN SOWUT-DATA ===")
for m in msgs:
    mid = m.get("id")
    txt = (m.get("text") or "").lower()
    rt = m.get("reply_to") or {}
    rt_str = json.dumps(rt, ensure_ascii=False).lower()
    rep_str = json.dumps(m.get("replies") or [], ensure_ascii=False).lower()
    if (
        mid in target_ids
        or "gnomad" in txt or "gnomad" in rt_str or "gnomad" in rep_str
        or "barrystyle" in txt or "barrystyle" in rt_str or "barrystyle" in rep_str
        or (60285 <= mid <= 60327)
        or (70300 <= mid <= 70380)
        or (8300 <= mid <= 8340)
        or (39215 <= mid <= 39245)
    ):
        print(json.dumps(m, ensure_ascii=False))

# 2. Parse hj_content_attempts.js for gnomad / barrystyle / Cosmic Duality / 60312 / 60309 / 70307
att_raw = (BASE / "hj_content_attempts.js").read_text(encoding="utf-8", errors="replace")
print("\n=== BUSQUEDA EN hj_content_attempts.js ===")
for kw in ["gnomad", "barrystyle", "60309", "60312", "70307", "70303", "8311", "8315", "8328", "39224", "39237", "cosmic"]:
    hits = [m.start() for m in re.finditer(re.escape(kw), att_raw, re.IGNORECASE)]
    print(f"kw={kw}: {len(hits)} hits")
    for pos in hits[:5]:
        s = max(0, pos - 200)
        e = min(len(att_raw), pos + 300)
        print("  CONTEXT:", att_raw[s:e].replace("\n", " "))
