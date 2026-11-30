"""
Exp 730 — Verificación Determinista de los Hallazgos de Psicología del Autor (Jrk / @SoWut)
CERO fuerza bruta ciega. Únicamente candidatos lógicos derivados de:
1. El Delta exacto entre el guion original del Arquitecto (The Matrix Reloaded, 2003)
   y la parodia de Jrk en architect_full_monologue.txt (1,539 chars).
2. La conexión documentada en naddiseo_audit/unverified__11110.md y validada por Jrk en #8354 y #66573:
   - Los 24 LSBs Azul/Amarillo de Fase 0: 111101110011110110010010 (hex f73d92, dec 16203154).
   - La solución lógica de la Parte 5 ("Theory of Everything" -> 11110 = 30):
     Carrey (23), James Gates (Supersymmetry / Adinkra codes), Simulacra and Simulation, Overlord.
3. El Microstep de salphaseion.ipynb ("Partly", "1 microstep further", ASCII 127 = DEL, "zeroed out"):
   - Extracción directa desde sopa_salphaseion_cruda.txt de dbbi (91 chars en {a..i}) y faed (570 chars en {a..i}),
     evaluando filtrado primo/no-primo ("reinserting the prime basics"), DEL/zero-out y el pipeline exacto:
     matrixsumlist + enter + lastwordsbeforearchichoice + thispassword + ourfirsthintisyourlastcommand + anstoo.
"""

import os
import sys
import base64
import hashlib

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)

from gsmg_oracle import (
    cargar_4_candados,
    evaluar_candidato_aes,
    check_secp256k1_privkey,
    check_secp256k1_matches,
)


def is_prime(n: int) -> bool:
    if n < 2:
        return False
    for i in range(2, int(n**0.5) + 1):
        if n % i == 0:
            return False
    return True


def prime_chars(s: str) -> str:
    return "".join(ch for idx, ch in enumerate(s, 1) if is_prime(idx))


def nonprime_chars(s: str) -> str:
    return "".join(ch for idx, ch in enumerate(s, 1) if not is_prime(idx))


