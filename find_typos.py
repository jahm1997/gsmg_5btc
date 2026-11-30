# -*- coding: utf-8 -*-
with open("puzzles/gsmg_5btc/architect_full_monologue.txt") as f:
    text = f.read()

words_to_check = [
    "waisting", "prices", "throphies", "fourty", "yourselfself",
    "thefunctionoftheyou", "youyou", "reinserting", "primebasics",
    "ciaobellao", "intertwined", "extinction"
]

for w in words_to_check:
    pos = text.find(w)
    if pos != -1:
        print(f"Found '{w}' at {pos}: ...{text[max(0, pos-20):pos+len(w)+20]}...")
    else:
        print(f"Not found: '{w}'")

