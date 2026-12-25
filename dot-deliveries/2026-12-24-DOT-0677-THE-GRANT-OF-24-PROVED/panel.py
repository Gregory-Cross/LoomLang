from pathlib import Path
from fractions import Fraction
import hashlib,json,sys
from measure24 import Program,adapt
p=Path(__file__).resolve().parent
D=p/'panel'
D.mkdir()
P=Program(p/'examples/program.json')
rows=[]
def write(name,mode,q,e,expected):
    data=dict(question=q,evidence=e)
    inp=adapt(data)
    bound=P.allowance(inp)
    grant=bound['grant']
    offer={'data':data,'grant':{'W':grant[0],'C':grant[1]}}
    f=D/(name+'.json')
    f.write_text(json.dumps(offer,sort_keys=True)+'\n')
    rows.append(dict(name=name,mode=mode,expected=expected,grant=grant,m=bound['m'],n=bound['n'],b=bound['b'],arity=bound['arity'],H=bound['H'],sha256=hashlib.sha256(f.read_bytes()).hexdigest()))
for j in range(1,4):
    x=json.loads((p/'examples'/f'input-{j}.json').read_bytes())['data']
    write(f'{len(rows):02}-shelf{j}',x['question']['claim'],x['question'],x['evidence'],['system',3-j])
# 12 more solution: variable sizes with signed points, strict and equality.
for t in range(12):
    n=1+t%5; m=1+(t*3)%7
    point=[i - t%3 for i in range(n)]
    rel=['<=','<','=','>=','>']
    a=[]
    for j in range(m):
        coeff=[(j+2*i+t)%5-2 for i in range(n)]
        val=sum(x*y for x,y in zip(coeff,point))
        sg=rel[(t+j)%5]
        rhs=val+int(sg=='<')-int(sg=='>')
        a.append([coeff,sg,rhs])
    wrong=(t%6==5)
    if wrong: a[0]=[[0]*n,'<',0]
    write(f'{len(rows):02}-solution','solution',dict(claim='solution',unknowns=n,rows=a),dict(point=point),['truth',0] if wrong else ['system',0])
# 12 no-solution: paired contradictions on one coordinate; add unrelated rows.
for t in range(12):
    n=1+t%5;m=2+t%4
    c=[int(j==t%n) for j in range(n)]
    b=t%3-1
    r=[[c,'<=',b],[c,'>',b]]
    r.extend([[[0]*n,'<=',j] for j in range(m-2)])
    mult=[1,-1]+[0]*(m-2)
    wrong=(t%6==4)
    if wrong: mult=[0]*m
    write(f'{len(rows):02}-none','no solution',dict(claim='no solution',unknowns=n,rows=r),dict(multipliers=mult),['truth',0] if wrong else ['system',1])
# 13 optimum: independent lower or upper bounds, target reached exactly.
for t in range(13):
    n=1+t%5;m=n+(t%3)
    least=t%2==1
    sign='>=' if least else '<='
    point=[j+t%3-1 for j in range(n)]
    coeff=[1+(i+t)%3 for i in range(n)]
    r=[[[int(j==i) for j in range(n)],sign,point[i]] for i in range(n)]
    r.extend([[[0]*n,'<=',j] for j in range(m-n)])
    y=coeff+[0]*(m-n)
    optimum=sum(a*b for a,b in zip(point,coeff))
    mode='smallest' if least else 'largest'
    wrong=(t%7==6)
    if wrong: optimum += 1
    write(f'{len(rows):02}-best',mode,dict(claim=mode,unknowns=n,rows=r,of=coeff,value=optimum),dict(point=point,multipliers=y),['truth',0] if wrong else ['system',2])
assert len(rows)==40
(p/'delivery/PANEL-FREEZE.json').write_text(json.dumps(rows,indent=2)+'\n')
