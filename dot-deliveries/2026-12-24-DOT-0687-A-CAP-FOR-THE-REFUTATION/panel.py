import json,hashlib,sys
from pathlib import Path
def bits(n):return max(1,n.bit_length())
def grant(F,S):
    m,s,h=len(F),len(S),sum(len(i) for c,i in S)
    v=max([abs(x) for c in F+[c for c,i in S] for x in c]+[0])
    M=max([x for c,i in S for x in i]+[0])
    B=max(2,v,bits(max(m+s+1,h+3,M)));p=bits(4*B+4)
    W=(m+1)*(38+25*B+20*p)+(h+s+1)*(68+54*B+48*p)+(s+1)*(40+17*B+12*p)+29+9*B+4*p
    C=(m+1)*(3*B+6)+(h+s+1)*(8*B+8)+(s+1)*(2*B+4)+B+2
    return dict(m=m,s=s,h=h,v=v,M=M,B=B,p=p,W=W,C=C)
root=Path(sys.argv[1]);out=root/'panel';out.mkdir()
F0=[[1,2],[-1,2],[1,-2],[-1,-2]]
rows=[]
def write(F,S,label,pred):
    g=grant(F,S);name=f'{len(rows):02}-{label}';d={'data':{'question':{'clauses':F},'evidence':{'steps':S}},'grant':{'W':g['W'],'C':g['C']}}
    f=out/(name+'.json');f.write_text(json.dumps(d,sort_keys=True)+'\n')
    rows.append(dict(name=name,pred=pred,offer_sha256=hashlib.sha256(f.read_bytes()).hexdigest(),**g))
write(F0,[[[2],[0,1]],[[],[4,2,3]]],'reader','1')
for j in range(1,11):
    # Unit chain contradiction in j variables (healthy mathematical certificates).
    F=[[1]]+[[-i,i+1] for i in range(1,j)]+[[-j]]
    write(F,[[[],list(range(len(F))) ]],'chain','1')
for j in range(1,9):
    # Four clauses on two differently named variables; same small proof.
    a,b=j,j+1
    F=[[a,b],[-a,b],[a,-b],[-a,-b]]
    write(F,[[[b],[0,1]],[[],[4,2,3]]],'square','1')
for j in range(1,7):
    # Genuine satisfiable mathematical questions with no claimed derivation.
    F=[[i] for i in range(1,j+1)]
    write(F,[],'no-derivation','⟨'+str(len(F))+'⟩')
for j in range(1,6):
    # The offered tautological consequence is true but the proof stops
    # without any empty clause, hence "not shown". No raw malformed starts.
    F=[[j],[-j,j+1]]
    write(F,[[[j+1],[0,1]]],'unfinished','⟨3⟩')
assert len(rows)==30
(root/'delivery/PANEL-FREEZE.json').write_text(json.dumps(rows,indent=2)+'\n')
