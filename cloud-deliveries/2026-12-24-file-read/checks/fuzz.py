"""fuzz.py OUT N SEED: N documents made from edition 4's set by one to three small changes; blanks and the order of members are changed too."""
import sys,json,random
out,n,seed=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); R=random.Random(seed)
T='compiler/m2/editions/E4/tests/'
docs=[l for l in open(T+'starts.jsonl','rb').read().split(b'\n')[:-1] if len(l)<4000]
def pairs(b): return json.loads(b,object_pairs_hook=lambda p:{'o':[list(x) for x in p]})
def write(t,sp):
    w=lambda: ''.join(R.choice(' \t\n\r') for _ in range(R.choice((0,0,0,1,2)))) if sp else ''
    if isinstance(t,dict): return '{'+(','.join(w()+json.dumps(k,ensure_ascii=False)+w()+':'+w()+write(v,sp)+w() for k,v in t['o']) or w())+'}'
    if isinstance(t,list): return '['+(','.join(w()+write(v,sp)+w() for v in t) or w())+']'
    return json.dumps(t,ensure_ascii=False)
def places(t,p=()):
    yield p
    for i,x in enumerate(t['o'] if isinstance(t,dict) else t if isinstance(t,list) else []):
        yield from places(x[1] if isinstance(t,dict) else x,p+(i,))
def at(t,p):
    for i in p: t=t['o'][i][1] if isinstance(t,dict) else t[i]
    return t
def put(t,p,v):
    if not p: return
    q=at(t,p[:-1])
    if isinstance(q,dict): q['o'][p[-1]][1]=v
    else: q[p[-1]]=v
def change(t):
    ps=list(places(t)); p=R.choice(ps); x=at(t,p); k=R.randrange(9)
    strings=[at(t,q) for q in ps if isinstance(at(t,q),str)]
    if k==0 and isinstance(x,dict): R.shuffle(x['o'])
    elif k==1 and isinstance(x,list) and len(x)>1: i,j=R.sample(range(len(x)),2); x[i],x[j]=x[j],x[i]
    elif k==2 and isinstance(x,str): put(t,p,R.choice(strings))
    elif k==3 and isinstance(x,int): put(t,p,R.choice((0,1,2,x+1,10**30)))
    elif k==4: put(t,p,json.loads(json.dumps(at(t,R.choice(ps)))))
    elif k==5 and isinstance(x,list) and x: x.pop(R.randrange(len(x)))
    elif k==6 and isinstance(x,dict) and x['o']: x['o'].pop(R.randrange(len(x['o'])))
    elif k==7 and isinstance(x,dict) and x['o']: a=R.choice(x['o']); a[0]=R.choice(strings+['','a.b','entry','r0','b0'])
    elif k==8 and isinstance(x,str): put(t,p,R.choice(('','é','e\u0301','entry','x.y','0','011','a4-pair','a3b-pair','sub','divmod')))
    else: return change(t)
names=[]
for i in range(n):
    t=pairs(R.choice(docs))
    if R.random()<.5:                                      # only the way of writing
        for x in [at(t,p) for p in places(t)]:
            if isinstance(x,dict) and R.random()<.7: R.shuffle(x['o'])
    for _ in range(R.choice((0,1,1,1,2,3))): change(t)
    s=write(t,R.random()<.4)
    b=s.encode('utf-8')
    if R.random()<.05: j=R.randrange(len(b)); b=b[:j]+bytes([R.choice((0,9,11,12,32,48,0x5c,0x7f,0xa0,0xc0,0xed,0xff))])+b[j+R.randrange(2):]
    f='%s/%d-%05d.json'%(out,seed,i); open(f,'wb').write(b); names.append(f)
open('%s.%d.txt'%(out,seed),'w').write('\n'.join(names)+'\n')
