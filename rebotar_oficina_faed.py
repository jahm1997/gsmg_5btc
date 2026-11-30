#!/usr/bin/env python3
"""
Oficina Criptográfica GSMG — Laboratorio de Rebote Neuronal Multi-Agente
========================================================================
Orquestación autónoma de 3 agentes especializados usando las 2 API Keys de Gemini:
- Agente 1 (Criptoanalista Líder - Key 1): Propone hipótesis matemáticas y reducciones.
- Agente 2 (Matemático & Coder - Key 2): Genera código Python ejecutable con pruebas.
- [Loop de Ejecución Local]: Ejecuta el código del Coder contra los datos y oráculos reales.
- Agente 3 (Auditor Anti-Apofenia - Key 1): Audita los resultados reales, exige controles de 3er orden y guía la siguiente ronda.

Compatible con ejecución directa desde consola y parametrizable con cualquier reto.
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

GSMG_DIR = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
SCRATCH_DIR = GSMG_DIR / "scratch_oficina"
SCRATCH_DIR.mkdir(parents=True, exist_ok=True)

# Cargar datos criptográficos exactos
bloques_file = GSMG_DIR / "bloques_salphaseion.json"
if bloques_file.exists():
    bloques = json.loads(bloques_file.read_text(encoding="utf-8"))
    faed_raw = bloques.get("faed", "")
    dbbi_raw = bloques.get("dbbi", "")
    abba1_raw = bloques.get("abba1", "")
else:
    faed_raw = ""
    dbbi_raw = ""
    abba1_raw = ""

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
            "temperature": 0.3,
            "maxOutputTokens": 2048
        }
    }
    
    for attempt in range(3):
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
            elif r.status_code == 429:
                time.sleep(3)
                continue
            else:
                return f"[Error API {r.status_code}]: {r.text[:200]}"
        except Exception as e:
            time.sleep(2)
            if attempt == 2:
                return f"[Excepción de red]: {str(e)}"
    return "[Error]: Límite de reintentos alcanzado."

def ejecutar_codigo_coder(codigo_python: str) -> str:
    """Extrae y ejecuta localmente el código Python generado por el Coder."""
    script_path = SCRATCH_DIR / "temp_coder_run.py"
    
    # Preparar el entorno inyectando los datos y herramientas ya cargadas
    script_header = f"""# -*- coding: utf-8 -*-
import os, sys, json, math, hashlib, base64
from collections import Counter
from pathlib import Path

GSMG_DIR = Path(r"{str(GSMG_DIR)}")
sys.path.append(str(GSMG_DIR))
from gsmg_oracle import evaluar_candidato_aes, check_secp256k1_privkey

# Datos disponibles globalmente para el test:
faed = "{faed_raw}"
dbbi = "{dbbi_raw}"
abba1 = "{abba1_raw}"

# Candados criptográficos disponibles:
ct_salphaseion = (GSMG_DIR / "ct_salphaseion.txt").read_bytes() if (GSMG_DIR / "ct_salphaseion.txt").exists() else b""
ct_p32_trailing = (GSMG_DIR / "ct_p32_trailing.txt").read_bytes() if (GSMG_DIR / "ct_p32_trailing.txt").exists() else b""
ct_cosmic = (GSMG_DIR / "ct_cosmic.txt").read_bytes() if (GSMG_DIR / "ct_cosmic.txt").exists() else b""

def test_aes_all(cand_bytes):
    \"\"\"Prueba un candidato en sha256 y md5 contra todos los candados.\"\"\"
    res = {{}}
    for name, ct in [("salphaseion", ct_salphaseion), ("p32_trail", ct_p32_trailing), ("cosmic", ct_cosmic)]:
        if not ct: continue
        for md in ["sha256", "md5"]:
            r = evaluar_candidato_aes(ct, cand_bytes, md=md)
            if r["racha"] > 20 or r["pkcs7_valido"]:
                res[f"{{name}}_{{md}}"] = r
    return res

