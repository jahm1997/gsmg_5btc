#!/usr/bin/env python3
"""
Oficina Criptográfica GSMG — Laboratorio de Rebote Neuronal Global con Timeline y Acceso Total
=============================================================================================
Orquestación multi-agente con acceso completo al ecosistema de GSMG:
- Base de Conocimiento Global: 53 Tarjetas de MAPA_GSMG.html (Exp 1 a Exp 723).
- Cronología Estricta de 4 Candados:
    1. GATE 1: ct_p32_trailing.txt (Extremo final de Fase 3.2, 436 bytes biyectivo con faed)
    2. GATE 2: ct_salphaseion.txt (Ciphertext H1 de Sopa SalPhaseIon tras Tramo 0 y Shabef)
    3. GATE 3: ct_urlblob.txt (Blob esteganográfico de terminal / carrier anomaly)
    4. GATE 4: ct_cosmic.txt (Gran Receta Cósmica Maestra — PUERTA FINAL)
"""

import os
import sys
import re
import json
import time
import subprocess
import requests
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8", line_buffering=True)

# Claves de Gemini del usuario (obtenidas via variable de entorno o placeholder seguro)
GEMINI_KEY_1 = os.environ.get("GEMINI_KEY_1", "")
GEMINI_KEY_2 = os.environ.get("GEMINI_KEY_2", "")
MODEL_NAME = "gemini-flash-lite-latest"

PUZZLES_DIR = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles")
GSMG_DIR = PUZZLES_DIR / "gsmg_5btc"
AUTOGEN_DIR = Path(r"c:\PROYECTOS\jahm1997\autogen-workspace")
SCRATCH_DIR = GSMG_DIR / "scratch_oficina"
SCRATCH_DIR.mkdir(parents=True, exist_ok=True)

# Cargar Timeline y Base de Conocimiento
timeline_file = GSMG_DIR / "gsmg_timeline_completo.json"
TIMELINE_DATA = json.loads(timeline_file.read_text(encoding="utf-8")) if timeline_file.exists() else {}

def call_gemini(api_key: str, system_prompt: str, conversation_history: list) -> str:
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL_NAME}:generateContent?key={api_key}"
    
    contents = []
    full_first_prompt = f"[INSTRUCCIÓN DE ROL / SISTEMA]:\n{system_prompt}\n\n[CONTEXTO / HISTORIAL]:\n"
    
    for idx, msg in enumerate(conversation_history):
        role_label = "user" if msg["role"] != "model" else "model"
        text_content = msg["content"]
        if idx == 0:
            text_content = full_first_prompt + text_content
        contents.append({"role": role_label, "parts": [{"text": text_content}]})
        
    payload = {
        "contents": contents,
        "generationConfig": {
            "temperature": 0.35,
            "maxOutputTokens": 2048
        }
    }
    
    for attempt in range(4):
        try:
            r = requests.post(url, json=payload, timeout=35)
            if r.status_code == 200:
                data = r.json()
                candidate = data["candidates"][0]
                parts = candidate.get("content", {}).get("parts", [])
                text_out = "".join(p.get("text", "") for p in parts if "text" in p).strip()
                if not text_out and "parts" in candidate.get("content", {}):
                    text_out = str(candidate["content"]["parts"])
                return text_out
            elif r.status_code in (429, 503):
                wait_sec = (attempt + 1) * 3
                time.sleep(wait_sec)
                continue
            else:
                return f"[Error API {r.status_code}]: {r.text[:200]}"
        except Exception as e:
            time.sleep(2)
            if attempt == 3:
                return f"[Excepción de red]: {str(e)}"
    return "[Error]: Límite de reintentos alcanzado (503 / 429)."

