# My own check, not the project's. Usage: price.py EVALUATOR SCRATCH-FOLDER. Formula: work(n)=3+a+2+3(m+1)+4*bits(2(a+4)), construction=bits(n+2), against the built reference evaluator
import json,subprocess,sys,random,concurrent.futures as cf
import pathlib; R=str(pathlib.Path(__file__).resolve().parents[2]); EV=sys.argv[1]; S=sys.argv[2]
bits=lambda x:max(1,x.bit_length())
def price(n):
    a=bits(n); b=2; m=max(a,b); return 3+a+b+3*(m+1)+4*bits(2*(a+b+2)), bits(n+2)
def go(t):
    i,n,dw,dc=t; w,c=price(n); f=f'{S}/in-{i}.json'
    json.dump({"data":n,"grant":{"W":w-dw,"C":c-dc}},open(f,'w'))
    r=subprocess.run([sys.executable,R+'/examples/run.py','01-add-and-budget','--input',f,'--evaluator',EV],capture_output=True,text=True,cwd=R)
    o=(r.stdout+r.stderr).strip()
    if dw==0 and dc==0: ok=f'Result: {n+2} |' in o and f'{w} work and {c} construction' in o
    elif dw: ok='work ran out' in o and '3 work and 0 construction' in o
    else: ok='construction ran out' in o and '3 work and 0 construction' in o
    return ok,t,o
ns=[0,1,2,3,4,5,6,7,8,13,14,15,16,100,1000,1022,1023,1000000]+[random.Random(1).getrandbits(k) for k in (12,20,40,64,100)]
ts=[(3*i+j,n,*d) for i,n in enumerate(ns) for j,d in enumerate([(0,0),(1,0),(0,1)])]
with cf.ThreadPoolExecutor(4) as ex: rs=list(ex.map(go,ts))
print('runs',len(rs),'ok',sum(r[0] for r in rs))
for k,name in enumerate(('exact','work-1','construction-1')): print(name,sum(r[0] for r in rs if r[1][0]%3==k),'of',len(ns))
for r in rs:
    if not r[0]: print(r)
for n in (3,4,1000000): print(n,price(n))