"""
    script_content = script_header + codigo_python
    script_path.write_text(script_content, encoding="utf-8")
    
    try:
        res = subprocess.run(
            [sys.executable, str(script_path)],
            capture_output=True,
            text=True,
            timeout=30,
            cwd=str(GSMG_DIR)
        )
        stdout = res.stdout.strip()
        stderr = res.stderr.strip()
        
        output = ""
        if stdout:
            output += f"[SALIDA ESTÁNDAR]:\n{stdout[:2000]}\n"
        if stderr:
            output += f"[ERRORES/ALERTAS]:\n{stderr[:800]}\n"
        if not output:
            output = "[Ejecución completada sin salida en consola]"
        return output
    except subprocess.TimeoutExpired:
        return "[Error]: El script excedió el tiempo límite de ejecución (30s)."
    except Exception as e:
        return f"[Error en ejecución]: {str(e)}"

# Prompts de Sistema Especializados
SYSTEM_CRIPTOANALISTA = f"""Eres el CRIPTOANALISTA LÍDER de la Oficina Criptográfica GSMG.
Especialidad: Criptografía clásica avanzada (Straddling Checkerboard, VIC, Nihilist, Beaufort) y álgebra modular.
HECHOS MATEMÁTICOS DEMOSTRADOS EN EL LABORATORIO:
1. 'faed' tiene longitud EXACTA de 570 caracteres en el alfabeto 'a'..'i' (base 9).
2. 'faed' tokenizado con escapes 'g' e 'i' colapsa a EXACTAMENTE 436 tokens únicos con 25 símbolos distintos (7 directos: a,b,c,d,e,f,h; 9 con escape 'g'; 9 con escape 'i').
3. El top de frecuencias es: 'e' (12.39%), 'c' (10.32%), 'h' (10.32%), 'a' (9.63%), 'd' (9.17%), 'f' (8.72%), 'b' (8.72%). Los tokens directos representan el 69.3% de la cadena, IDÉNTICO a un Straddling Checkerboard VIC en inglés.
4. 'p32_trail' (de Fase 3.2) mide exactamente 436 bytes (biyección 436 <-> 436).
5. 'dbbi' mide 91 caracteres, y (dbbi - M91) mod 26 revela 'YOUWON' (pos 21..26), 'DESK' (pos 71..74) y Tail_64 (64 caracteres).
6. Los candados criptográficos abiertos por resolver son: ct_salphaseion.txt (64B útil), ct_p32_trailing.txt (64B útil) y ct_cosmic.txt (1312B útil).

