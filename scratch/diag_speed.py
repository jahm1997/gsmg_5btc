import os, sys, time, math
from concurrent.futures import ProcessPoolExecutor

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"
sys.path.insert(0, BASE_DIR)
import gsmg_oracle as oracle

_WT = None
def _init():
    global _WT
    sys.path.insert(0, BASE_DIR)
    import gsmg_oracle as wo
    _WT = tuple(wo.cargar_4_candados(BASE_DIR).items())

def _work(chunk):
    import gsmg_oracle as wo
    ops = 0
    for pw in chunk:
        for _, ct in _WT:
            ops += 1
            wo.evaluar_candidato_aes(ct, pw, md="sha256")
    return ops

if __name__ == "__main__":
    print("cpu_count:", os.cpu_count(), flush=True)
    candados = oracle.cargar_4_candados(BASE_DIR)
    for k, v in candados.items():
        print(f"  {k}: {len(v)} bytes (body={len(v)-16})", flush=True)
    t0 = time.time()
    for i in range(200):
        pw = f"test_{i}".encode()
        for _, ct in candados.items():
            oracle.evaluar_candidato_aes(ct, pw, md="sha256")
    print(f"200 cands (800 ops) single-thread: {time.time()-t0:.3f}s", flush=True)

    items = [f"test_{i}".encode() for i in range(2000)]
    nw = min(16, os.cpu_count() or 4)
    chunks = [items[i:i+250] for i in range(0, len(items), 250)]
    t1 = time.time()
    tot = 0
    with ProcessPoolExecutor(max_workers=nw, initializer=_init) as ex:
        for o in ex.map(_work, chunks):
            tot += o
    print(f"2000 cands ({tot} ops) {nw} workers: {time.time()-t1:.3f}s", flush=True)
