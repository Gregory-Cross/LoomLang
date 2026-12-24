import sys,glob,probe; from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
def f(c):
    j=c[:-2]+'.json'
    try: v,o=probe.probe(probe.load(sys.argv[1]),Path(j).read_bytes(),Path(c).read_bytes()); return c,v,o[0][:150]
    except Exception as e: return c,'ERR',repr(e)[:100]
if __name__=='__main__':
    with ProcessPoolExecutor(3) as p:
        for r in p.map(f,sorted(x for a in sys.argv[2:] for x in glob.glob(a+'/*.c'))): print(*r)
