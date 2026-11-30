#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Experimento 123: metadatos de todas las imagenes.
 - chunks PNG (tEXt, zTXt, iTXt, tIME, pHYs, eXIf, y desconocidos)
 - EXIF completo del JPG
 - comentarios de JPEG
"""
import os, glob, struct, zlib

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"
repo=os.path.join(BASE_DIR,"gsmg_repo")

def png_chunks(path):
    out=[]
    with open(path,"rb") as f:
        sig=f.read(8)
        if sig!=b"\x89PNG\r\n\x1a\n": return None
        while True:
            hdr=f.read(8)
            if len(hdr)<8: break
            ln,typ=struct.unpack(">I4s",hdr)
            data=f.read(ln)
            crc=f.read(4)
            out.append((typ.decode('latin1'),ln,data))
            if typ==b"IEND": break
    return out

for path in sorted(glob.glob(os.path.join(repo,"*.png"))):
    name=os.path.basename(path)
    ch=png_chunks(path)
    print(f"\n=== {name} ===")
    if ch is None:
        print("  no es PNG valido"); continue
    for typ,ln,data in ch:
        if typ in ("IHDR","IDAT","IEND","PLTE"):
            print(f"  [{typ}] {ln} bytes")
            continue
        print(f"  [{typ}] {ln} bytes  <<< REVISAR")
        try:
            if typ=="tEXt":
                k,v=data.split(b"\x00",1)
                print(f"      {k.decode('latin1')} = {v.decode('latin1')}")
            elif typ=="zTXt":
                k,v=data.split(b"\x00",1)
                txt=zlib.decompress(v[1:])
                print(f"      {k.decode('latin1')} = {txt.decode('latin1')}")
            elif typ=="iTXt":
                parts=data.split(b"\x00",2)
                print(f"      {parts[0].decode('latin1')}")
                rest=data[len(parts[0])+3:]
                if rest: print(f"      {rest.decode('utf-8','replace')}")
            elif typ=="tIME":
                y,mo,d,h,mi,s=struct.unpack(">HBBBBB",data)
                print(f"      fecha = {y}-{mo:02d}-{d:02d} {h:02d}:{mi:02d}:{s:02d}")
            elif typ=="pHYs":
                x,y,u=struct.unpack(">IIB",data)
                print(f"      {x}x{y} unidad={u}")
            elif typ=="eXIf":
                print(f"      EXIF embebido {ln} bytes")
            else:
                print(f"      raw: {data[:120]!r}")
        except Exception as e:
            print(f"      (error leyendo: {e})")

# EXIF del jpg
jpg=os.path.join(repo,"photo_2020-04-26_09-24-30.jpg")
print(f"\n=== {os.path.basename(jpg)} EXIF ===")
try:
    from PIL import Image
    from PIL.ExifTags import TAGS
    im=Image.open(jpg)
    ex=im.getexif()
    if not ex:
        print("  sin EXIF")
    for tag,v in ex.items():
        print(f"  {TAGS.get(tag,tag)} = {v}")
    try:
        ifd=ex.get_ifd(0x8769)
        for tag,v in ifd.items():
            print(f"  [EXIF] {TAGS.get(tag,tag)} = {v}")
    except Exception as e:
        print(f"  (ifd: {e})")
    # comentario JPEG
    info=im.info
    for k,v in info.items():
        print(f"  [info] {k} = {v!r}")
except Exception as e:
    print("  error:",e)
