"""check.py REPO PAGE_DIR EVALUATOR [DRAFT_DIR] : is edition 4's page whole, and do its tables and its descriptor say what the evaluator does?
1 digests  2 the quotes of E3  3 nothing of E3 is copied or changed  4 tables of the page against descriptor and (with DRAFT_DIR) the draft
5 descriptor against the evaluator, paid and refused  6 no old line numbers, no open words. Exit 0 if all hold."""
import sys,json,re,hashlib,concurrent.futures as F
from pathlib import Path
repo,page,ev=Path(sys.argv[1]),Path(sys.argv[2]),sys.argv[3]; draft=Path(sys.argv[4]) if len(sys.argv)>4 else None
sys.argv=['',ev]; sys.path.insert(0,str(Path(__file__).parent)); import probe
bad=[]; count={}
def need(kind,ok,why=''):
    count[kind]=count.get(kind,0)+1
    if not ok: bad.append((kind,why))
P=(page/'EDITION.md').read_text(encoding='utf8'); M=(page/'MEMBERS.md').read_text(encoding='utf8'); D=json.loads((page/'descriptor.json').read_bytes())
E3=(repo/'compiler/m2/editions/E3/EDITION.md').read_text(encoding='utf8'); sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
# 1
rows=re.findall(r'^\| (\w+) \| \[`([^`]+)`\]\(([^)]+)\) \| `([0-9a-f]{64})`',P,re.M); need('digests',len(rows)==5,'five files expected')
for n,f,l,h in rows:
    p=page/f.split('/')[-1] if '/E4/' in f else repo/f; need('digests',sha(p)==h,n)
    need('digests',(Path('/r/compiler/m2/editions/E4')/l).resolve()==(Path('/r')/f),'link '+n)
need('digests',D['base']['sha256']==sha(repo/D['base']['file']) and D['base']['sha256'] in E3,'base'); need('digests',sha(repo/'compiler/m2/editions/E3/EDITION.md') in (repo/'compiler/m2/editions/E3/FREEZE.md').read_text(encoding='utf8'),'E3 frozen')
# 2
tab=P[P.index('| Where | Words of E3 |'):P.index('No other member of an old operation changes')]
q=re.findall(r'^\| E3-(\w)[^|]*\| "(.+?)" \|',tab,re.M); need('quotes',len(q)==len([l for l in tab.split('\n') if l.startswith('| E3-')])-1,'every row but one has a quote')
for s,w in q:
    sec=E3[E3.index('## E3-'+s):]; sec=sec[:sec.find('\n## ',5)]; need('quotes',E3.count(w)==1 and w in sec,w)
# 3 : sentences of 60 letters and more that stand in both pages, outside the quotes
def sent(t): return {x.strip() for x in re.split(r'(?<=[.:|])\s+',re.sub(r'`[0-9a-f]{64}`','',t)) if len(x.strip())>=60}
both={x for x in sent(P)&sent(E3)}; need('copies',not both,both)
# 4
norm=lambda s:s.replace('−','-').replace('`','').replace(' (Q1)','').strip()
def py(s):
    s=norm(s).replace('ab','a*b') if 'min(a,b)' not in s and 'bits(' not in s else norm(s)
    s=re.sub(r'(\d)(?=[a-zA-Z(])',r'\1*',s); return re.sub(r'\b([KB])\(',r'\1*(',s).replace('xy','x*y')
