"""Independent concrete width-set control; no model imports and no native run."""
import json
from bounds import prim,dom,nat,width

def bits(x):return len(bin(x)[2:])
def concrete(op,x,y):
 a,b=bits(x),bits(y);m=max(a,b);p=bits(2*(a+b+2))
 if op=='add':return a+b+(m+1)+4*p+2*(m+1),bits(x+y),1,bits(x+y)
 if op=='sub':return a+b+a+4*p+2*(m+1),bits(x-y if x>=y else 0),1,bits(max(x-y,0))
 return a+b+3+4*p+1+(2*m if a==b else 0),2,1,1

def main():
 groups={a:[x for x in range(256) if bits(x)==a] for a in range(1,9)};rows=[];checks=0;violations=[]
 for a,A in groups.items():
  for b,B in groups.items():
   for op in ('add','sub','compare'):
    D=prim(op,dom(nat(min(A),max(A))),dom(nat(min(B),max(B))));L,U=D[1];wlo,whi=width(D[0]);S=set()
    for x in A:
     for y in B:
      z=concrete(op,x,y);checks+=1;S.add(z[3])
      if not all(lo<=v<=hi for lo,v,hi in zip(L,z,U)) or not wlo<=z[3]<=whi:violations.append((op,x,y,z,L,U,wlo,whi))
    if op=='add':expected={a+1} if a==b and a>=2 else {max(a,b),max(a,b)+1}
    elif op=='sub':expected={1} if a<b else set(range(1,max(1,a-1)+1)) if a==b else set(range(1,a+1)) if a==b+1 else {a-1,a}
    else:expected={1}
    rows.append({'op':op,'a':a,'b':b,'concrete_widths':sorted(S),'E3_expected':sorted(expected),'exact_set_match':S==expected,'abstract_width':[wlo,whi],'abstract_paid':D[1]})
 print(json.dumps({'checks':checks,'violations':violations,'width_sets_match':sum(r['exact_set_match'] for r in rows),'rows':rows},indent=2))
if __name__=='__main__':main()