def main():
    # 1. Controles positivos obligatorios
    with open(os.path.join(BASE_DIR, "ct_phase32.txt"), "rb") as f:
        ct_p32 = base64.b64decode(b"".join(f.read().split()))
    pw_p32 = "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple"
    r1 = evaluar_candidato_aes(ct_p32, hashlib.sha256(pw_p32.encode()).hexdigest().encode())
    assert r1 and r1.get("accepted"), "Fallo en control positivo ct_phase32.txt"

    with open(os.path.join(BASE_DIR, "ct_phase2.txt"), "rb") as f:
        ct_p2 = base64.b64decode(b"".join(f.read().split()))
    pw_p2 = "causality"
    r2 = evaluar_candidato_aes(ct_p2, hashlib.sha256(pw_p2.encode()).hexdigest().encode())
    assert r2 and r2.get("accepted"), "Fallo en control positivo ct_phase2.txt"
    print("[OK] Controles positivos verificados (ct_phase2.txt y ct_phase32.txt).")

    # 2. Extracción exacta de dbbi (91 chars) y faed (570 chars) desde sopa_salphaseion_cruda.txt
    with open(os.path.join(BASE_DIR, "sopa_salphaseion_cruda.txt"), "r", encoding="utf-8") as f:
        sopa = f.read().strip()

    s_dbbi = sopa[:91]
    s_abba1 = sopa[91:195]
    s_faed = sopa[195:765]
    assert len(s_dbbi) == 91 and s_dbbi.startswith("dbbi")
    assert len(s_faed) == 570 and s_faed.startswith("faed")
    print(f"[INFO] s_dbbi ({len(s_dbbi)} chars): {s_dbbi[:24]}...{s_dbbi[-16:]}")
    print(f"[INFO] s_faed ({len(s_faed)} chars): {s_faed[:24]}...{s_faed[-16:]}")

    # Transformaciones deterministas sobre s_dbbi (91) y s_faed (570):
    # - Posiciones primas (pi(91) = 24 chars en dbbi; pi(570) = 104 chars en faed)
    # - Posiciones compuestas (91 - 24 = 67 chars en dbbi; 570 - 104 = 466 chars en faed)
    # - Conversión a dígitos 1..9 (a=1..i=9) y 0..8 (a=0..i=8)
    dbbi_p24 = prime_chars(s_dbbi)
    dbbi_np67 = nonprime_chars(s_dbbi)
    faed_p104 = prime_chars(s_faed)
    faed_np466 = nonprime_chars(s_faed)

    # Decodificación de faed_p104 (104 chars, igual que len(abba1)=104 = 13 bytes * 8 bits)
    # Si a..i se mapea por paridad (a,c,e,g,i -> 1/0) en los 104 primos de faed:
    bits_par_1 = "".join("1" if (ord(c) - ord("a")) % 2 == 1 else "0" for c in faed_p104)
    bits_par_0 = "".join("0" if (ord(c) - ord("a")) % 2 == 1 else "1" for c in faed_p104)
    # Y si < 'e' (a..d -> 0, f..i -> 1, con 'e' zeroed out / DEL):
    faed_no_e = "".join(c for c in s_faed if c != "e")
    dbbi_no_e = "".join(c for c in s_dbbi if c != "e")
    dbbi_no_b = "".join(c for c in s_dbbi if c != "b")  # 'b' aparece 27 veces en dbbi (91 - 27 = 64 chars!)
    print(f"[INFO] len(dbbi_p24)={len(dbbi_p24)}, len(faed_p104)={len(faed_p104)}, len(dbbi sin 'b')={len(dbbi_no_b)}")

    candados = cargar_4_candados(BASE_DIR)

    # Lista compacta y de alta precisión de candidatos del autor
    base_tokens = [
        # Delta exacto del guion del Arquitecto (The Matrix Reloaded vs architect_full_monologue.txt)
        "ciaobellao",
        "ciaobella",
        "goodluckneverthelessireallyhopeyouretheoneciaobellao",
        "theproblemischoice",
        "sheisgoingtodieandthereisnothingyoucandotostopit",
        "butwealreadyknowwhatyouregoingtododontwe",
        "alreadyicanseethechainreaction",
        "you",
        "theyou",
        "sourcecodes",
        "thesourcecodes",
        "hopefully",
        "thecodeyouhopefullycarry",
        "primebasics",
        "theprimebasics",
        "twentythreecipherssixteenencryptionsandorsevenintertwinedpasswords",
        "actualprivatekey",
        "theactualprivatekey",
        "willpower",
        "willtolive",
        "entirenessofyourselfself",
        "yourselfself",
        "yousourcecodeshopefullyprimebasicsciphersencryptionsintertwinedpasswordsactualprivatekeywillpowerwilltoliveentirenessofyourselfself",
        "yousourcecodeshopefullyprimebasicsactualprivatekeywillpowerwilltoliveyourselfself",
        "letterj",
        "theletterj",
        "goldenshinymassiveguidelines",
        "halfandbetterhalf",
        "betterhalf",
        "thebetterhalf",
        # Fase 0 LSBs (unverified__11110.md) + Theory of Everything (#8354)
        "111101110011110110010010",
        "f73d92",
        "0xf73d92",
        "16203154",
        "11110111100100",
        "0101111110",
        "11110",
        "30",
        "101010",
        "42",
        "23",
        "thetheoryofeverything",
        "theoryofeverything",
        "carrey",
        "jimcarrey",
        "thenumber23",
        "jamesgates",
        "sylvesterjamesgates",
        "jimgates",
        "adinkra",
        "adinkras",
        "supersymmetry",
        "errorcorrectingcodes",
        "simulacraandsimulation",
        "overlord",
        "zergoverlord",
        "floatingzerghouse",
        "operationoverlord",
        "eisenhower",
        # First hint / last command + Soup DEL/prime slices
        "theseedisplanted",
        "/theseedisplanted",
        "followthewhiterabbit",
        "knockknock",
        "gsmgmeganigma5btc",
        "theflowerblossomsthroughwhatseemstobeaconcretesurface",
        "rememberallimofferingisthetruthnothingmore",
        "causality",
        "warnings",
        "thewarning",
        "canyoudigit",
        "friend",
        "closefriends",
        "howithink",
        "ourfirsthintisyourlastcommand",
        "thispassword",
        "anstoo",
        s_dbbi,
        s_faed,
        dbbi_p24,
        dbbi_np67,
        faed_p104,
        faed_np466,
        dbbi_p24 + faed_p104,
        faed_no_e,
        dbbi_no_e,
        dbbi_no_b,
        bits_par_1,
        bits_par_0,
    ]

    candidates = set(base_tokens)

    # Recetas estructuradas de la sopa SalPhaseIon:
    # [matrixsumlist] + [enter] + [lastwordsbeforearchichoice] + [thispassword / first_hint / toe]
    m_list = ["6509", "43251", "1317313", "589", "2357", "matrixsumlist"]
    a_list = [
        "ciaobellao",
        "goodluckneverthelessireallyhopeyouretheoneciaobellao",
        "theproblemischoice",
        "sheisgoingtodieandthereisnothingyoucandotostopit",
        "yourselfself",
        "primebasics",
        "sourcecodes",
        "halfandbetterhalf",
        "betterhalf",
    ]
    tail_list = [
        "",
        "thispassword",
        "ourfirsthintisyourlastcommand",
        "111101110011110110010010",
        "f73d92",
        "16203154",
        "11110",
        "30",
        "42",
        "23",
        "overlord",
        "adinkra",
        "jamesgates",
        "jimgates",
        "simulacraandsimulation",
        "thetheoryofeverything",
        "theseedisplanted",
        "followthewhiterabbit",
        "knockknock",
        "causality",
        "warnings",
        "thewarning",
        "canyoudigit",
        "friend",
        "anstoo",
        dbbi_p24,
        faed_p104,
        dbbi_no_b,
    ]

    for m in m_list:
        for a in a_list:
            for sep in ["", "\n", "enter"]:
                for t in tail_list:
                    cand = f"{m}{sep}{a}{sep}{t}" if t else f"{m}{sep}{a}"
                    candidates.add(cand)
                    if t:
                        # Variante donde shabef (sha256) se aplica a "our first hint is your last command" antes de concatenar
                        th = hashlib.sha256(t.encode()).hexdigest()
                        candidates.add(f"{m}{sep}{a}{sep}{th}")

    candidates = sorted(c for c in candidates if c)
    print(f"[INFO] Evaluando {len(candidates)} candidatos deterministas de psicología del autor...")

    hits_aes = []
    hits_secp = []

    for cand in candidates:
        b_cand = cand.encode("utf-8")
        h1_raw = hashlib.sha256(b_cand).digest()
        h1_hex_lo = h1_raw.hex().encode("ascii")
        h2_from_hex = hashlib.sha256(h1_hex_lo).digest()
        h2_from_raw = hashlib.sha256(h1_raw).digest()

        # 1. Verificación SECP256K1 directa (shabef / shabef anstoo)
        for mode_name, k32 in [
            ("sha256_raw", h1_raw),
            ("sha256_of_hex", h2_from_hex),
            ("sha256_of_raw", h2_from_raw),
        ]:
            ok, wallet = check_secp256k1_privkey(k32)
            if ok:
                hits_secp.append((cand, mode_name, wallet))
                print(f"[!!!] SECP256K1 HIT: {cand} ({mode_name}) -> {wallet}")

        # 2. Verificación AES-256-CBC contra los 4 candados (raw y sha256_hex_lo)
        for ct_name, ct_bytes in candados.items():
            for pw_mode, pw_bytes in [("raw", b_cand), ("sha256_hex", h1_hex_lo)]:
                res = evaluar_candidato_aes(ct_bytes, pw_bytes, md="sha256")
                if res and res.get("accepted"):
                    hits_aes.append((ct_name, cand, pw_mode, res.get("tipo")))
                    print(f"[!!!] AES HIT: {ct_name} | {cand} ({pw_mode}) -> {res.get('tipo')}")

    # 3. Verificación de dbbi_no_b (64 chars -> mapeado a 32 bytes / 256 bits) como escalar secp256k1
    if len(dbbi_no_b) == 64:
        # Mapeo A: (ord(c) - ord('a')) mod 16 como nibble hex
        hex_nibbles = "".join(f"{(ord(c) - ord('a')) % 16:x}" for c in dbbi_no_b)
        ok, w = check_secp256k1_privkey(bytes.fromhex(hex_nibbles))
        if ok:
            hits_secp.append(("dbbi_no_b_nibbles", "raw32", w))

    print(f"[RESUMEN EXP 730] Candidatos: {len(candidates)} | Hits AES: {len(hits_aes)} | Hits SECP256K1: {len(hits_secp)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
