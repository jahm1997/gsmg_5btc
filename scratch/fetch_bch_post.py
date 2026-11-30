import urllib.request
import json
import re

url = "https://bitcoincashresearch.org/t/p2sh32-a-long-term-solution-for-80-bit-p2sh-collision-attacks/750.json"
try:
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req) as resp:
        data = json.loads(resp.read().decode("utf-8"))
        posts = data.get("post_stream", {}).get("posts", [])
        for p in posts[:5]:
            print(f"=== Post {p.get('post_number')} by {p.get('username')} ({p.get('created_at')}) ===")
            clean = re.sub("<[^<]+?>", "", p.get("cooked", ""))
            print(clean[:800])
except Exception as e:
    print("Error:", e)
