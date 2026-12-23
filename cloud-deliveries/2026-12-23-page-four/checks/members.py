"""members.py DRAFT_MEMBERS NEW_MEMBERS [PLANT] : same tables with the same members, conditions and forms? Prints every row whose cells differ."""
import sys,re
def tables(f):
    o={}; h=sub=''
    for l in open(f,encoding='utf8').read().split('## How some objects')[0].split('\n'):
        if l.startswith('#'): h,sub=l.strip('# '),''
        elif re.match(r'^\*\*[^*]+\*\*$',l): sub=l.strip('*')
        elif l.startswith('| `') : 
            c=[x.strip() for x in re.split(r'(?<!\\)\|',l)[1:-1]]; k=c[0]
            o.setdefault(h,[]).append((k,c[1:],sub))
    return o
A,B=tables(sys.argv[1]),tables(sys.argv[2])
if len(sys.argv)>3: h=[k for k in B if len(B[k])>3][int(sys.argv[3])]; del B[h][1]
bad=0; n=0
if list(A)!=list(B): print('headings differ',set(A)^set(B)); bad+=1
for h in A:
    a,b=A[h],B.get(h,[])
    if [x[0] for x in a]!=[x[0] for x in b]: print('MEMBERS DIFFER',h); bad+=1; continue
    for x,y in zip(a,b):
        n+=1
        if x[1]!=y[1]: print('cells:',h[:34],x[0],[ (p[:70],q[:90]) for p,q in zip(x[1],y[1]) if p!=q])
print(n,'rows compared,',bad,'tables with other members'); sys.exit(bad>0)
