"""blindcmp.py BLIND.py REF BATCH NAME gen|cmp SEED   One operation on two literals. gen writes NAME.q (questions for the blind evaluator) and NAME.in
(the same as whole starts); cmp compares the event line of the record with the blind answer, member for member. With REF 'bare' names and `interned` are left out (for the patches as they are); BATCH is another capture. "?" and "unknown" of the blind
reader fit everything. The number in Stage is also compared with Python's own arithmetic."""
import json,sys,random,subprocess,collections
blind,ref,batch,name,mode=sys.argv[1:6]; seed=int(sys.argv[6]) if len(sys.argv)>6 else 1
OPS='mul divmod shl shr and or xor add sub compare'.split(); D=lambda x:json.dumps(x,ensure_ascii=False,separators=(',',':'),sort_keys=True)
sys.set_int_max_str_digits(0)
def ask(qs):
    p=subprocess.run([sys.executable,'-B',blind],input='\n'.join(D(q) for q in qs)+'\n',capture_output=True,text=True,check=True); return [json.loads(l) for l in p.stdout.splitlines()]
def Q(op,x,y,W,C,stop=None): return dict(op=op,x=str(x),y=str(y),W=max(0,W),C=max(0,C),stop=stop)
def grants(pairs,which,stops=(None,)):
    big=10**400; full=ask([Q(o,x,y,big,big) for o,x,y in pairs]); out=[]
    for (o,x,y),f in zip(pairs,full):
        if 'requested' not in f:
            for dw,dc in which[:3]: out.append(Q(o,x,y,random.choice([0,1,random.getrandbits(9),random.getrandbits(random.randint(1,y.bit_length()))]),random.choice([0,1,random.getrandbits(random.randint(1,y.bit_length()+3))])))
            continue
        w,c=f['requested']
        if not isinstance(w,int): a,b=[len(bin(int(v)))-2 if v.isdigit() else 1 for v in(str(x),str(y))]; m=max(a,b); p=(2*(a+b+2)).bit_length(); w=a+b+4*p+(m+1+2*(m+1) if o=='add' else a+2*(m+1) if o=='sub' else 3+(1+2*a if a==b else 1))
        for dw,dc in which: out.append(Q(o,x,y,w+dw if dw is not None else 0,c+dc if dc is not None else 0,random.choice(stops)))
    return out
def doc(q,i):
    pool={"e":["tuple",[]],"none":["case","option",2,0,"e"]}; lab=[]
    for l,v in(('x',q['x']),('y',q['y'])):
        if v=='tuple': lab.append('e')
        elif v=='none': lab.append('none')
        elif l=='y' and q['x']==v: lab.append('x')
        else: n=int(v); b=bin(n)[2:]; pool[l]=["natural",len(b),b[::-1]]; lab.append(l)
    s="no-external-interruption" if not q['stop'] else {"selection":["d","n0",1],"after":q['stop'],"cause":"host"}
    st=f"q{i}"
    return {"batch":"R","start":st,"context":{"admission":"A0","admission_map":"M","build":"B0","descriptors":{"canonical":"K0","hash":"H0","profile":"a4-pair"},"export":"b","program":"P","schedule":s,"scope":"serial-root"},
     "pool":pool,"builtin_pool":["e","none"],"admissions":{"h0":"e"},"offered":["h0"],"grant":{"W":q['W']+3,"C":q['C']},"declarations":{"a":2},
     "program":{"entry":"d","definitions":{"d":{"parameters":["p"],"root":"n0","sites":{"n0":["prim",q['op'],["n1","n2"]],"n1":["literal",lab[0]],"n2":["literal",lab[1]]}}}},"selection":["d","n0",1]}