def ejecutar_codigo_coder(codigo_python: str) -> str:
    """Ejecuta localmente el script generado por el Coder con entorno enriquecido."""
    script_path = SCRATCH_DIR / "temp_coder_timeline_run.py"
    
    script_header = f"""# -*- coding: utf-8 -*-
import os, sys, json, math, hashlib, base64, glob
from collections import Counter
from pathlib import Path

PUZZLES_DIR = Path(r"{str(PUZZLES_DIR)}")
GSMG_DIR = Path(r"{str(GSMG_DIR)}")
AUTOGEN_DIR = Path(r"{str(AUTOGEN_DIR)}")

sys.path.insert(0, str(GSMG_DIR))
sys.path.insert(0, str(AUTOGEN_DIR))

# Importar entorno canónico
from gsmg_env import (
    consultar_mapa, leer_archivo, listar_archivos, 
    test_gate, test_timeline_gates, verificar_secp256k1,
    faed, dbbi, abba1, M91, MATRIXSUMLIST_28, TIMELINE, GATES
)
"""
    script_content = script_header + codigo_python
    script_path.write_text(script_content, encoding="utf-8")
    
    try:
        res = subprocess.run(
            [sys.executable, str(script_path)],
            capture_output=True,
            text=True,
            timeout=35,
            cwd=str(GSMG_DIR)
        )
        stdout = res.stdout.strip()
        stderr = res.stderr.strip()
        
        output = ""
        if stdout:
            output += f"[SALIDA ESTÁNDAR]:\n{stdout[:2200]}\n"
        if stderr:
            output += f"[ERRORES/ALERTAS]:\n{stderr[:800]}\n"
        if not output:
            output = "[Ejecución completada sin salida en consola]"
        return output
    except subprocess.TimeoutExpired:
        return "[Error]: El script excedió el tiempo límite de ejecución (35s)."
    except Exception as e:
        return f"[Error en ejecución]: {str(e)}"

# Prompts Globales del Timeline y la Cronología
SYSTEM_CRIPTOANALISTA = """Eres el CRIPTOANALISTA LÍDER de la Oficina GSMG.
Especialidad: Criptoanálisis integral, visión cronológica de puzzles y reducción algebraica.

MAPA Y TIMELINE DEL PUZZLE (ORQUESTACIÓN CRONOLÓGICA):
El creador (Jrk Bgrt) construyó un puzzle secuencial de 4 fases y 4 candados cerrados que deben abrirse EN ORDEN:
1. FASE 1 (Génesis 14x14, theseedisplanted) -> Resuelta (billetera Half).
2. FASE 2 (ct_phase2.txt) -> Resuelta con 'causality' (racha 600+).
3. FASE 3.1 (Monólogo del Arquitecto, 1539B) -> Resuelta con IBM1141 / Beaufort 'THEMATRIXHASYOU'.
4. FASE 3.2 (ct_phase32.txt) -> Resuelta con 'jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple' (racha 400+), VIC-149 y M91.

PUERTAS ACTIVAS POR RESOLVER (SECUENCIA ESTRICTA):
* PUERTA 1 (ACTIVA AHORA): GATE 1 (`ct_p32_trailing.txt`)
  - Es el residuo final de la Fase 3.2 (p32_trail = 436 bytes).
  - Guarda biyección 1:1 exacta con los 436 tokens del Straddling Checkerboard de 'faed' (570 chars).
  - Candado AES de 128B Base64 (64B útil, Salt: b45a5e3d827593ca).
* PUERTA 2: GATE 2 (`ct_salphaseion.txt`)
  - Sopa SalPhaseIon (Tramo 0: matrixsumlist 28 sumas, faed 436 tokens, dbbi 91 chars -> YOUWON + DESK + Tail_64, agda -> ciaobellao, cfob -> thispassword).
  - Tramo 1: 'shabefourfirsthintisyourlastcommand'.
  - Candado AES de 128B Base64 (64B útil, Salt: 3ab585348552415d).
* PUERTA 3: GATE 3 (`ct_urlblob.txt`)
  - Candado AES de 152B Base64 (80B útil, Salt: 74c974e3f92e64b5).
* PUERTA 4: GATE 4 (`ct_cosmic.txt`) — PUERTA FINAL
  - Receta Cósmica Maestra (1312B útil). NO saltar aquí sin antes abrir las puertas previas.

REGLAS DE REBOTE:
1. Concéntrate en la PUERTA ACTIVA: GATE 1 (y su acoplamiento inmediato con GATE 2).
2. Tienes acceso al historial completo (53 experimentos de MAPA_GSMG.html).
3. Propón hipótesis fundamentadas sobre cómo los 436 tokens de faed, la clave numérica VIC derivada de dbbi, o las palabras clave del autor abren GATE 1."""

