# -*- coding: utf-8 -*-
# Text verification script to check for Rule 33 violations

forbidden_patterns = [
    r'\bIA\b', r'\bAI\b', r'\bI\.A\.\b', r'\bA\.I\.\b',
    r'inteligencia\s+artificial', r'artificial\s+intelligence'
]

import re

def verify_text(text):
    violations = []
    for pat in forbidden_patterns:
        matches = re.findall(pat, text, re.IGNORECASE)
        if matches:
            violations.append((pat, matches))
    return violations

print("Verifier ready.")
