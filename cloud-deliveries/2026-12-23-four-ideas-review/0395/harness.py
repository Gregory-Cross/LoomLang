"""Own harness of the reader: builds a start document, runs the real evaluator, returns
the answer read from the public projection and the price from the last committed pair.
Needs the environment variable S (the scratch folder holding w0395, img-e3, img-e4)."""
import json,subprocess,copy,resource,os,re
S=os.environ['S']
D=S+'/w0395/dot-deliveries/2026-12-23-DOT-0395-INTEGERS-ON-THE-DRAFT/'
EXE={'a4-pair':S+'/img-e4/evaluator','a3b-pair':S+'/img-e3/evaluator'}
COUNT={'option':2,'truth':2,'order':3}
def lib(f): return json.load(open(D+f))
def case(ch,j,v): return ('@',ch,j,v)
def Z(x): return case('zrow',0,x) if x>=0 else case('zrow',1,-x-1)
def F(n,d): return (Z(n),d)
def text(v):
    if isinstance(v,int): return str(v)
    if v and v[0]=='@': return '%s.%d(%s)'%(v[1],v[2],text(v[3]))
    return '\u27e8'+','.join(map(text,v))+'\u27e9'
NONE=text(case('option',0,()))
def euclid(a,b):
    """a = q*b + r with 0 <= r < |b|; (0, a) for b = 0. Built on naturals only."""
    if b==0: return 0,a
    A,B=abs(a),abs(b); k=A//B; s=A-k*B
    if a>=0: return (k if b>0 else -k), s
    if s==0: return (-k if b>0 else k), 0
    return (-k-1 if b>0 else k+1), B-s
def document(L,op,args,W=10**12,C=10**12,profile='a4-pair'):
    """main reads the tuple of arguments and calls op; op 'prim:x' is the bare operation."""
    defs=dict(L['program']['definitions'])
    pool=dict(L['pool']); cnt=dict(COUNT); cnt.update(dict(L['declarations'])); memo={}
    back={0:'zero',1:'one',2:'two',3:'three',4:'four',5:'five',6:'six',():'empty'}
    def put(v):
        if v in back: return back[v]
        if v in memo: return memo[v]
        if isinstance(v,int): row=v
        elif v[0]=='@': row=['case',v[1],cnt[v[1]],v[2],put(v[3])]
        else: row=['tuple',[put(x) for x in v]]
        memo[v]=k='q%d'%len(memo); pool[k]=row; return k
    r=put(tuple(args)); n=['zero','one','two','three','four','five']; s={}; xs=[]
    for i in range(len(args)):
        xs.append('g%d'%i); s['g%d'%i]=['get','p%d'%i,'i%d'%i]; s['p%d'%i]=['local','main.input']; s['i%d'%i]=['literal',n[i]]
    s['r']=['prim',op[5:],xs] if op.startswith('prim:') else ['call',op,xs]
    defs['main']={'parameters':['input'],'root':'r','sites':s}
    keep=set();todo=['main']
    while todo:
        x=todo.pop()
        if x in keep: continue
        keep.add(x); d=defs[x]
        for body in ([d] if 'sites' in d else d['rules']): todo+=[a[1] for a in body.get('sites',{}).values() if a[0]=='call']
    return dict(batch='R',start='s',context=dict(admission='A',admission_map='M',build='B',descriptors=dict(canonical='K0',hash='H0',profile=profile),export='b',program='P',schedule='no-external-interruption',scope='serial-root'),
      pool=pool,admissions={'h':r},offered=['h'],grant={'W':W,'C':C},declarations=L['declarations'],program={'definitions':{x:defs[x] for x in keep},'entry':'main'},selection=['main','entry',1],builtin_pool=L['builtin_pool'])
def lim(): resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30))
def run(L,op,args,profile='a4-pair',parts=False,**k):
    b=json.dumps(document(L,op,args,profile=profile,**k)).encode()
    p=subprocess.run([EXE[profile],'R/s','ordinary','program-stdin',str(len(b))],input=b,capture_output=True,timeout=50,preexec_fn=lim)
    if p.returncode or p.stderr: raise SystemExit('evaluator refused %s %s: %s'%(op,args,(p.stderr or p.stdout)[:400]))
    ls=p.stdout.splitlines(); last=json.loads(ls[-1]); pay=json.loads(ls[-2])
    if last.get('kind')!='public-projection': return (last.get('kind'),None,None)
    out=(str(last['projection']['result']),)+tuple(pay['committed_pair'])
    if not parts: return out
    d={}
    for l in ls[:-1]:
        e=json.loads(l)
        if e.get('kind')=='private-event':
            w,c=e['event_debit']; o=d.setdefault(e['event'],[0,0,0]); o[0]+=1;o[1]+=w;o[2]+=c
    return out+(d,)
class Tally:
    def __init__(s): s.n=0;s.bad=[];s.kinds={}
    def see(s,label,got,want,kind='all'):
        s.n+=1;s.kinds[kind]=s.kinds.get(kind,0)+1
        if got!=want: s.bad.append((label,got,want))
    def show(s,name): print('%s: %d compared, %d differ'%(name,s.n,len(s.bad)),dict(s.kinds)); [print('   DIFF',b) for b in s.bad[:5]]