Tu misión: Proponer la hipótesis de reducción, sustitución o descifrado matemático más sólida para la cadena 'faed'. Instruye al Matemático Coder sobre cómo probarla."""

SYSTEM_MATEMATICO = f"""Eres el MATEMÁTICO & CODER de la Oficina Criptográfica GSMG.
Tu función es recibir la hipótesis del Criptoanalista Líder y escribir un script en Python AUTÓNOMO y RIGUROSO para probarla.
REGLAS OBLIGATORIAS:
1. Incluye siempre un bloque de código ```python ... ``` que sea válido y ejecutable.
2. Las variables 'faed', 'dbbi', 'abba1', 'ct_salphaseion', 'ct_p32_trailing', 'ct_cosmic' y la función 'test_aes_all(cand_bytes)' YA ESTÁN PRE-CARGADAS en el script. No necesitas volver a leer los archivos de disco.
3. Para evaluar un candidato contra AES: usa `test_aes_all(candidato_bytes)` o `evaluar_candidato_aes(ct_bytes, passphrase_bytes, md='sha256')`.
4. Mide siempre métricas cuantitativas: Índice de Coincidencia (IC), ratio de texto imprimible, racha AES o correspondencia SECP256K1."""

SYSTEM_AUDITOR = """Eres el AUDITOR ANTI-APOFENIA de la Oficina GSMG (Modo Cognitivo de 3er Orden).
Tu misión es aplicar estricto control de calidad, escepticismo científico y evitar falsos positivos:
1. Audita la hipótesis y la SALIDA REAL de la ejecución del script Python.
2. Si el script arrojó errores o métricas bajas (IC < 0.05, racha AES < 40), declara la hipótesis como REFUTADA sin piedad.
3. Si un resultado muestra una anomalía estadística real o un avance, destácalo y define el vector exacto para la siguiente ronda de rebote."""

def ejecutar_oficina(reto_usuario: str, rondas: int = 2):
    print("=" * 80)
    print("🏛️  OFICINA CRIPTOGRÁFICA GSMG — REBOTE NEURONAL MULTI-AGENTE")
    print(f"📡  Modelo: {MODEL_NAME}")
    print(f"🔑  Key 1: Gemini-A (Criptoanalista / Auditor)")
    print(f"🔑  Key 2: Gemini-B (Matemático & Coder)")
    print("=" * 80)
    
    print(f"\n👤 [DIRECTOR / USUARIO]:\n«{reto_usuario}»\n")
    
    historial = [
        {
            "role": "user",
            "content": (
                f"RETO DEL DIRECTOR: {reto_usuario}\n\n"
                f"DATOS CRIPTOGRÁFICOS CARGADOS:\n"
                f"- faed (570 chars): {faed_raw[:60]}...{faed_raw[-40:]}\n"
                f"- dbbi (91 chars): {dbbi_raw}\n"
                f"- 436 tokens comprobados en faed (escapes 'g' e 'i', 25 símbolos únicos).\n"
                f"Inicien el rebote neuronal para resolver este reto."
            )
        }
    ]
    
    for r in range(1, rondas + 1):
        print(f"\n{'#'*35} RONDA {r} {'#'*35}\n")
        
        # 1. Criptoanalista
        print("🧠 [CRIPTOANALISTA LÍDER (Key 1)] Analizando y formulando hipótesis...")
        resp_cripto = call_gemini(GEMINI_KEY_1, SYSTEM_CRIPTOANALISTA, historial)
        print(f"\n[CRIPTOANALISTA LÍDER]:\n{resp_cripto}\n")
        historial.append({"role": "model", "content": f"[CRIPTOANALISTA LÍDER]: {resp_cripto}"})
        time.sleep(1)
        
        # 2. Coder
        print("⚙️ [MATEMÁTICO & CODER (Key 2)] Escribiendo script de prueba...")
        historial.append({
            "role": "user", 
            "content": "MATEMÁTICO & CODER: Escribe el script en Python (dentro de ```python ... ```) para ejecutar y verificar la hipótesis del Criptoanalista sobre faed."
        })
        resp_coder = call_gemini(GEMINI_KEY_2, SYSTEM_MATEMATICO, historial)
        print(f"\n[MATEMÁTICO & CODER]:\n{resp_coder}\n")
        historial.append({"role": "model", "content": f"[MATEMÁTICO & CODER]: {resp_coder}"})
        
        # 3. Ejecución en vivo del código
        codigos = re.findall(r"```python(.*?)```", resp_coder, re.DOTALL)
        if codigos:
            print("⚡ [SISTEMA DE EJECUCIÓN LOCAL] Ejecutando código del Coder en Python...")
            script_code = codigos[0].strip()
            salida_real = ejecutar_codigo_coder(script_code)
            print(f"\n--- RESULTADO DE EJECUCIÓN EN VIVO ---\n{salida_real}\n--------------------------------------\n")
            feedback_ejecucion = f"El código del Matemático fue ejecutado localmente con el siguiente resultado:\n{salida_real}"
        else:
            feedback_ejecucion = "El Matemático no proporcionó un bloque de código ejecutable."
            print("⚠️ No se detectó bloque de código Python para ejecutar.")
            
        time.sleep(1)
        
        # 4. Auditor
        print("🔍 [AUDITOR ANTI-APOFENIA (Key 1)] Evaluando resultados reales y auditando...")
        historial.append({
            "role": "user",
            "content": f"AUDITOR ANTI-APOFENIA: Audita los resultados de esta ronda.\n{feedback_ejecucion}\nEvalúa si la hipótesis se sostiene, si hay avance real o falsación, y sintetiza el foco para el siguiente paso."
        })
        resp_auditor = call_gemini(GEMINI_KEY_1, SYSTEM_AUDITOR, historial)
        print(f"\n[AUDITOR ANTI-APOFENIA]:\n{resp_auditor}\n")
        historial.append({"role": "model", "content": f"[AUDITOR ANTI-APOFENIA]: {resp_auditor}"})
        time.sleep(1)

    print("\n" + "=" * 80)
    print("🎯 SESIÓN DE REBOTE NEURONAL FINALIZADA")
    print("=" * 80)

if __name__ == "__main__":
    reto = (
        "Resolveremos este reto: analicen a fondo la cadena 'faed' (570 caracteres). "
        "Comuníquense entre ustedes, generen ideas, propongan métodos de reducción y validen. "
        "Necesitamos descifrar qué información contiene faed o si es un operador matricial."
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
                
    ejecutar_oficina(reto_usuario=reto, rondas=rondas)
