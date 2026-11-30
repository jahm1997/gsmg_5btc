# -*- coding: utf-8 -*-
"""
Resolución de la ecuación # X 2 S H 4 Y 0 Q B 15 #
Valores:
S = 32
H = -42 o 42
Q = 82
B = 26 o -16 o 16 o 25
"""

S = 32
H_vals = [-42, 42]
Q = 82
B_vals = [26, -16, 16, 25]

# Evaluaciones
print("=== Interpretaciones de la Ecuación ===")
for H in H_vals:
    for B in B_vals:
        # Interpretación 1: Polinomio o suma
        # X * 2 + S + H * 4 + Y * 0 + Q + B * 15 = 0
        # 2X + S + 4H + Q + 15B = 0  (Y*0 anula Y!)
        lhs = S + 4 * H + Q + 15 * B
        X_sol = -lhs / 2.0
        print(f"H={H}, B={B} -> 2X + {lhs} = 0 -> X = {X_sol}")

        # Interpretación 2: X = ... Y = ...
        # X 2 S H 4 | Y 0 Q B 15
        # Lado izquierdo (X): 2 * S * H * 4 = 8 * S * H
        # Lado derecho (Y): 0 * Q * B * 15 = 0? O Y = 0?
        val_left = 2 * S + H * 4
        val_right = Q + B * 15
        print(f"  Left (2*S + 4*H): {val_left} | Right (Q + 15*B): {val_right} | Diff: {val_right - val_left}")