SYSTEM_MATEMATICO = """Eres el MATEMÁTICO & CODER de la Oficina GSMG.
Tu función es recibir la hipótesis del Criptoanalista y escribir código Python ejecutable en ```python ... ```.

HERRAMIENTAS Y FUNCIONES DISPONIBLES EN TU ENTORNO:
- Ya están importadas automáticamente desde gsmg_env:
  `consultar_mapa(termino)`, `leer_archivo(rel_path)`, `listar_archivos(patron)`,
  `test_gate(cand_bytes, gate_id)`, `test_timeline_gates(cand_bytes)`,
  `verificar_secp256k1(privkey)`, `faed`, `dbbi`, `abba1`, `M91`, `MATRIXSUMLIST_28`, `TIMELINE`, `GATES`.
- NO necesitas redefinir estas funciones ni preocuparte por imports de gsmg_env.

REGLAS:
1. Escribe siempre código Python autónomo y sintácticamente válido.
2. Si investigas datos, usa `consultar_mapa` o `leer_archivo` para fundamentar tu script.
3. Prioriza pruebas sobre GATE 1 (`ct_p32_trailing.txt`) y GATE 2 (`ct_salphaseion.txt`)."""

SYSTEM_AUDITOR = """Eres el AUDITOR ANTI-APOFENIA de la Oficina GSMG (Modo Cognitivo de 3er Orden).
Misión: Mantener al equipo alineado con el método científico, el timeline cronológico y la evidencia dura.
1. Audita la hipótesis y la salida real del código.
2. Si un agente intenta atacar Gate 4 (Cosmic) saltándose Gate 1 y Gate 2, lo devuelves al orden cronológico de inmediato.
3. Si las métricas (IC < 0.05, racha AES < 40) demuestran que una hipótesis falló, declárala REFUTADA y redirige el rebote hacia una solución estructural."""