def gen():
    r=random.Random(seed); random.seed(seed); qs=[]
    if name=='pairs':
        ps=[(o,x,y) for o in OPS for x in range(20) for y in range(20)]
        qs=grants(ps,[(0,0),(-1,0),(0,-1),(-1,-1),(-1,None),(0,None),(None,None)])
    elif name=='shl':
        for W in range(0,34):
            for y in sorted({*range(0,20),*(2**k+d for k in range(3,9) for d in(-1,0,1))}):
                for x in(0,1,2,3,5,8):
                    a=max(1,x.bit_length()); b=max(1,y.bit_length()); lo=a+2**(b-1); hi=a+2**b-1
                    for C in r.sample(sorted({0,1,2,lo-1,lo,lo+1,hi-1,hi,hi+1}),3): qs.append(Q('shl',x,y,W,C,None if r.random()<.9 else r.choice(['before-quote','hold','commit'])))
    elif name=='long':
        def num():
            k=r.choice([1,2,3,5,8,29,30,31,32,33,59,60,61,64,65,90,120,r.randint(1,220)]); return r.choice([1<<(k-1),(1<<k)-1,r.getrandbits(k)|1<<(k-1),r.getrandbits(k)])
        ps=[]
        for i in range(3200):
            o=r.choice(OPS); x,y=num(),num()
            if o in('shl','shr'): y=r.choice([r.randint(0,300),r.randint(0,9),max(0,x.bit_length()+r.randint(-2,2)),num() if o=='shr' else 2**r.randint(0,10)])
            if r.random()<.08: y=x
            if r.random()<.05: x=0
            if r.random()<.1: x=r.choice(['tuple','none'])
            if r.random()<.1: y=r.choice(['tuple','none'])
            ps.append((o,x,y))
        qs=grants(ps,[(0,0),(-1,0),(0,-1),(r.randint(0,99),r.randint(0,99)),(-1,-2),(-r.randint(1,40),None),(0,-3)],(None,None,None,'before-quote','hold','commit'))
    print(name,len(qs),'questions'); f=open(name+'.q','w'); g=open(name+'.in','w')
    for i,q in enumerate(qs): f.write(D(q)+'\n'); g.write(f"{r.choice(['ordinary','linked-exact'])}\tR/q{i}\t{D(doc(q,i))}\n")
def bare(x):
    if isinstance(x,dict): return {k:(0 if k in('reference','slots','operands') else bare(v)) for k,v in x.items() if k!='interned'}
    return [bare(v) for v in x] if isinstance(x,list) else x
def fits(b,v,path=''):
    if b in('?','unknown'): return None
    if type(b)!=type(v): return path,b,v
    if isinstance(b,dict):
        if set(b)!=set(v): return path+' members',sorted(set(b)-set(v)),sorted(set(v)-set(b))
        for k in b:
            z=fits(b[k],v[k],path+'/'+k)
            if z: return z
    elif isinstance(b,list):
        if len(b)!=len(v): return path+' length',b,v
        for i,(p,q) in enumerate(zip(b,v)):
            z=fits(p,q,path+'/'+str(p.get('phase',i) if isinstance(p,dict) else i))
            if z: return z
    elif b!=v: return path,b,v
def py(o,x,y):
    if o=='divmod': return list(divmod(x,y)) if y else None
    if o=='shl': return None if y>3000 else [x<<y]
    return [{'mul':lambda:x*y,'shr':lambda:x>>y,'and':lambda:x&y,'or':lambda:x|y,'xor':lambda:x^y,'add':lambda:x+y,'sub':lambda:max(0,x-y)}[o]()]
def cmp():
    qs=[json.loads(l) for l in open(name+'.q')]; ans=ask(qs); out_name=batch if batch!='-' else name+'.out'; kinds=collections.Counter(); diff=collections.Counter(); first={}; nums=0; bad=0
    for l,q,a in zip(open(out_name),qs,ans):
        i,code,out,err=l.rstrip('\n').split('\t'); lines=[json.loads(z) for z in out.split('\x1e') if z]
        ev=[z for z in lines if z.get('event')==q['op']]
        if code!='0' or len(ev)!=1: kinds['NO EVENT exit '+code]+=1; diff['no event']+=1; first.setdefault('no event',(q,err)); continue
        ev=ev[0]; kinds[q['op'],a['terminal_kind'],ev['phase'] or '']+=1
        if a['terminal_kind']=='stopped-before': a=dict(a); a.pop('primitive')
        a.pop('terminal_kind',0); a.pop('value',0)
        if q['x']==q['y'] or (q['x'],q['y']) == ('0','0'):
            a=json.loads(D(a).replace('"y"','"x"'))
        a=json.loads(D(a).replace('"tuple-label"','"e"'))
        if ref=='bare': a=bare(a); ev=bare(ev)
        z=fits(a,{k:ev.get(k,'<absent>') for k in a})
        if z: diff[q['op']+' '+z[0]]+=1; first.setdefault(q['op']+' '+z[0],(q,z[1:]))
        if ev['phase']=='Commit' and q['x'].isdigit() and q['y'].isdigit() and q['op']!='compare':
            want=py(q['op'],int(q['x']),int(q['y'])); st=ev['fragments'][-1]['publication']; got=[s['natural'] for s in st['natural_stages']] if 'natural_stages' in st else [st['natural']] if 'natural' in st else None
            if want is not None and got is not None: nums+=1; bad+=got!=want
    t=collections.Counter()
    for k,v in kinds.items(): t[k[1:] if isinstance(k,tuple) else k]+=v
    print(name,sum(kinds.values()),'compared;',dict(t)); print('  numbers against Python:',nums,'wrong',bad); print('  differences:',sum(diff.values()))
    for k,v in diff.most_common(12): print('   ',v,k,str(first[k])[:300])
gen() if mode=='gen' else cmp()
