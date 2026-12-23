"""Reviewer's helpers: PROGRAM.json -> flat table, start documents, gate list. Paths: S and AUTH may be overridden by env."""
import json,os,sys,subprocess
S=os.environ.get('SCR','/tmp/claude-0/-home-user-LoomLang/8f51fb39-69cd-5532-8587-22caafb8346c/scratchpad')
AUTH=os.environ.get('AUTH',S+'/work/0359/A')
WORK=S+'/work/0359'
sys.path.insert(0,S+'/ev')
PROG=json.load(open(AUTH+'/PROGRAM.json'))
CONST={"empty":(),"zero":0,"one":1,"two":2,"three":3,"four":4,"five":5,"six":6,"nine":9,"ten":10,"none":('option',0,()),"false":('truth',0,()),"true":('truth',1,()),
 "pairs5":tuple((i,j) for i in range(5) for j in range(i+1,5)),"pairs33":tuple((i,j) for i in range(3) for j in range(3,6))}
class C(tuple):
    """case value C((name,tag,payload))"""
def tx(v):
    if isinstance(v,C): return '{ %s %d %s }'%(v[0],v[1],tx(v[2]))
    if isinstance(v,(tuple,list)): return '( '+''.join(tx(a)+' ' for a in v)+')'
    return str(v)
for k in ('none','false','true'): CONST[k]=C(CONST[k])
DN=list(PROG['definitions']); DI={n:i for i,n in enumerate(DN)}; LN=list(CONST)
OPS=dict(local=0,literal=1,let=2,call=3,tuple=4,case=5,case_of=6,length=7,get=8)
PO=dict(add=9,sub=10,compare=11)
def table(prog=PROG):
    out=[str(len(LN))]
    for n in LN:
        t=tx(CONST[n]).split(); out.append(f'{n} {len(t)} '+' '.join(t))
    out.append(f"{len(DN)} {DI[prog['entry']]}")
    for n in DN:
        d=prog['definitions'][n]; slots={f'{n}.{p}':i for i,p in enumerate(d['parameters'])}
        ids=list(d['sites']); si={s:i for i,s in enumerate(ids)}
        for s,x in d['sites'].items():
            if x[0]=='let': slots.setdefault(f'{n}.{s}',len(slots))
            if x[0]=='case_of':
                for t,_ in x[3]: slots.setdefault(f'{n}.{s}.b{t}',len(slots))
        out.append(f"{n} {len(d['parameters'])} {len(slots)} {si[d['root']]} {len(ids)}")
        for s in ids:
            x=d['sites'][s];op=x[0];a='0';b=0;sl=0;k=[];arms=[]
            if op=='local': sl=slots[x[1]]
            elif op=='literal': a=str(LN.index(x[1]))
            elif op=='let': a=str(si[x[1]]);b=si[x[2]];sl=slots[f'{n}.{s}']
            elif op=='call': a=str(DI[x[1]]);k=[si[q] for q in x[2]]
            elif op=='tuple': k=[si[q] for q in x[1]]
            elif op=='case': a=x[1];b=x[2];k=[si[x[3]]]
            elif op=='case_of':
                a=x[2];k=[si[x[1]]];assert x[4] is None;arms=[(t,si[q],slots[f'{n}.{s}.b{t}']) for t,q in x[3]]
            elif op=='length': k=[si[x[1]]]
            elif op=='get': k=[si[x[1]],si[x[2]]]
            code=PO[x[1]] if op=='prim' else OPS[op]
            if op=='prim': k=[si[q] for q in x[2]]
            out.append(f"{code} {a} {b} {sl} {len(k)} {' '.join(map(str,k))} {len(arms)} {' '.join('%d %d %d'%q for q in arms)}")
    return '\n'.join(out)+'\n'
class Eng:
    def __init__(s,exe=None,prog=PROG,tab=None):
        exe=exe or WORK+'/engine'; tab=tab or WORK+'/prog.%d.tab'%os.getpid(); open(tab,'w').write(table(prog))
        s.p=subprocess.Popen([exe,tab],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,bufsize=1<<20)
    def cmd(s,l): s.p.stdin.write(l+'\n')
    def mut(s,d=None,site=None,arm=1):
        s.cmd('mut -1 -1 0' if d is None else 'mut %d %d %d'%(DI[d],list(PROG['definitions'][d]['sites']).index(site),arm))
    def run(s,v):
        s.cmd('run '+(v if type(v) is str else tx(v)));s.p.stdin.flush();return rd(s.p.stdout.readline())
    def many(s,vs):
        r=[]
        for i in range(0,len(vs),20):
            for v in vs[i:i+20]: s.cmd('run '+tx(v))
            s.p.stdin.flush(); r+=[rd(s.p.stdout.readline()) for _ in vs[i:i+20]]
        return r
    def lazy(s,v,mp=5,ml=10**12):
        s.cmd(f'lazy {mp} {ml} '+(v if type(v) is str else tx(v)));s.p.stdin.flush();acc=[]
        while True:
            l=s.p.stdout.readline().strip()
            if l=='end':break
            if l.startswith('acc '):acc.append(l[4:])
            else: summ=l
        h,_,t=summ.partition(';');h=h.split();import re
        return dict(zip(h[::2],map(int,h[1::2])),out={a:int(b) for a,b in re.findall(r'\[([^\]]*)\]=(\d+)',t)},acc=acc)
def rd(l):
    p=l.split(None,4);return dict(st=p[0],W=int(p[1]),C=int(p[2]),E=int(p[3]),out=p[4].strip() if len(p)>4 else None)
def ok(r): return r['out'] and r['out'].startswith('{ planar') and r['out'][9]
def doc(v,W=10**8,Cg=10**8,prog=PROG,name='x'):
    pool={};seen={}
    def adm(x,l=None):
        key=(type(x) is C,x)
        if key in seen:return seen[key]
        if isinstance(x,C): row=['case',x[0],{"planar":3,"option":2,"truth":2,"order":3}[x[0]],x[1],adm(x[2])]
        elif isinstance(x,tuple): row=['tuple',[adm(a) for a in x]]
        else: row=x
        n=l or 'v%05d'%len(pool); pool[n]=row; seen[key]=n; return n
    for k in CONST: adm(CONST[k],k)
    r=adm(v)
    return {"batch":"REV-0359","start":name,"context":{"admission":"candidate-admission","admission_map":"candidate-map","build":"review","descriptors":{"canonical":"E3-old-wire-trial","hash":"e72c0d21614c333e4a4f9c92c7f45d6eea9b1cce69246ea524d5b57d4b45e72e","profile":"a3b-pair"},"export":"b","program":"planarity-certificate","schedule":"no-external-interruption","scope":"serial-root"},"pool":pool,"admissions":{"H0":r},"offered":["H0"],"grant":{"W":W,"C":Cg},"declarations":[["planar",3]],"program":prog,"selection":["check","entry",1],"builtin_pool":["empty","none"]}
def J(x): # author's PANEL input form -> my value
    if isinstance(x,dict): n,t,a=x['case'];return C((n,t,J(a)))
    if isinstance(x,list): return tuple(map(J,x))
    return x
