"""python3 damaged.py AUTHOR_FOLDER RECORDS_FOLDER  (LOOM_EVAL set)
1. every single value of eight true records changed once; 2. whole lines dropped, doubled, swapped; 3. named forgeries, each a change that stays in step with the sums.
refused = no picture; same = picture unchanged; FALSE = a picture that shows the changed fact as if the record were healthy."""
import sys,os,json,copy,importlib.util,re; from collections import Counter,defaultdict
sys.dont_write_bytecode=True; from capture import capture
A,RD=sys.argv[1:3]
sp=importlib.util.spec_from_file_location('draw',os.path.join(A,'draw.py')); draw=importlib.util.module_from_spec(sp); sp.loader.exec_module(draw)
enc=lambda R:('\n'.join(json.dumps(x,ensure_ascii=False,separators=(',',':')) for x in R)+'\n').encode()
def pic(R):
    try: return draw.draw(*draw.parse(enc(R) if type(R) is list else R,'E3','current'),'hybrid','linux-capture'),None
    except (ValueError,TypeError,KeyError,AttributeError,IndexError,RecursionError) as e: return None,type(e).__name__+': '+str(e)[:60]
def text(svg): return [m for m in re.findall(r'<text[^>]*>([^<]*)',svg)]
names=['01-repeat-add','02-new-tuple-case','04-construction-cut','05-refusal','06-no-matching-rule','07-rule-fits','09-analysis','10-zero-paid']
L={n:[json.loads(l) for l in open(os.path.join(RD,n+'.jsonl'),encoding='utf-8')] for n in names}
C=Counter(); F=defaultdict(list)
def leaves(x,p=()):
    if type(x) is dict:
        for k in x: yield from leaves(x[k],p+(k,))
    elif type(x) is list and x:
        for i,v in enumerate(x): yield from leaves(v,p+(i,))
    else: yield p,x
for n,R in L.items():
    base,_=pic(R); assert base
    for li,x in enumerate(R):
        for p,v in leaves(x):
            if p[0]=='start_context': continue      # equal in every line; changed as a whole below
            w=(not v) if type(v) is bool else v+1 if type(v) is int else v+'Z' if type(v) is str else 7
            Q=copy.deepcopy(R); y=Q[li]
            for k in p[:-1]: y=y[k]
            y[p[-1]]=w; s,e=pic(Q)
            k='refused' if s is None else 'same' if s==base else 'FALSE'
            C['one value',k]+=1
            if k=='FALSE': F['.'.join('*' if type(q) is int else q for q in p)].append((n,li+1))
    for i in range(len(R)):
        cases={'line dropped':R[:i]+R[i+1:],'line doubled':R[:i+1]+R[i:]}
        if i+1<len(R): cases['two lines swapped']=R[:i]+[R[i+1],R[i]]+R[i+2:]
        for k,Q in cases.items():
            s,e=pic(Q) if Q else (None,'empty'); z='refused' if s is None else 'same' if s==base else 'FALSE'; C[k,z]+=1
            if z!='refused': F[k].append((n,i+1,z))
for k,v in sorted(C.items()): print(*k,v)
print('members whose change is drawn as healthy:'); [print('  ',k,len(v),v[:4]) for k,v in F.items()]
print('\nnamed forgeries'); 
def forge(name,R,base):
    s,e=pic(R); print(f'- {name}:','REFUSED, '+e if s is None else 'DRAWN; new lines: '+' / '.join([t for t in text(s) if t not in text(base)][:7]))
