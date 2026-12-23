import sys,json,hashlib,threading,os
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
sys.setrecursionlimit(10**6); threading.stack_size(1<<29)
sys.path.insert(0,'/tmp/claude-0/mine')
import page_eval as p
D=Path('/tmp/claude-0/repo/compiler/m2/editions/E3/tests/documents')
def one(n):
    r=[]
    def f():
        for o in ('ordinary','linked-exact'):
            c,out,m=p.answer((D/n).read_bytes()[:-1],o); r.append([n[:-5],o,c,out,m])
    t=threading.Thread(target=f); t.start(); t.join(); return r
if __name__=='__main__':
    with ProcessPoolExecutor(4) as ex: rows=[x for r in ex.map(one,sorted(os.listdir(D)),chunksize=8) for x in r]
    open('mine.jsonl','w').write(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in rows))
