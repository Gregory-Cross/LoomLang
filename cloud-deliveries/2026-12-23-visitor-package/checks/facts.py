"""The sentences of shelf pages 08 to 13 on what a certificate must hold: one good certificate per sentence, and spoilt ones."""
import json,subprocess,sys,itertools
from concurrent.futures import ThreadPoolExecutor
def go(n,q,e):
    import tempfile
    with tempfile.NamedTemporaryFile('w',suffix='.json') as f:
        json.dump({'data':{'question':q,'evidence':e},'grant':{'W':10000000,'C':10000000}},f);f.flush()
        o=subprocess.run([sys.executable,'-B','examples/run.py',n,'--input',f.name],capture_output=True,text=True)
    o=(o.stdout+o.stderr).strip();return 'shown' if o.endswith('| shown') else 'not shown' if o.endswith('| not shown') else o
leaf={'leaf':True};two=lambda t:{'q':2,'k':1,'t':t,'proof':leaf}
three=lambda t:{'q':3,'k':1,'t':t,'proof':{'g':2,'factors':[two(1)]}}
P='08-prime-proof-tree';r2={'q':2,'k':2,'t':6,'proof':leaf}
def p13(*rows):return (P,{'n':13,'claim':'prime'},{'proof':{'g':2,'factors':list(rows)}})
W='09-shortest-walk'
def w(edges,n,d,Pp,path,S=None,T=None):return (W,{'n':n,'s':1,'t':n,'edges':edges,'claim':'distance','distance':d},{'S':S or [1]*n,'T':T or [1]*n,'P':Pp,'path':path})
E3=[[1,3,5],[1,2,2],[2,3,-1]]
L='10-pell-least-solution';R=[[3,4,1],[1,3,1],[2,3,1],[1,4,1],[3,1,6]]
def pell(x,y,rows,claim='plus'):return (L,{'d':13,'claim':claim,'x':x,'y':y},{'a0':3,'period':rows})
G='11-planar-triangle'
def graph(n,edges,rot,rootval=None,flip=False,forest=None):
    m=len(edges);succ={};pt={};pl={}
    for v,r in enumerate(rot):
        for i,d in enumerate(r):succ[d]=r[(i+1)%len(r)];pt[d]=v;pl[d]=i
    faces=[];where={}
    for d in range(2*m):
        if d in where:continue
        f=[];x=d
        while x not in where:where[x]=(len(faces),len(f));f.append(x);x=succ[x^1]
        faces.append(f)
    darts=[[pt[d],pl[d],*where[d],d^1] for d in range(2*m)]
    if forest is None:
        forest=[[0,0,m if rootval is None else rootval]]+[None]*(n-1)
        ch=True
        while ch:
            ch=False
            for e,(a,b) in enumerate(edges):
                for u,v in((a,b),(b,a)):
                    if forest[u] and not forest[v]:forest[v]=[0,forest[u][1]+1,e];ch=True
    if flip:rot=[r[::-1] for r in rot]
    return (G,{'n':n,'edges':edges,'claim':'planar'},{'rotations':rot,'darts':darts,'faces':faces,'forest':forest})
K=[[0,1],[0,2],[0,3],[1,2],[2,3],[3,1]]   # 0 in the middle of the triangle 1,2,3
KR=[[0,2,4],[1,11,6],[3,7,8],[5,9,10]]
def genus(rots):return len(graph(4,K,rots)[2]['faces'])
KR=next([list(x) for x in c] for c in itertools.product(*[(r,[r[0],r[2],r[1]]) for r in KR]) if genus(c)==4)
Y='12-irreducible-polynomial'
def eis(c,p,s):return (Y,{'coefficients':c,'claim':'eisenstein'},{'prime':p,'shift':s})
def mod(c,*rows):return (Y,{'coefficients':c,'claim':'mod'},{'rows':[{'prime':p,'factors':f} for p,f in rows]})
C='13-code-distance'
def code(G_,d,wit,low):return (C,{'n':len(G_[0]),'G':G_,'d':d,'claim':'plain'},{'witness':wit,'lower':low})
T=[('08 13 is prime, rows 2, 3',p13(r2,three(4)),1),('08 rows in falling order',p13(three(4),r2),0),('08 a factor left out',p13(r2),0),('08 k wrong',p13(dict(r2,k=1),three(4)),0),
('09 three points, negative cost',w(E3,3,1,[0,2,1],[2,3]),1),('09 P not 0 at s',w(E3,3,1,[1,3,2],[2,3]),0),('09 path as points',w(E3,3,1,[0,2,1],[1,2,3]),0),('09 dearer path',w(E3,3,5,[0,2,5],[1]),0),
('09 edge outside S and T is free',w([[1,2,2],[3,4,-9],[2,4,0]],4,2,[0,2,0,2],[1,3],[1,1,0,1],[1,1,1,1]),1),
('10 d=13',pell(649,180,R),1),('10 q and m swapped',pell(649,180,[[q,m,a] for m,q,a in R]),0),('10 period twice',pell(649,180,R+R),0),('10 second solution',pell(842401,233640,R),0),
('11 K4',graph(4,K,KR),1),('11 K4 root 4',graph(4,K,KR,4),0),('11 K4 rotations turned',graph(4,K,KR,flip=True),0),
('11 two parts, an outer face each',graph(4,[[0,1],[2,3]],[[0],[1],[2],[3]],forest=[[0,0,2],[0,1,0],[2,0,2],[2,1,1]]),1),
('12 shift 1',eis([1,1,1],3,1),1),('12 shift 0 there',eis([1,1,1],3,0),0),('12 shift 2 = -1 mod 3',eis([1,1,1],3,2),0),('12 one prime',mod([1,1,1],(2,[[1,1,1]])),1),('12 x^2-1 unsplit',mod([1,0,1],(2,[[1,0,1]])),0),('12 only prime 3 for G',mod([1,0,-7,3,1],(3,[[1,0,1],[1,0,1]])),0),
('13 two rows',code([[1,1,0],[0,1,1]],2,[[1,0],[1,1,0]],[[0,0,0],[1,1,0],[0,1,1],[1,0,1]]),1),('13 other order',code([[1,1,0],[0,1,1]],2,[[1,0],[1,1,0]],[[0,0,0],[0,1,1],[1,1,0],[1,0,1]]),0),
('13 equal rows, repeats',code([[1,1],[1,1]],2,[[1,0],[1,1]],[[0,0],[1,1],[1,1],[0,0]]),1)]
bad=0
with ThreadPoolExecutor(1) as ex:
    for (n,a,w_),r in zip(T,ex.map(lambda t:go(*t[1]),T)):
        ok=r==('shown' if w_ else 'not shown');bad+=not ok;print('ok ' if ok else 'NOT',n,'->',r[:120])
print(len(T),'cases,',bad,'not as said');sys.exit(bad>0)
