import urllib.request
import re
import json

url = 'https://archive.org/details/cosmicdualitymys0000time'
req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
try:
    with urllib.request.urlopen(req) as resp:
        html = resp.read().decode('utf-8', errors='ignore')
    
    # Buscar patrones de search inside
    print("Longitud HTML:", len(html))
    br_search = re.findall(r'https?://[^\s"\'<>]+(?:search|BookReader)[^\s"\'<>]*', html, re.I)
    print("Links encontrados:")
    for l in set(br_search):
        print(" ->", l)
        
    # Buscar server y dir
    servers = re.findall(r'"server":"([^"]+)"', html)
    dirs = re.findall(r'"dir":"([^"]+)"', html)
    print("Servers:", servers)
    print("Dirs:", dirs)

except Exception as e:
    print("Error:", e)

