import os, sys, hashlib

sys.path.append(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
from experimento_174_harness import test_candidate, hits

print("=== EXPERIMENTO 177: LAST WORDS BEFORE ARCHI CHOICE IS THIS PASSWORD ===")

# Todas las frases posibles de "last words before archichoice"
quotes = [
    # 1. Hope (mencionado directamente por Jrk en Telegram msg #8518)
    "Hope", "hope", "HOPE", "Hope..", "hope..", "Hope.", "hope.",
    "Hope. It is the quintessential human delusion, simultaneously the source of your greatest strength, and your greatest weakness.",
    "Hope, it is the quintessential human delusion, simultaneously the source of your greatest strength, and your greatest weakness.",
    "Hope it is the quintessential human delusion simultaneously the source of your greatest strength and your greatest weakness.",
    "hope it is the quintessential human delusion simultaneously the source of your greatest strength and your greatest weakness",
    "hopeitisthequintessentialhumandelusionsimultaneouslythesourceofyourgreateststrengthandyourgreatestweakness",
    
    # 2. She is going to die
    "She is going to die", "she is going to die", "sheisgoingtodie",
    "She is going to die, and there is nothing you can do to stop it.",
    "she is going to die and there is nothing you can do to stop it",
    "sheisgoingtodieandthereisnothingyoucandotostopit",
    
    # 3. If I were you, I would hope that we don't meet again
    "If I were you, I would hope that we don't meet again.",
    "If I were you I would hope that we dont meet again.",
    "if i were you i would hope that we dont meet again",
    "ifiwereyouiwouldhopethatwedontmeetagain",
    
    # 4. We won't
    "We won't", "we won't", "We wont", "we wont", "wewont", "WEWONT",
    "We won't.", "we won't.", "We wont.", "we wont.",
    
    # 5. The problem is choice
    "The problem is choice", "the problem is choice", "theproblemischoice",
    "Choice is an illusion", "choice is an illusion", "choiceisanillusion",
    
    # 6. Trinity
    "Trinity", "trinity", "TRINITY",
    
    # 7. Frases literales de los bloques
    "lastwordsbeforearchichoice", "last words before archi choice",
    "last words before architect choice", "lastwordsbeforearchitectchoice",
    "lastwordsbeforearchitectschoice",
    "thispassword", "this password", "THISPASSWORD",
    
    # 8. Combinaciones: lastwordsbeforearchichoice + thispassword
    "lastwordsbeforearchichoicethispassword",
    "thispasswordlastwordsbeforearchichoice",
    "lastwordsbeforearchichoice thispassword",
    "thispassword lastwordsbeforearchichoice",
]

cands = set()

for q in quotes:
    cands.add(q)
    cands.add(q.lower())
    cands.add(q.upper())
    clean = "".join(c for c in q.lower() if c.isalnum())
    cands.add(clean)

# También combinaciones con shabef (sha256)
for q in quotes:
    clean = "".join(c for c in q.lower() if c.isalnum())
    h = hashlib.sha256(clean.encode()).hexdigest()
    cands.add(h)
    # sha256 con salto de línea (echo de linux)
    h_nl = hashlib.sha256((clean + "\n").encode()).hexdigest()
    cands.add(h_nl)

# Cruce con "ourfirsthintisyourlastcommand"
for q in ["hope", "wewont", "sheisgoingtodie", "ifiwereyouiwouldhopethatwedontmeetagain", "thispassword"]:
    cands.add(f"ourfirsthintisyourlastcommand{q}")
    cands.add(f"{q}ourfirsthintisyourlastcommand")
    cands.add(f"{q}anstoo")
    cands.add(f"anstoo{q}")
    
    # sha256(cmd) + sha256(q)
    h_cmd = hashlib.sha256(b"ourfirsthintisyourlastcommand").hexdigest()
    h_q = hashlib.sha256(q.encode()).hexdigest()
    cands.add(f"{h_cmd}{h_q}")
    cands.add(f"{h_cmd}\n{h_q}")
    cands.add(f"{h_cmd}enter{h_q}")
    cands.add(f"{h_q}{h_cmd}")

print(f"Probando {len(cands)} candidatos de las últimas palabras del Arquitecto...")

for c in cands:
    test_candidate(c, "last_words_archi")

print(f"Batería terminada. Total hits válidos: {len(hits)}")