R=L['01-repeat-add']; b=pic(R)[0]
def shift(R,li,dw,dc):   # the price of line li raised by (dw,dc), every later balance moved with it
    Q=copy.deepcopy(R); D=[dw,dc]; x=Q[li]; add=lambda p,s:[p[i]+s*D[i] for i in(0,1)]
    c=[f for f in x['fragments'] if f['phase']=='Commit'][0]
    for k in('requested','event_debit','attempted_debit','latest_debit'): x[k]=add(x[k],1)
    c['debit']=add(c['debit'],1)
    for f in x['fragments']:
        if f['phase']=='Quote' : f['requested']=[None if a is None else b for a,b in zip(f['requested'],x['requested'])]
    for y in Q[li:-1]:
        for k,s in(('settled',-1),('committed_pair',1),('available',-1)):
            if k in y: y[k]=add(y[k],s)
        if y is not x and 'balances_before' in y: y['balances_before']=add(y['balances_before'],-1)
    p=Q[-1]['projection']
    if 'available' in p: p['available']=add(p['available'],-1); p['selected_debit']=[f for f in Q[6]['fragments'] if f['phase']=='Commit'][0]['debit']
    return Q
forge('price of the add on line 4 raised from 38 to 48 and all later sums moved',shift(R,3,10,0),b)
forge('last paid event (line 8, the tuple) left out',R[:7]+R[8:],b)
Q=copy.deepcopy(R); Q[-1]['projection']['result']='⟨12,13⟩'; forge('result changed',Q,b)
Q=json.loads(json.dumps(R).replace('main.b"','main.zz"').replace('"occurrence": "b"','"occurrence": "zz"').replace('["main", "b", 1]','["main", "zz", 1]')); forge('site main.b renamed in every line',Q,b)
Q=json.loads(json.dumps(R).replace('"natural": 12','"natural": 13')); forge('natural 12 written as 13 in both adds, result still 12',Q,b)
Q=copy.deepcopy(R)
for f in Q[7]['fragments']:
    for z in (f,f.get('publication',{})):
        if 'slots' in z: z['slots']=[['formed',99],['formed',98]]
forge('tuple slots point to values 99 and 98 that were never formed',Q,b)
Q=copy.deepcopy(R); Q[3]['source']['operands'][0]['reference']='nine'; forge('operand of the add says nine, the read before it said seven',Q,b)
def cap(d,o='ordinary'): return [json.loads(l) for l in capture(d,o)[0].splitlines()]
S=lambda n:json.load(open(os.path.join(A,'starts',n+'.json'),encoding='utf-8'))
d=S('07-rule-fits'); X=cap(d); d2=copy.deepcopy(d); lab=X[0]['start_context']['admitted_input']
# two runs with equal labels, equal grant and other input value under the same pool name
P={'batch':'t','start':'s'}; d=S('02-new-tuple-case'); X=cap(d); five=[k for k,v in d['pool'].items() if v==5 or v=='5'][0]; d2=copy.deepcopy(d); d2['pool'][five]=type(d['pool'][five])(6); Y=cap(d2)
forge('all events of one run, last line of another with the same names (5 is 6 there)',X[:-1]+Y[-1:],pic(X)[0])
Q=copy.deepcopy(L['06-no-matching-rule']); Q[-1]['projection']['failure']['payload']['arguments']=[8]; forge('argument of the failure changed from 7 to 8',Q,pic(L['06-no-matching-rule'])[0])
Q=copy.deepcopy(L['04-construction-cut']); q=Q[-2]; 
for z in (q['requested'],q['attempted_debit'],*[f['requested'] for f in q['fragments'] if f['phase']=='Quote']):
    if z and z[1] is not None: z[1]=9
q['deficits'][1]=9-q['balances_before'][1]; forge('refused price raised from 3 to 9 with its shortage',Q,pic(L['04-construction-cut'])[0])
Q=copy.deepcopy(L['09-analysis']); h=[x for x in Q if x.get('transition')=='analysis-select'][0]; h['subject_header']['alternative']=0; h['selection']['body']['site']='main.other'; forge('branch choice changed',Q,pic(L['09-analysis'])[0])
Q=json.loads(json.dumps(L['07-rule-fits']).replace('"selected": {"accesses"','"selected": {"accesses"')); forge('unchanged record (control)',Q,pic(L['07-rule-fits'])[0])