def ejecutar_oficina_timeline(reto_usuario: str, rondas: int = 2):
    print("=" * 84)
    print("🏛️  OFICINA CRIPTOGRÁFICA GSMG — LABORATORIO DE REBOTE CON TIMELINE Y ACCESO TOTAL")
    print(f"📡  Modelo: {MODEL_NAME} | 2 Keys de Gemini activas")
    print("📚  Base de Conocimiento: 53 Tarjetas de MAPA_GSMG.html + Ecosistema 'puzzles'")
    print("⏳  Cronología de Candados: GATE 1 (p32_trail) -> GATE 2 (salphaseion) -> GATE 3 -> GATE 4")
    print("=" * 84)
    
    print(f"\n👤 [DIRECTOR / USUARIO]:\n«{reto_usuario}»\n")
    
    historial = [
        {
            "role": "user",
            "content": (
                f"DIRECTIVA DEL DIRECTOR:\n{reto_usuario}\n\n"
                f"ESTADO DEL PUZZLE:\n"
                f"- Se cuenta con el timeline completo y las 53 tarjetas de investigación de MAPA_GSMG.html.\n"
                f"- Candado Objetivo Inmediato: GATE 1 (`ct_p32_trailing.txt`, derivado de p32_trail 436 bytes y acoplado a faed 436 tokens) "
                f"y GATE 2 (`ct_salphaseion.txt`, Ciphertext H1 de SalPhaseIon).\n"
                f"- No saltar a Gate 4 (Cosmic) hasta no abrir Gate 1 y Gate 2.\n"
                f"Inicien la sesión de rebote neuronal."
            )
        }
    ]
    
    for r in range(1, rondas + 1):
        print(f"\n{'#'*36} RONDA {r} {'#'*36}\n")
        
        # 1. Criptoanalista
        print("🧠 [CRIPTOANALISTA LÍDER (Key 1)] Analizando mapa, timeline y formulando hipótesis...")
        resp_cripto = call_gemini(GEMINI_KEY_1, SYSTEM_CRIPTOANALISTA, historial)
        print(f"\n[CRIPTOANALISTA LÍDER]:\n{resp_cripto}\n")
        historial.append({"role": "model", "content": f"[CRIPTOANALISTA LÍDER]: {resp_cripto}"})
        time.sleep(1)
        
        # 2. Coder
        print("⚙️ [MATEMÁTICO & CODER (Key 2)] Consultando recursos y escribiendo script...")
        historial.append({
            "role": "user", 
            "content": "MATEMÁTICO & CODER: Escribe el script en Python (dentro de ```python ... ```) para consultar el mapa/archivos necesarios y evaluar la hipótesis contra GATE 1 / GATE 2."
        })
        resp_coder = call_gemini(GEMINI_KEY_2, SYSTEM_MATEMATICO, historial)
        print(f"\n[MATEMÁTICO & CODER]:\n{resp_coder}\n")
        historial.append({"role": "model", "content": f"[MATEMÁTICO & CODER]: {resp_coder}"})
        
        # 3. Ejecución en vivo
        codigos = re.findall(r"```python(.*?)```", resp_coder, re.DOTALL)
        if codigos:
            print("⚡ [SISTEMA DE EJECUCIÓN LOCAL] Ejecutando script del Coder en el ecosistema GSMG...")
            script_code = codigos[0].strip()
            salida_real = ejecutar_codigo_coder(script_code)
            print(f"\n--- RESULTADO DE EJECUCIÓN EN VIVO ---\n{salida_real}\n--------------------------------------\n")
            feedback_ejecucion = f"El código del Matemático fue ejecutado localmente con el siguiente resultado:\n{salida_real}"
        else:
            feedback_ejecucion = "El Matemático no proporcionó un bloque de código ejecutable."
            print("⚠️ No se detectó bloque de código Python.")
            
        time.sleep(1)
        
        # 4. Auditor
        print("🔍 [AUDITOR ANTI-APOFENIA (Key 1)] Auditando resultados con Razonamiento de 3er Orden...")
        historial.append({
            "role": "user",
            "content": f"AUDITOR ANTI-APOFENIA: Audita los resultados de esta ronda.\n{feedback_ejecucion}\nVerifica estricto apego al timeline, evalúa si la hipótesis sobre GATE 1/GATE 2 se sostiene o se refuta, y define el siguiente paso."
        })
        resp_auditor = call_gemini(GEMINI_KEY_1, SYSTEM_AUDITOR, historial)
        print(f"\n[AUDITOR ANTI-APOFENIA]:\n{resp_auditor}\n")
        historial.append({"role": "model", "content": f"[AUDITOR ANTI-APOFENIA]: {resp_auditor}"})
        time.sleep(1)

    print("\n" + "=" * 84)
    print("🎯 SESIÓN DE REBOTE NEURONAL FINALIZADA")
    print("=" * 84)

if __name__ == "__main__":
    reto = (
        "Revisen todo el timeline del puzzle, el mapa de 53 tarjetas y los archivos de 'puzzles'. "
        "Ataquen de manera lógica y secuencial: primero GATE 1 (ct_p32_trailing.txt) y GATE 2 (ct_salphaseion.txt). "
        "Reboten ideas sobre cómo articular la clave de transposición numérica de dbbi y los 436 tokens de faed para abrir GATE 1."
    )
    rondas = 2
    if len(sys.argv) > 1:
        arg1 = sys.argv[1]
        if arg1.isdigit():
            rondas = int(arg1)
        else:
            reto = arg1
            if len(sys.argv) > 2 and sys.argv[2].isdigit():
                rondas = int(sys.argv[2])
                
    ejecutar_oficina_timeline(reto_usuario=reto, rondas=rondas)
