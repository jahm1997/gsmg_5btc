#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Esteganografía básica: buscar datos ocultos en las imágenes PNG/JPEG.
  - chunks PNG (tEXt/zTXt/iTXt con mensajes)
  - datos DESPUÉS del IEND (append)
  - strings ASCII en los bytes crudos
  - LSB de los píxeles (mínimo)
"""
import struct, zlib, re, os

base = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"

def scan_png(path):
    data = open(path, 'rb').read()
    print(f"\n===== {os.path.basename(path)} ({len(data)}B) =====")
    if not data.startswith(b'\x89PNG'):
        print("  (no PNG)"); return
    # recorrer chunks
    i = 8
    chunks = []
    while i < len(data):
        ln = struct.unpack('>I', data[i:i+4])[0]
        typ = data[i+4:i+8]
        body = data[i+8:i+8+ln]
        chunks.append((typ, body))
        if typ in (b'tEXt', b'zTXt', b'iTXt'):
            print(f"  [chunk {typ.decode()}] {body[:200]!r}")
        if typ == b'IEND':
            rest = data[i+12:]
            if len(rest) > 0:
                print(f"  *** DATOS TRAS IEND ({len(rest)}B): {rest[:120]!r}")
                # intentar strings
                for m in re.findall(rb'[\x20-\x7e]{4,}', rest):
                    print(f"      str: {m!r}")
            break
        i += 12 + ln
    # strings en todo el archivo (para chunks binarios / comentarios)
    strs = re.findall(rb'[\x20-\x7e]{6,}', data)
    interesting = [s for s in strs if any(k in s.lower() for k in (b'password', b'key', b'secret', b'half', b'better', b'sha', b'matrix', b'causa', b'women', b'enter'))]
    if interesting:
        print("  strings interesantes:", [s[:80] for s in interesting])

def scan_jpeg(path):
    data = open(path, 'rb').read()
    print(f"\n===== {os.path.basename(path)} ({len(data)}B) =====")
    # comentarios APP/exif y datos tras EOI (ff d9)
    eoi = data.rfind(b'\xff\xd9')
    if eoi != -1 and eoi + 2 < len(data):
        rest = data[eoi+2:]
        if len(rest) > 0:
            print(f"  *** DATOS TRAS EOI ({len(rest)}B): {rest[:120]!r}")
    strs = re.findall(rb'[\x20-\x7e]{6,}', data)
    interesting = [s for s in strs if any(k in s.lower() for k in (b'password', b'key', b'secret', b'half', b'better'))]
    if interesting:
        print("  strings interesantes:", [s[:80] for s in interesting])

files = [
    "gsmg_repo\\SalPhaselonCosmicDuality.png",
    "gsmg_repo\\phase2.png", "gsmg_repo\\phase3.png",
    "gsmg_repo\\puzzle.png", "gsmg_repo\\theseedisplanted.png",
    "gsmg_repo\\photo_2020-04-26_09-24-30.jpg",
    "img_12.png", "img_13.png", "img_3.png",
]
for f in files:
    p = os.path.join(base, f)
    if not os.path.exists(p):
        print(f"(no existe {f})"); continue
    if f.lower().endswith('.png'):
        scan_png(p)
    else:
        scan_jpeg(p)
