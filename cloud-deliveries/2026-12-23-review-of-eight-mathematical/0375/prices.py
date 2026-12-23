"""Usage: LOOM_EVAL=evaluator python3 prices.py AUTHOR_FOLDER [plant]   (e3.py is looked for in ../tools or E3_DIR)
Every pair in the tables of ANSWERS.md is read from the page, computed by my own hand formula (from the sheet's
price table, widths only), by e3.py and by the reference evaluator. `plant` adds 1 to one hand price."""
import json,os,re,sys,pathlib
sys.path.insert(0,os.environ.get('E3_DIR') or str(pathlib.Path(__file__).resolve().parents[1]/'tools'))
import e3
A=pathlib.Path(sys.argv[1]); plant=len(sys.argv)>2
B=lambda n:n.bit_length() or 1
def T(*xs): return (sum(x[0] for x in xs),sum(x[1] for x in xs))
P=lambda a,b:4*B(2*(a+b+2))
def add(x,y): a,b=B(x),B(y); return a+b+3*max(a,b)+3+P(a,b)+plant,B(x+y)
def sub(x,y): a,b=B(x),B(y); return 2*a+b+2*max(a,b)+2+P(a,b),B(max(x-y,0))
def cmp(x,y): a,b=B(x),B(y); return a+b+4+P(a,b)+(2*a if a==b else 0),2
def S(n):   # one paid body of sum
    r=T((3,0),cmp(0,0)); s=0
    for k in range(1,n+1): r=T((6,0),cmp(k,0),sub(k,1),r,add(k,s)); s+=k
    return r
def Wk(t):
    j=len(t); L=(1+B(j),B(j)); r=T((3,0),L,cmp(j,j)); s=0
    for i in range(j-1,-1,-1): r=T((8,0),L,cmp(i,j),(2+B(i),0),add(i,1),r,add(t[i],s)); s+=t[i]
    return r
twice=lambda n,q:T((15,0),add(q,q),cmp(2*q,n))
three=lambda n,q:T((16,0),add(q,q),add(2*q,q),cmp(3*q,n))
total=lambda t,n:T((16,0),Wk(t),cmp(sum(t),n))
O1=e3.Case('option',1,7)
def expect(name,v):
    e=name[:3]
    tr=lambda x:e3.show(e3.Case('truth',int(x),()))
    if e in('e01','e05'):
        if name in('e01-three','e05-restored'): return 'result',str(v+2),T((3,0),add(v,2))
        return ('stop-construction' if 'constr' in name else 'stop-work'),None,(3,0)
    if e=='e02': return 'result',str(max(v,6)),T((4,0),cmp(v,6))
    if e=='e03': return 'result',str(v*(v+1)//2),T((3,0),S(v))
    if e=='e04': return 'result',str(sum(v)),T((4,0),Wk(v))
    if e=='e06':
        if name=='e06-no-rule': return 'failure',None,(3,0)
        return 'result',{'e06-0':'7','e06-5':'5'}.get(name,'0'),(4,0)
    if e=='e07': n,q=v; return 'result',tr(n==2*q),twice(n,q)
    if e in('e08','e09'): n,q=v; return 'result',tr(n==3*q),three(n,q)
    t,n=v; w=total(t,n)
    if name=='e10-stop': return 'stop-work',None,(w[0]-1,w[1])
    return 'result',tr(n==sum(t)),w
page=(A/'ANSWERS.md').read_text(); bad=0; kinds={}
for f in sorted((A/'starts').glob('*.json')):
    d=json.loads(f.read_text()); p,v,W,C=e3.from_doc(d); m=p.run(v,W,C); r=e3.native(d)
    k,res,pay=expect(f.stem,v)
    ok=m[0]==k==r[0] and m[2:4]==pay==r[2:4] and (res is None or res==e3.show(m[1])==r[1]) and m[4]==r[4]
    # the row(s) of the page that link this start and hold a pair
    rows=[l for l in page.splitlines() if l.startswith('|') and f'({"starts/"+f.name})' in l]
    cells=[tuple(map(int,x)) for l in rows for x in re.findall(r'(?<![\d,\[])(\d+)(?:,| / )(\d+)(?![\d,\]])',l.split('.json)')[1])]
    inpage=pay in cells if rows else 'no row'
    bad+=not ok or inpage is False; kinds[k]=kinds.get(k,0)+1
    print(f'{f.stem:22}{k:18}{str(res):14} hand{pay} e3{m[2:4]} native{r[2:4]} steps {r[4]} page {inpage}','' if ok else '  FAULT')
print('starts that no row links',[f.stem for f in sorted((A/'starts').glob('*.json')) if 'starts/'+f.name not in page]); print('kinds',kinds,'faults',bad)
print('body prices P(n)',[S(n) for n in range(4)],' B(t,i) of 2,5,2 from i=3',[Wk((2,5,2)[i:]) for i in (3,)],
      'quotes 2x6 6x6 9x6',cmp(2,6),cmp(6,6),cmp(9,6),'add',add(3,2),add(4,2),add(3,3))
# B(t,i) inside the full walk (length stays 3)
t=(2,5,2); r=T((3,0),(3,2),cmp(3,3)); s=0; out=[r]
for i in (2,1,0): r=T((8,0),(3,2),cmp(i,3),(2+B(i),0),add(i,1),r,add(t[i],s)); s+=t[i]; out.append(r)
print('B(3)..B(0)',out)
sys.exit(bool(bad))
