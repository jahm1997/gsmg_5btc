# -*- coding: utf-8 -*-
"""
gsmg_env.py — Módulo de entorno para los agentes de la Oficina GSMG
Permite que los agentes importen directamente todas las herramientas, constantes y funciones de validación.
"""

import os, sys, json, math, hashlib, base64, glob
from pathlib import Path

PUZZLES_DIR = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles")
GSMG_DIR = PUZZLES_DIR / "gsmg_5btc"
sys.path.append(str(GSMG_DIR))

from gsmg_oracle import evaluar_candidato_aes, check_secp256k1_privkey, HASH160_HALF, HASH160_LUCY

# Cargar Timeline
timeline_path = GSMG_DIR / "gsmg_timeline_completo.json"
TIMELINE = json.loads(timeline_path.read_text(encoding="utf-8")) if timeline_path.exists() else {}

# Candados en orden cronológico:
GATES = {
    1: {'nombre': 'GATE 1 (ct_p32_trailing)', 'ct': (GSMG_DIR / 'ct_p32_trailing.txt').read_bytes() if (GSMG_DIR / 'ct_p32_trailing.txt').exists() else b''},
    2: {'nombre': 'GATE 2 (ct_salphaseion)', 'ct': (GSMG_DIR / 'ct_salphaseion.txt').read_bytes() if (GSMG_DIR / 'ct_salphaseion.txt').exists() else b''},
    3: {'nombre': 'GATE 3 (ct_urlblob)', 'ct': (GSMG_DIR / 'ct_urlblob.txt').read_bytes() if (GSMG_DIR / 'ct_urlblob.txt').exists() else b''},
    4: {'nombre': 'GATE 4 (ct_cosmic)', 'ct': (GSMG_DIR / 'ct_cosmic.txt').read_bytes() if (GSMG_DIR / 'ct_cosmic.txt').exists() else b''}
}

# Cargar cadenas criptográficas
bloques_file = GSMG_DIR / "bloques_salphaseion.json"
if bloques_file.exists():
    bloques = json.loads(bloques_file.read_text(encoding="utf-8"))
    faed = bloques.get("faed", "")
    dbbi = bloques.get("dbbi", "")
    abba1 = bloques.get("abba1", "")
else:
    faed = dbbi = abba1 = ""

M91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"
MATRIXSUMLIST_28 = "6108766549978798108108736759668"

def consultar_mapa(termino):
    """Busca en las 53 tarjetas del MAPA_GSMG.html."""
    termino = str(termino).lower()
    hallazgos = []
    for c in TIMELINE.get("tarjetas", []):
        txt = f"{c.get('titulo','')} {c.get('subtitulo','')} {c.get('detalles','')}".lower()
        if termino in txt:
            hallazgos.append(f"Exp {c.get('exp_id')} (Tarjeta {c.get('tarjeta_id')}): {c.get('titulo')} | {c.get('subtitulo')}")
    return hallazgos[:8]

def leer_archivo(rel_path):
    """Lee un archivo dentro de la carpeta puzzles/."""
    p = PUZZLES_DIR / rel_path
    if not p.exists():
        p = GSMG_DIR / rel_path
    if p.exists() and p.is_file():
        try:
            return p.read_text(encoding="utf-8", errors="ignore")[:3000]
        except Exception:
            return p.read_bytes()[:1000].hex()
    return f"[Archivo no encontrado: {rel_path}]"

def listar_archivos(patron="*"):
    """Lista archivos en la carpeta de gsmg_5btc matching patron."""
    return [p.name for p in GSMG_DIR.glob(patron)][:20]

def test_gate(cand_bytes, gate_id=1):
    """Prueba un candidato contra un Gate especifico (1..4) usando OpenSSL EVP (sha256 y md5)."""
    if isinstance(cand_bytes, str): cand_bytes = cand_bytes.encode("utf-8")
    ct = GATES.get(gate_id, {}).get("ct", b"")
    if not ct: return f"[Gate {gate_id} sin ciphertext]"
    res = {}
    for md in ["sha256", "md5"]:
        r = evaluar_candidato_aes(ct, cand_bytes, md=md)
        if r and (r.get("racha", 0) > 20 or r.get("pkcs7_valido", False)):
            res[md] = r
    if not res:
        res = "[0 hits (racha < 20)]"
    return res

def test_timeline_gates(cand_bytes):
    """Evalua en orden cronologico estricto: Gate 1 -> Gate 2 -> Gate 3 -> Gate 4."""
    if isinstance(cand_bytes, str): cand_bytes = cand_bytes.encode("utf-8")
    resultados = {}
    for g_id in [1, 2, 3, 4]:
        r = test_gate(cand_bytes, g_id)
        if r != "[0 hits (racha < 20)]":
            resultados[GATES[g_id]["nombre"]] = r
    return resultados if resultados else "[Todos los Gates: 0 hits]"

def verificar_secp256k1(privkey):
    """Evalua si un escalar o bytes corresponden a Half o Lucy."""
    if isinstance(privkey, bytes):
        privkey = int.from_bytes(privkey, "big")
    return check_secp256k1_privkey(privkey)
