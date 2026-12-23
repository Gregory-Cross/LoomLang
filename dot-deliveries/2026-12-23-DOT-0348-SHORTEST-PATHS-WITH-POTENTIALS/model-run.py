"""Exact fully-funded model plus conservative statically proved event/price bounds."""
from checker import *
from fixtures import freeze,scale
import argparse,time,signal,fcntl

def compact(x):return json.dumps(x,ensure_ascii=False,separators=(',',':'),sort_keys=True)
def rawdoc(d):return (compact(d)+'\n').encode()
def sha(b):return hashlib.sha256(b).hexdigest()
LOOPS={'edgesValid','maskLoop','potLoop','edgesFinite','edgesForward','walk'}
def block(name,active=()):
    assert name not in active,name
    sites=PROGRAM['definitions'][name]['sites']
    return len(sites)+sum(block(s[1],active+(name,))for s in sites.values()if s[0]=='call' and s[1] not in LOOPS)
BLOCKS={k:block(k)for k in sorted(LOOPS|{'check'})}
def digits(x):
    if type(x)is int:return bits(x)
    if type(x)is tuple:return max((digits(a)for a in x),default=1)
    if isinstance(x,Case):return digits(x.payload)
    return 1
def bounds(root):
    n,s,t,G,c=root;m=len(G);b=digits(root);B=b+bits(3*n+max(m,5)+1)+2;q=bits(4*B+4)
    W=max(5*B+3+4*q,4*B+4+4*q,3*B+4,2*B+3)
    E=1+BLOCKS['check']+(m+1)*(BLOCKS['edgesValid']+BLOCKS['edgesForward']+BLOCKS['edgesFinite'])+2*(n+1)*BLOCKS['maskLoop']+(n+1)*BLOCKS['potLoop']+3*(n+1)*BLOCKS['walk']
    return dict(n=n,m=m,b=b,B=B,event_upper=E,max_event_work=W,W_upper=E*W,C_upper=E*max(B,4),blocks=BLOCKS)
def model_one(r,scale_probe=None):
    root=r['root'];small=scale_probe is None;limit=10**9 if small else 10_000_000
    base={k:v for k,v in r.items()if k!='root'};base.update(root_sha256=sha(compact(value_json(root)).encode()),probe=scale_probe)
    d=document(root,r['name'],{'W':limit,'C':limit});m=PaperModel(d)
    try:
        result=m.run();a=conclusion(result)
        base.update(model_status='complete',model_result=value_json(result),model_claim=a,W=m.w,C=m.c,E=m.count,model_rows=dict(m.rows),match=a==tuple(r['expected']))
        if a[0]!='refused' and (small or scale_probe is not None):
            b=bounds(root);assert m.w<=b['W_upper'] and m.c<=b['C_upper'] and m.count<=b['event_upper'],(r['name'],b,base)
            base['bound']=b
        # Exact model-invoiced grant for native positive and negative control (all paid events then projection).
        d['grant']={'W':m.w,'C':m.c};raw=rawdoc(d);base.update(start_sha256=sha(raw),start_bytes=len(raw))
    except AssertionError as e:
        q=e.args[0] if e.args else None
        if not small and isinstance(q,tuple) and q[0]=='unfunded-model-outside-scope':
            row,w,c=q[4:7];assert m.w+w>limit,(m.w,m.c,w,c)
            base.update(model_status='W frontier',paid_W=m.w,paid_C=m.c,E=m.count,next_row=row,next_quote=[w,c],W_lower=m.w+w)
        else:raise
    return base

def main(lock,outpath):
    p=freeze();assert (Path('PANEL.json').read_bytes()==(json.dumps(p,ensure_ascii=False,separators=(',',':'))+'\n').encode()),'panel changed'
    with Path(outpath).open('x') as out,open(lock,'r+b') as lk:
        # Primary model is cheap: one bounded group, cap outer process separately.
        fcntl.flock(lk,fcntl.LOCK_EX)
        try:
            for r in p['primary']+p['wrong']+p['reader']:
                x=model_one(r);assert x['match'],x;print(compact(x),file=out,flush=True)
        finally:fcntl.flock(lk,fcntl.LOCK_UN)
        print('primary model complete',len(p['primary']),len(p['wrong']),len(p['reader']),flush=True)
        signal.signal(signal.SIGALRM,lambda *args:(_ for _ in ()).throw(TimeoutError()))
        def probe(n,kind):
            start=time.monotonic();fcntl.flock(lk,fcntl.LOCK_EX)
            try:
                signal.alarm(20);r=scale(n);x=model_one(r,kind)
                if x['model_status']=='complete':assert x['match'],x
            except TimeoutError:x={'name':f'ladder-{n}','kind':'scale','n':n,'probe':kind,'model_status':'NOT RUN model time cap'}
            except (MemoryError,RecursionError) as ex:x={'name':f'ladder-{n}','kind':'scale','n':n,'probe':kind,'model_status':'NOT RUN model '+type(ex).__name__}
            finally:signal.alarm(0);fcntl.flock(lk,fcntl.LOCK_UN)
            x['model_wall_s']=round(time.monotonic()-start,5);print(compact(x),file=out,flush=True);print(n,x['model_status'],x.get('W',x.get('W_lower')),flush=True);return x
        lo=8;hi=None
        for n in [16,32,64,128,256,512,1024,2048,4096,8192]:
            x=probe(n,'grid')
            if x['model_status']=='complete':lo=n
            elif x['model_status']=='W frontier':hi=n;break
            else:break
        if hi is not None:
            while hi-lo>1:
                n=(hi+lo)//2;x=probe(n,'binary')
                if x['model_status']=='complete':lo=n
                elif x['model_status']=='W frontier':hi=n
                else:break
        print(compact({'kind':'scale-summary','largest_measured_fit':lo,'adjacent_or_bracket_over':hi,'global_max_claim':False}),file=out,flush=True)
        print('model frontier',lo,hi,'blocks',BLOCKS,flush=True)
if __name__=='__main__':main(sys.argv[1],sys.argv[2])
