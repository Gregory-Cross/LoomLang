"""The prices of the new section of SHEET.md, as printed there, against the evaluator. usage: sheet.py EVALUATOR REPO"""
import json,random,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
EV,R=sys.argv[1:3];bits=lambda n:max(1,n.bit_length());base=json.load(open(R+'/docs/start/first.json'));r=random.Random(4)
def price(op,A,B):
    a,b=bits(A),bits(B);m=max(a,b);p=bits(2*(a+b+2))
    if op=='mul':return A*B,[a*b+5*(a+b)+8*p,bits(A*B)]
    if op=='divmod':
        if B==0:return (0,A),[a+b+4,3]
        if a<b:return (0,A),[3*a+b+8+8*p,a+4]
        q,s=divmod(A,B);return (q,s),[3*a+4*b+10+(a-b+1)*(b+3)+8*p,3+bits(q)+bits(s)]
    if op=='shl':
        if A==0:return 0,[b+15,1]
        k=a+2**b-1;return A<<B,[a+2*b+2*k+4*bits(2*(k+2)),a+B]
    if op=='shr':
        if b>bits(a):return 0,[a+b+2+4*bits(2*(a+2)),1]
        k=max(1,a-(0 if B<2 else 2**(b-1)));return A>>B,[a+2*b+2*k+4*bits(2*(a+2)),max(1,a-B)]
    k=min(a,b) if op=='and' else m;v={'and':A&B,'or':A|B,'xor':A^B}[op];return v,[a+b+2*k+4*p+1,bits(v)]
def one(j):
    op,A,B=j;d=json.loads(json.dumps(base));d['context']['descriptors']['profile']='a4-pair';d['grant']={'W':10**7,'C':10**7}
    d['pool']={'x':A} if A==B else {'x':A,'y':B};s=d['program']['definitions']['main']['sites'];s['sum'][1]=op;s['right']=['literal','x' if A==B else 'y'];d['admissions']['input']='x'
    t=json.dumps(d).encode();o=subprocess.run([EV,d['batch']+'/'+d['start'],'ordinary','program-stdin',str(len(t))],input=t,capture_output=True).stdout.splitlines()
    e=json.loads(o[3]);v,w=price(op,A,B);got=json.loads(o[-1])['projection']['result'];want='⟨%d,%d⟩'%v if type(v) is tuple else v
    return (e['event_debit']==w and got==want),(op,A,B,e['event_debit'],w,got,want)
J=[(op,A,B) for op in('mul','divmod','shl','shr','and','or','xor') for A,B in [(x,y) for x in(0,1,2,3,7,8) for y in(0,1,2,3,4)]+[(r.getrandbits(r.randint(1,90)),r.getrandbits(r.randint(1,9 if op[:2]=='sh' else 90))) for _ in range(120)]]
with ThreadPoolExecutor(4) as q:x=list(q.map(one,J))
bad=[y for ok,y in x if not ok];print(len(x),'prices and results,',len(bad),'differ',bad[:4])
