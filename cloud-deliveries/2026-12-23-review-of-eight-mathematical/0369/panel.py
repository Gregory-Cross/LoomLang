"""python3 panel.py AUTHOR_FOLDER TOOLS_FOLDER SEED RUNS [start.json ...]
Runs starts on the reference evaluator, draws the real record, reads the drawing with reader.py.
RUNS random programs (TOOLS_FOLDER/fuzz.py), each with a random grant, names (plain or awkward), observer and, for a third, an interruption."""
import sys,os,json,random,copy,re,importlib.util,resource; from collections import Counter
sys.dont_write_bytecode=True; resource.setrlimit(resource.RLIMIT_AS,(2<<30,2<<30))
A,TO,seed,runs=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); sys.path.insert(0,TO)
from capture import capture; from reader import compare; from fuzz import gen,val; from e3 import start
sp=importlib.util.spec_from_file_location('draw',os.path.join(A,'draw.py')); draw=importlib.util.module_from_spec(sp); sp.loader.exec_module(draw)
AWK={'plain':lambda s:s,'long':lambda s:s+'x'*90,'xml':lambda s:'<&\''+s+'>&amp;','unicode':lambda s:'é名🙂'+s,'rtl':lambda s:'אבג'+s,'override':lambda s:'\u202e'+s,'combining':lambda s:s+'a\u0301\u0302','blanks':lambda s:'  '+s+'  b '}
def rename(x,f,keep):
    if type(x) is str: return x if x in keep else '.'.join(p if re.fullmatch(r'[br]\d+',p) else f(p) for p in x.split('.'))
    if type(x) is list:
        if x and x[0] in('local','literal','let','call','tuple','case','case_of','prim','length','get','var','con'): 
            if x[0]=='prim': return [x[0],x[1],rename(x[2],f,keep)]
            return [x[0]]+[rename(y,f,keep) for y in x[1:]]
        return [rename(y,f,keep) for y in x]
    if type(x) is dict: return {(k if k in('parameters','sites','root','rules','patterns','body') else rename(k,f,keep)):rename(v,f,keep) for k,v in x.items()}
    return x
BUILT={'option','order','truth'}
K=Counter(); H=Counter(); SEEN=Counter(); shown=Counter()
def one(doc,obs,tag):
    raw,err=capture(doc,obs)
    if raw is None: K[tag,'evaluator refuses the start',re.sub(r'[^ -~].*|\d+|".*','',err)[:50]]+=1; return None
    last=json.loads(raw.splitlines()[-1]); p=last.get('projection',{}); end='pre-entry' if last['kind']=='pre-entry' else 'result' if 'result' in p else 'failure' if 'failure' in p else 'stop '+str(p['stop'].get('axis','interrupted'))
    if p.get('result')=='option.0(⟨⟩)': end+=' none'
    L=raw.count(b'\n'); big='>40 lines' if L>41 else '<=40'
    try: svg=draw.draw(*draw.parse(raw,'E3','current'),'hybrid','linux-capture')
    except Exception as e: K['NOT DRAWN',tag,end,type(e).__name__+': '+str(e)[:70]]+=1; return raw
    h=set()
    d=compare(svg,raw,'current',h)
    for z in {re.sub('gave .*','which reference it gave is not said',z) for z in h}: H[z]+=1
    kinds={z[0] if z[0]!='expected' else 'expected: '+z[1][:25] for z in d}
    K['drawn',obs,end,big,'agrees' if not d else 'DIFFERS']+=1
    for z in kinds:
        SEEN[z,tag]+=1
        if shown[z]<2: shown[z]+=1; print('EXAMPLE',tag,obs,end,[q for q in d if str(q[0])==z or z.startswith('expected')][0])
    return raw
for f in sys.argv[5:]:
    d=json.load(open(f)); 
    for o in ('ordinary','linked-exact'): raw=one(d,o,'file')
    if raw is None or b'pre-entry' in raw[:400]: continue
    ev=[json.loads(l) for l in raw.splitlines()[:3000]]; ev=[x for x in ev if x['kind']=='private-event']; Q=random.Random(5)
    for j in range(int(os.environ.get('CUTS','12'))):   # the same start with an allowance that ends exactly before, or one short of, a random event, and with an interruption
        x=Q.choice(ev); e=copy.deepcopy(d); w=[a+b for a,b in zip(x['committed_pair'],x['requested'] if 'commit' not in x['terminal'] else [0,0])]; k=j%4
        if k<2: e['grant']['WC'[k]]=max(0,w[k]-1)
        elif k==2: e['context']['schedule']={'selection':[x['definition'],x['occurrence'],x['visit']],'after':['before-quote','hold','commit'][j//4],'cause':'host'}
        else: e['selection']=[x['definition'],x['occurrence'],x['visit']]
        one(e,'linked-exact' if j%2 else 'ordinary','file, cut or interrupted' if k<3 else 'file')
R=random.Random(seed)
for i in range(runs):
    p,pool,dec=gen(R); v=val(R); a=R.random(); lim=lambda b:10**6 if a<.4 else R.randint(0,b)
    n=R.choice(list(AWK)) if R.random()<.5 else 'plain'
    d=start(p,pool,dec,v,lim(150),lim(14),name='s')
    if n!='plain':
        f=AWK[n]
        d=json.loads(json.dumps(d)); q=d['program']; keep=BUILT
        d['pool']={f(k):(x if type(x) is int else ['tuple',[f(y) for y in x[1]]] if x[0]=='tuple' else ['case',x[1] if x[1] in BUILT else f(x[1]),x[2],x[3],f(x[4])]) for k,x in d['pool'].items()}
        d['program']={'entry':f(q['entry']),'definitions':rename(q['definitions'],f,keep)}
        d['declarations']=[[f(c),k] for c,k in d['declarations']]; d['admissions']={'input':f(d['admissions']['input'])}
        d['start']=f('s'); d['batch']=f('rev').replace('/','')
    raw=one(d,'ordinary',n)
    if raw is None or b'pre-entry' in raw[:400]: continue
    ev=[json.loads(l) for l in raw.splitlines()[:300]]; ev=[x for x in ev if x['kind']=='private-event']; x=R.choice(ev)
    d['selection']=[x['definition'],x['occurrence'],x['visit']]
    one(d,'linked-exact',n)
    if i%3==0:
        x=R.choice(ev); d['context']['schedule']={'selection':[x['definition'],x['occurrence'],x['visit']],'after':R.choice(['before-quote','hold','commit']),'cause':R.choice(['host power','a <b> & c','x'*300])}
        one(d,R.choice(['ordinary','linked-exact']),n+'/interrupt')
for k,v in sorted(K.items(),key=str): print(v,*k,sep=' | ')
print('differences by kind and names:'); [print(v,*k,sep=' | ') for k,v in SEEN.most_common()]
print('pictures (<=40 lines) that leave out a fact of the record without a word:'); [print(v,k,sep=' | ') for k,v in H.most_common()]
