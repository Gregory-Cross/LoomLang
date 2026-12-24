"""What delivery B's largest inputs need, right and wrong, and how they end under its allowance of 10^15.
usage: need.py B_FOLDER REPO BUILD"""
import json,pathlib,subprocess,sys,time
from concurrent.futures import ThreadPoolExecutor
B,R,L=[pathlib.Path(x).resolve() for x in sys.argv[1:4]];sys.path.insert(0,str(B));import convert,tempfile
def go(name,k,text,sol):
    with tempfile.TemporaryDirectory() as t:
        t=pathlib.Path(t);(t/'p').write_text(text);(t/'s').write_text(json.dumps(sol));(t/'o').write_text(json.dumps(convert.start(k,convert.parse(k,t/'p',t/'s'))))
        c=time.time();p=subprocess.run([sys.executable,R/'docs/start/stream-loop.py',L,t/'o'],capture_output=True,text=True)
        return f"{name} | {' | '.join((p.stdout+p.stderr).strip().splitlines())} | {time.time()-c:.1f} s"
n=32;half=[(i,j) for i in range(1,33) for j in range(1,9)]
def match(E,m,l,r):return 'matching',f'p bipartite 32 32 {len(E)}\n'+''.join('e %d %d\n'%e for e in E),dict(mates=m,left=l,right=r)
def flow(c,f,cut,v):
    # 8 layers of 4 places between source and sink would exceed 32: a chain with parallel arcs instead, 8 arcs a link
    A=[(i,i+1) for i in range(1,32) for _ in range(8)]
    return 'flow',f'p max 32 {len(A)}\nn 1 s\nn 32 t\n'+''.join(f'a {i} {j} {c}\n' for i,j in A),dict(flows=[f]*len(A),cut=cut,value=v)
def net(n,extra=0,drop=0):
    C=[(j,j+1) for i in range(1,n) for j in range(i,0,-1)][drop:]+[(1,2)]*extra
    return 'sorting',f'p comparators {n} {len(C)}\n'+''.join('c %d %d\n'%c for c in C),{}
J=[('matching 32+32, 256 edges, right',)+match(half,list(range(1,9))+[0]*24,[],list(range(1,9))),
('matching 32+32, 256 edges, cover too large',)+match(half,list(range(1,9))+[0]*24,[1],list(range(1,9))),
('flow 32 places, 248 arcs, right',)+flow(125000,125000,[1],10**6),
('flow 32 places, 248 arcs, wrong value',)+flow(125000,125000,[1],10**6-1),
('flow 32 places, 248 arcs, cut with a wrong place',)+flow(125000,125000,[1,3],10**6),
('sorting 10 wires, 45 comparators, right',)+net(10),
('sorting 10 wires, 256 comparators, right',)+net(10,211),
('sorting 10 wires, first comparator missing',)+net(10,0,1)]
with ThreadPoolExecutor(3) as p:
    for x in p.map(lambda j:go(*j),J):print(x,flush=True)
