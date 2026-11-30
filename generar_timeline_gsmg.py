#!/usr/bin/env python3
"""
Generador del Timeline y Base de Conocimiento Global de GSMG 5 BTC
Extrae las 53 tarjetas de MAPA_GSMG.html y estructura la cronología secuencial de los 4 Candados.
"""

import re
import json
from pathlib import Path

GSMG_DIR = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
HTML_PATH = GSMG_DIR / "MAPA_GSMG.html"
OUT_JSON = GSMG_DIR / "gsmg_timeline_completo.json"

def generar():
    html = HTML_PATH.read_text(encoding="utf-8", errors="ignore")
    
    # Extraer filas de la tabla
    # Cada fila contiene: <td><b>N. <code>Titulo</code><br><code>Exp X</code>: Subtitulo</b></td> <td>Detalles</td> <td>Metricas</td>
    pattern = re.compile(
        r'<tr>\s*<td><b>(\d+)\.\s*<code>(.*?)</code>.*?Exp\s*(\d+)</code>:\s*(.*?)</b></td>\s*<td>(.*?)</td>\s*<td>(.*?)</td>\s*</tr>',
        re.DOTALL
    )
    
    matches = pattern.findall(html)
    cards = []
    for m in matches:
        num = int(m[0])
        titulo = re.sub(r'<.*?>', '', m[1]).strip()
        exp_id = int(m[2])
        subtitulo = re.sub(r'<.*?>', '', m[3]).strip()
        detalles = re.sub(r'<.*?>', '', m[4]).strip()
        metricas = re.sub(r'<.*?>', '', m[5]).strip()
        
        cards.append({
            "tarjeta_id": num,
            "exp_id": exp_id,
            "titulo": titulo,
            "subtitulo": subtitulo,
            "detalles": detalles,
            "metricas": metricas
        })
        
    timeline_gates = [
        {
            "orden": 1,
            "gate": "GATE 1: ct_p32_trailing.txt",
            "archivo": "ct_p32_trailing.txt",
            "tamano_b64": 128,
            "tamano_util": 64,
            "salt_hex": "b45a5e3d827593ca",
            "contexto": "Extremo final de Fase 3.2 (p32_trail = 436 bytes). Guarda biyeccion 1:1 exacta con los 436 tokens del Tablero Escalonado de faed. Se abre ANTES de SalPhaseIon."
        },
        {
            "orden": 2,
            "gate": "GATE 2: ct_salphaseion.txt",
            "archivo": "ct_salphaseion.txt",
            "tamano_b64": 128,
            "tamano_util": 64,
            "salt_hex": "3ab585348552415d",
            "contexto": "Ciphertext H1 de SalPhaseIon (Tramo 2). Sucede a la directiva 'shabefourfirsthintisyourlastcommand' tras resolver Tramo 0 (matrixsumlist 28 digitos, faed 436 tokens, dbbi 91 chars -> YOUWON + DESK + Tail_64, agda -> ciaobellao, cfob -> thispassword)."
        },
        {
            "orden": 3,
            "gate": "GATE 3: ct_urlblob.txt",
            "archivo": "ct_urlblob.txt",
            "tamano_b64": 152,
            "tamano_util": 80,
            "salt_hex": "74c974e3f92e64b5",
            "contexto": "Blob esteganografico URL derivado de la terminal HTML y anomalías portadoras (Rabbit's nest, System Failure)."
        },
        {
            "orden": 4,
            "gate": "GATE 4: ct_cosmic.txt",
            "archivo": "ct_cosmic.txt",
            "tamano_b64": 1792,
            "tamano_util": 1312,
            "salt_hex": "2d3f6fe06dc950e6",
            "contexto": "Gran Receta Cosmica Maestra. Ensamblaje final de todos los componentes resueltos (yellowblueprimes, matrixsumlist 28 digitos, ciaobellao, yinyang 86/86, etc.). PUERTA FINAL."
        }
    ]
    
    data = {
        "total_tarjetas_mapa": len(cards),
        "tarjetas": cards,
        "gates_cronologicos": timeline_gates,
        "constantes_probadas": {
            "M91": "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE",
            "matrixsumlist_28_digitos": "6108766549978798108108736759668",
            "ciaobellao": "agda base-16 -> ciaobellao (63 digitos)",
            "thispassword": "cfob base-16 -> thispassword (29 digitos)",
            "enter_abba2": "abba2 40 bits -> enter",
            "shabef_directivas": [
                "shabefourfirsthintisyourlastcommand",
                "shabefanstoo"
            ],
            "balance_yinyang_14x14": "196 celdas = 24 coloreadas (bit LSB de estos 24B) + 86 negras + 86 blancas",
            "primos_genesis_ulam": "479 y 484 (suma 963)"
        }
    }
    
    OUT_JSON.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[+] Timeline y Base de Conocimiento generados exitosamente: {len(cards)} tarjetas indexadas.")

if __name__ == "__main__":
    generar()
