"""How much of bring.py's allowance do wide inputs use? The largest share for each form. usage: fit.py REPO BUILD"""
import json,pathlib,random,subprocess,sys,tempfile
from concurrent.futures import ThreadPoolExecutor
R,L=[pathlib.Path(x).resolve() for x in sys.argv[1:3]];sys.path.insert(0,str(R/'examples'));import bring
r=random.Random(133)
def go(j):
    form,name,text,sol=j
    with tempfile.TemporaryDirectory() as t:
        t=pathlib.Path(t);(t/'p').write_text(text);(t/'s').write_text(json.dumps(sol));prog,made,_=bring.convert(form,t/'p',t/'s')
        g=dict(made['grant']);made['grant']={'W':10**7,'C':10**7};(t/'i').write_text(json.dumps(made))
        subprocess.run([sys.executable,R/'examples/run.py',prog,'--input',t/'i','--prepare','--records',t/'d'],check=True,capture_output=True)
        o=subprocess.run([sys.executable,R/'docs/start/stream-loop.py',L,next((t/'d').iterdir())],capture_output=True,text=True).stdout.split('\n')
        w,c=[int(x) for x in o[1].split() if x.isdigit()];n=[int(x) for x in o[2].split() if x.isdigit()]
        return form,name,o[0],w,c,w/g['W'],c/g['C'],n[0],n[1]
def sp(n,m,big,name,neg=False):
    # a line 1..n of cost big, then chords that never are cheaper; distances are right
    E=[(i,i+1,big) for i in range(1,n)]
    while len(E)<m:
        u,v=r.randint(1,n),r.randint(1,n);E.append((u,v,max(0,(v-u))*big+r.randint(0,big) if u!=v else big))
    d=[i*big for i in range(n)]
    if neg:E=[(u,v,w+0) for u,v,w in E]
    pairs={}
    for u,v,_ in E:pairs[u,v]=pairs.get((u,v),0)+1
    E=[e for i,e in enumerate(E) if i<n-1 or not(e[1]==e[0]+1)]
    return 'walk',name,f'p sp {n} {len(E)}\nn 1 s\nn {n} t\n'+''.join('a %d %d %d\n'%e for e in E),{'distance':d[-1],'from_start':d,'path':list(range(1,n+1))}
def eq(n,m,claim,name):
    x=[1]*n;rows=[[1]*n for _ in range(m)]
    if claim=='solution':y=[sum(a*b for a,b in zip(q,x))%2 for q in rows];d=x
    else:
        m|=1;rows=[[1]*n for _ in range(m-1)]+[[0]*n];y=[0]*(m-1)+[1];d=[1]*(m-1)+[1]
    return 'equations',name,f'p equations {n} {m}\n'+''.join(' '.join(map(str,q))+f' = {b}\n' for q,b in zip(rows,y)),{'claim':claim,'digits':d}
def net(n,extra,name,drop=0):
    C=[(j,j+1) for i in range(1,n) for j in range(i,0,-1)][drop:]+[(1,2),(n-1,n)]*extra
    return 'network',name,f'p network {n} {len(C)}\n'+''.join('pair %d %d\n'%c for c in C),{}
J=[sp(2,1,1,'2,1'),sp(4,6,3,'4,6'),sp(10,40,9,'10,40'),sp(10,40,10**9,'10,40 costs 10^9'),sp(10,40,10**60,'10,40 costs 10^60'),sp(40,40,5,'40,40 a line'),sp(30,200,99,'30,200'),sp(60,60,10**100,'60,60 10^100')]
if 'equations' in bring.FORMS:J+=[eq(1,1,'solution','1x1'),eq(4,4,'solution','4x4'),eq(16,16,'solution','16x16'),eq(48,48,'solution','48x48'),eq(100,10,'solution','100x10'),eq(5,100,'solution','5x100'),eq(1,2,'no solution','1x3 none'),eq(48,48,'no solution','48x49 none'),eq(4,200,'no solution','4x201 none'),eq(200,4,'no solution','200x5 none')]
if 'network' in bring.FORMS:J+=[net(1,0,'1'),net(2,0,'2'),net(3,0,'3'),net(4,0,'4'),net(4,30,'4, many'),net(6,0,'6'),net(8,0,'8'),net(8,0,'8, no',1),net(8,50,'8, many'),net(10,0,'10'),net(11,0,'11'),net(12,0,'12')]
with ThreadPoolExecutor(4) as p:
    for x in p.map(go,J):print('%s | %s | %s | W %d C %d | share W %.0f%% C %.0f%% | %d lines %d bytes'%(*x[:5],100*x[5],100*x[6],*x[7:]),flush=True)
