"""Single questions on the real evaluator: conditions the page states, and conditions it leaves out.
usage: LOOM_EVAL=... python3 -B extra.py GALLERY_FOLDER E3_FOLDER"""
import os,pathlib,tempfile
import boxes as B, boxes2 as Z
g=B.g;T=pathlib.Path(tempfile.mkdtemp());bad=0
def go(what,want,n,q,e):
    global bad
    z=g.run(n,{'question':q,'evidence':e},os.environ['LOOM_EVAL'],T/'lock');bad+=want not in('?',z['status'])
    print('ok  ' if want in('?',z['status']) else 'MISS',what,'|',z['status'],z.get('price',''),flush=True)
Y,X='SHOWN','NOT_SHOWN'
G=[[1,1,1,1,0],[0,1,1,1,1]]   # both rows of weight 4, the sum of weight 2
go('strong q 4 t 0 d 4 for rows 11110, 01111 (false, sum has weight 2)',X,'code',{'n':5,'G':G,'d':4,'claim':'strong'},{'witness':[[1,0],G[0]],'lower':Z.strong(G,5,[],4,0)})
G1=[[1,1,1,1,0,0],[0,0,1,1,1,1]]
go('strong q 4 t 0 d 4 for rows 111100, 001111 (true)',Y,'code',{'n':6,'G':G1,'d':4,'claim':'strong'},{'witness':[[1,0],G1[0]],'lower':Z.strong(G1,6,[],4,0)})
G2=[[1,1,0,0],[0,1,1,1]]
go('strong q 2 t 0 d 2 for rows 1100, 0111 (true, but an odd row)',X,'code',{'n':4,'G':G2,'d':2,'claim':'strong'},{'witness':[[1,0],G2[0]],'lower':Z.strong(G2,4,[],2,0)})
for p,f in ((5,[2,0,1]),(7,[1,0,1]),(11,[1,0,1]),(13,[2,0,1])):
    go(f'mod {p}: {f} has no root mod {p}','?','polynomial',{'coefficients':f,'claim':'mod'},{'rows':[{'prime':p,'factors':[f]}]})
go('mod: degree 6, x^6+x+1 mod 2 (true)','?','polynomial',{'coefficients':[1,1,0,0,0,0,1],'claim':'mod'},{'rows':[{'prime':2,'factors':[[1,1,0,0,0,0,1]]}]})
go('mod: degree 7, x^7+x+1 mod 2 (true)','?','polynomial',{'coefficients':[1,1,0,0,0,0,0,1],'claim':'mod'},{'rows':[{'prime':2,'factors':[[1,1,0,0,0,0,0,1]]}]})
C3=[[(a+b)%3 for b in range(3)] for a in range(3)]
for gs in ([1],[1,2],[1,1],[0,1]):
    E=Z.ev(C3,gs);go(f'C3 with generators {gs}','?','groups',{'A':C3,'B':C3,'claim':'iso','method':'generators'},{'A':E,'B':E,'certificate':[0,1,2]})
go('C3 full, but with generators filled in','?','groups',{'A':C3,'B':C3,'claim':'iso','method':'full'},{'A':Z.ev(C3,[1]),'B':Z.ev(C3,[1]),'certificate':[0,1,2]})
go('code too-large at d 7 for a code of length 3 (true)',Y,'code',{'n':3,'G':[[1,1,1]],'d':7,'claim':'too-large'},{'witness':[[1],[1,1,1]],'lower':[]})
go('x^4+1 by shift 1, prime 2 (true)',Y,'polynomial',{'coefficients':[1,0,0,0,1],'claim':'eisenstein'},{'prime':2,'shift':1})
go('prime 5, two walks: 5 with g 2',Y,'prime',{'n':5,'claim':'prime'},{'proof':B.pr(5)})
L=[*([1]*0)]
go('pell d 5 least (9,4), evidence of reader A',Y,'pell',{'d':5,'claim':'plus','x':9,'y':4},{'a0':2,'period':[[2,1,4]]})
C6=[[(a+b)%6 for b in range(6)] for a in range(6)]
import itertools
P=list(itertools.permutations(range(3)));S3=[[P.index(tuple(p[q[i]] for i in range(3))) for q in P] for p in P]
a,b=[next(i for i in range(6) if Z.order(S3,i)==k) for k in (2,3)]
go('C6 and S3 differ, method generators (reader B met the cap with full)','?','groups',{'A':C6,'B':S3,'claim':'noniso','method':'generators'},{'A':Z.ev(C6,[1]),'B':Z.ev(S3,[a,b]),'certificate':[2,1,3]})
print('misses',bad)
