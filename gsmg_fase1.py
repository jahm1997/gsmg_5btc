"""
GSMG.IO 5 BTC Puzzle - Fase 1
Extrae los bits de la cuadrícula 14x14 del conejo y los decodifica a ASCII.

Mapeo:  negro / azul  -> 1
        blanco / amarillo -> 0

Uso:
    python gsmg_fase1.py imagen.png [--orden espiral|filas] [--debug]
"""
import argparse
import sys

import numpy as np
from PIL import Image

N = 14  # tamaño de la cuadrícula

# Paleta de referencia (RGB) y bit asociado
PALETA = {
    "negro":    ((0, 0, 0), 1),
    "azul":     ((74, 80, 198), 1),
    "blanco":   ((255, 255, 255), 0),
    "amarillo": ((248, 238, 80), 0),
}


def recortar_cuadricula(img: np.ndarray) -> np.ndarray:
    """Elimina bordes que no pertenecen a la cuadrícula (p. ej. la franja roja inferior)."""
    r, g, b = img[..., 0].astype(int), img[..., 1].astype(int), img[..., 2].astype(int)
    rojo = (r > 150) & (g < 90) & (b < 90)
    filas_rojas = np.where(rojo.mean(axis=1) > 0.5)[0]
    if filas_rojas.size:
        img = img[: filas_rojas.min()]
    return img


def clasificar(pixeles: np.ndarray) -> tuple[str, int]:
    """Clasifica una celda por mayoría de color más cercano en la paleta."""
    nombres = list(PALETA)
    refs = np.array([PALETA[n][0] for n in nombres], dtype=float)
    p = pixeles.reshape(-1, 3).astype(float)
    dist = ((p[:, None, :] - refs[None, :, :]) ** 2).sum(axis=2)
    votos = np.bincount(dist.argmin(axis=1), minlength=len(nombres))
    nombre = nombres[int(votos.argmax())]
    return nombre, PALETA[nombre][1]


def leer_matriz(ruta: str) -> tuple[np.ndarray, list[list[str]]]:
    img = np.array(Image.open(ruta).convert("RGB"))
    img = recortar_cuadricula(img)
    h, w = img.shape[:2]
    ch, cw = h / N, w / N
    bits = np.zeros((N, N), dtype=int)
    colores = [[""] * N for _ in range(N)]
    for i in range(N):
        for j in range(N):
            # muestrear el 60% central de la celda para evitar bordes/antialiasing
            y0, y1 = int((i + 0.2) * ch), int((i + 0.8) * ch)
            x0, x1 = int((j + 0.2) * cw), int((j + 0.8) * cw)
            colores[i][j], bits[i, j] = clasificar(img[y0:y1, x0:x1])
    return bits, colores


def orden_filas(m: np.ndarray) -> list[int]:
    """Izquierda->derecha, arriba->abajo."""
    return m.flatten().tolist()


def orden_espiral(m: np.ndarray) -> list[int]:
    """Espiral antihoraria desde la esquina superior izquierda, hacia el centro
    (bajar por la columna izquierda, derecha por la fila inferior, subir, izquierda...)."""
    out = []
    top, bottom, left, right = 0, N - 1, 0, N - 1
    while top <= bottom and left <= right:
        for i in range(top, bottom + 1):            # baja
            out.append(m[i, left])
        left += 1
        for j in range(left, right + 1):            # derecha
            out.append(m[bottom, j])
        bottom -= 1
        if left <= right:
            for i in range(bottom, top - 1, -1):    # sube
                out.append(m[i, right])
            right -= 1
        if top <= bottom:
            for j in range(right, left - 1, -1):    # izquierda
                out.append(m[top, j])
            top += 1
    return [int(b) for b in out]


def bits_a_texto(bits: list[int]) -> str:
    n = len(bits) // 8 * 8  # descartar el relleno final (196 -> 192)
    datos = bytes(int("".join(map(str, bits[k:k + 8])), 2) for k in range(0, n, 8))
    return datos.decode("utf-8", errors="replace")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("imagen")
    ap.add_argument("--orden", choices=["espiral", "filas"], default="espiral")
    ap.add_argument("--debug", action="store_true")
    a = ap.parse_args()

    matriz, colores = leer_matriz(a.imagen)
    if a.debug:
        sigla = {"negro": "N", "azul": "A", "blanco": ".", "amarillo": "Y"}
        print("Matriz detectada:")
        for fila in colores:
            print("  " + " ".join(sigla[c] for c in fila))
        print()

    bits = orden_espiral(matriz) if a.orden == "espiral" else orden_filas(matriz)
    flujo = "".join(map(str, bits))
    print(f"Bits ({len(bits)}):")
    print("  " + " ".join(flujo[k:k + 8] for k in range(0, len(flujo), 8)))
    print(f"\nTexto ({a.orden}): {bits_a_texto(bits)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