bits=lambda n:max(1,n.bit_length())
def env(x,y):
    a,b=bits(x),bits(y); return dict(x=x,y=y,a=a,b=b,m=max(a,b),u=2**b-1 if b<4000 else 0,l=(0 if b==1 else 2**(b-1)) if b<4000 else 0,B=b+1,K=max(1,a-b+1),bits=bits,max=max,min=min,q=x//y if y else 0,r=x%y if y else 0)
def row_of(op,x,y):
    if op=='divmod': return 'divmod.zero' if y==0 else 'divmod.short' if bits(x)<bits(y) else 'divmod.funded'
    return op+'.natural'
def price(r,e):
    e=dict(e)
    for k in('R','p','T','gamma','c'): e[k]=eval(r[k],e)
    e['w']=eval(r['work'],e); e.pop('__builtins__',None); return e
cells={}
for l in P[P.index('| Row | When | R | p | T |'):P.index('For a wrong kind, w =')].split('\n')[2:]:
    c=[x.strip() for x in l.split('|')[1:-1]]
    if len(c)!=7 or 'wrong-kind' in c[0]: continue
    for n in re.findall(r'`([^`]+)`',c[0]): cells[n+(' far' if 'far' in c[0] else '')]=c[2:]
need('page cells',len(cells)==10,sorted(cells))
for x in list(range(0,34))+[255,256,1000]:
    for y in list(range(0,20))+[63,64,300]:
        for op in D['forms'][-7:]:
            if op=='shl' and y>64: continue
            r=row_of(op,x,y); e=env(x,y); w=price(D['rows'][r],e); key=r+(' far' if op=='shr' and e['b']>bits(e['a']) else ''); v=dict(e)
            for k,s in zip(('R','p','T','gamma'),cells[key][:4]):
                v[k]=eval(py(s.split(',  ')[0].replace(', shown but not used','')),v); need('page cells',v[k]==w[k],(key,k,x,y,v[k],w[k]))
if draft:
    old=(draft/'EDITION.md').read_text(encoding='utf8')
    def tbl(t,head):
        i=t.index(head); o=[]
        for l in t[i:].split('\n'):
            if not l.startswith('|'): break
            o.append(l)
        return o[2:]
    f=lambda l:norm(l).replace('+L','+l').replace('+U','+u').replace('-U','-u').replace('-L','-l').split(', with L')[0].split('. This encl')[0].rstrip(' |')
    A,B_=[f(l) for l in tbl(old,'| Row | S |')],[f(l) for l in tbl(P,'| Row | S |')]; need('draft tables',A==B_ and len(A)==12,[z for z in zip(A,B_) if z[0]!=z[1]])
    A,B_=tbl(old,'| Row | Size pass |'),tbl(P,'| Row | Size pass |'); dif=[z for z in zip(A,B_) if z[0]!=z[1]]; need('draft tables',len(A)==len(B_)==11 and [z[0].startswith('| `and.natural`,') for z in dif]==[True],dif)
# with FAST=1 (planted faults) a fault seen so far ends the check before the slow part
import os
if os.environ.get('FAST') and bad: print(len(bad),'bad',bad[:3]); sys.exit(1)
# 5
def cond(s,e): return True if s in('else','always') else eval(re.sub(r'(?<![<>!=])=(?!=)','==',s),e)
def Sset(row,e):
    for c in D['widths']['S'][row]:
        if cond(c[0],e): return c[1],[eval(z,e) for z in c[2:]]
def img(kind,v,C):
    f=[max(0,s-C) for s in v]
    if kind=='set': return dict(kind='set',members=sorted(set(f)))
    if kind=='interval': return dict(kind='interval',lower=f[0],upper=f[1])
    return dict(kind='interval',lower=0,upper=f[2]) if f[0]==f[1]==0 else dict(kind='point-interval',point=f[0],lower=f[1],upper=f[2])
def rng(row,which,e):
    o=[]; e=dict(e); op=row.split('.')[0]; e['t']=min(e['a'],e['b']) if op=='and' else e['m']
    for g in D['digit_ranges'][row][which] or []:
        if cond(g.get('if','always'),e): o.append(dict(position=g['position'],first=eval(g['first'],e),last=eval(g['last'],e),sweep=g['sweep'],reference='xy'[g['position']-1]))
    return o
def one(a):
    op,x,y,mode=a; row=row_of(op,x,y) if op in D['forms'][-7:] else ('compare.same-width' if bits(x)==bits(y) else 'compare.different-width') if op=='compare' else op+'.natural'; e=env(x,y); out=[]
    new=op in D['forms'][-7:]
    if new: e=price(D['rows'][row],e)
    elif op!='compare':
        c=bits(x+y) if op=='add' else bits(max(0,x-y)); m,p=e['m'],bits(2*(e['a']+e['b']+2)); e.update(c=c,w=e['a']+e['b']+(m+1 if op=='add' else e['a'])+4*p+2*(m+1))
    else: d=x^y; e.update(c=2,w=e['a']+e['b']+3+4*bits(2*(e['a']+e['b']+2))+1+(2*e['m'] if e['a']==e['b'] else 0),f=max(0,d.bit_length()-1))
    w,c=e['w'],e['c']; steps=D['rows'][row]['steps'] if new else 'paired' if op=='compare' else 'sized'
    W,C={'paid':(w,c),'work':(w-1,mode[1] if isinstance(mode,tuple) else 0),'c':(w,c-1)}[mode[0] if isinstance(mode,tuple) else mode]
    if x==y: return []
    if op=='shl' and e['b']>=bits(W)+2: return []
    code,txt,err=probe.run(probe.J(probe.base(op,x,y,W+3,C)))
    if code: return [('exit',a,err)]
    L=[json.loads(l) for l in txt.splitlines()]; n=[l for l in L if l.get('occurrence')=='n'][0]; f={g['phase']:g for g in n['fragments']}; k=mode[0] if isinstance(mode,tuple) else mode
    ck=lambda ok,why:out.append((why,a)) if not ok else None
    names={'x':'x','y':'y'}
    if x==0: names['x']=["canonical","natural-zero"]
    if y==0: names['y']=["canonical","natural-zero"]
    R=lambda l:[dict(g,reference=names[g['reference']]) for g in l]
    ck(n['balances_before']==[W,C],'balance')
    if new:
        q=f['Quote']['e4_price']
        for kk in('R','T','gamma','p','a','b'): ck(q[kk]==e[kk],kk)
    if k=='paid':
        ck(n['requested']==[w,c] and n['phase']=='Commit' and n['settled']==[0,0],'pair')
        if steps=='sized':
            far=op=='shr' and e['b']>bits(e['a']); ck(('SizePass' in f)==(not far),'far')
            if not far: ck(f['SizePass']['digit_ranges']==R(rng(row,'size',e)),'size ranges')
        st=f['Stage'].get('order_witness',f['Stage']) if op=='compare' else f['Stage']
        ck(st.get('digit_ranges')==(R(rng(row,'stage',e)) if row in D['digit_ranges'] else None),'stage ranges')
    elif k=='work':
        ck(n['phase']==('PairCheck' if steps=='paired' else 'WorkCheck') and n['terminal']['stop']['axis']=='work','refusal')
        if steps=='sized':
            kd,v=Sset(row,e); E=f['WorkCheck']['width_evidence']; S0=img(kd,v,0); D0=img(kd,v,C); ck(E['possible_widths']==S0,'S'); ck(E['deficit_image']==D0,'D')
            al=sorted(set(v)); im=sorted({max(0,s-C) for s in v}); ck(E['classification']==('sufficient' if im[-1]==0 else 'short' if im[0]>0 else 'undetermined') and E['minimum']==im[0],'class')
            ck(n['requested']==[w,al[0] if len(al)==1 else None] and n['deficits']==[1,im[0] if len(im)==1 else None],'sole')
        else: ck(n['requested']==[w,c] and n['deficits']==[1,max(0,c-C)],'pair refused')
    else: ck(n['phase']==('PairCheck' if steps=='paired' else 'ConstructionCheck') and n['deficits']==[0,1] and n['requested']==[w,c],'c refused')
    return out
jobs=[]
X=list(range(0,18))+[31,32,33,200]; Y=list(range(0,14))+[31,33]
for op in D['forms'][-7:]+['add','sub','compare']:
    for x in X:
        for y in Y:
            if op=='shl' and y>14: continue
            jobs+=[(op,x,y,'paid'),(op,x,y,'c'),(op,x,y,('work',(x+y)%7))]
with F.ThreadPoolExecutor(4) as pool:
    for r in pool.map(one,jobs):
        need('evaluator',not r,r)
# 6
need('words',not re.search(r'UNDECIDED|:\d+–\d+|\blines? \d',P+M),'line numbers or old words'); need('words',(P.count('(Q1)'),P.count('(Q2)'),P.count('(Q3)'))==(4,2,2) or 'PROPOSED' not in P or '(Q1, no)' in P,[P.count('(Q%d)'%i) for i in(1,2,3)])
for t,n in((P,'EDITION'),(M,'MEMBERS')):
    for a in re.findall(r'\]\(#([^)]+)\)',t): need('links','<a id="%s">'%a in t,(n,a))
print(count); print('jobs',len(jobs)); print(len(bad),'bad',[b for b in bad][:6]); sys.exit(1 if bad else 0)
