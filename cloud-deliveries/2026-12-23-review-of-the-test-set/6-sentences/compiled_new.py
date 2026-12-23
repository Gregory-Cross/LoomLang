"""python3 -B compiled_new.py SET TREE BASE : the new documents through the compiled side (SET/run.py's own builder), compared with BASE/ref byte for byte."""
import json,sys,tempfile,concurrent.futures as cf
from pathlib import Path
sys.path.insert(0,sys.argv[1]); import run
sys.argv,base=sys.argv,sys.argv[3]
D=sorted((Path(__file__).resolve().parent/"new-documents").glob("*.json"))
with tempfile.TemporaryDirectory() as t:
    c=run.Compiled(sys.argv[2],t)
    def one(p):
        raw=p.read_bytes()[:-1]; got=c.answers(p.stem,raw); out=[]
        if not isinstance(got,dict): return p.stem,str(got)[:80]
        for o in run.OBSERVERS:
            w=run.ask_evaluator(str(Path(base)/"ref"),raw,o); g=got[o]
            out.append("same" if w[:2]==g[:2] and w[0]==0 else "both refuse: "+g[2][:110] if w[0]==g[0]==2 else "DIFFERENT "+(run.place(w[1],g[1])[:150] if g[1] and w[1] else str((w[0],g[0],g[2][-160:]))))
        return p.stem," / ".join(dict.fromkeys(out))
    with cf.ThreadPoolExecutor(4) as x:
        for r in x.map(one,D): print(*r)
