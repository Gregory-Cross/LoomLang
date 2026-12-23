"""Own tests of gallery.py: questions outside the domain, evidence of a wrong kind, changed records, tool faults.
usage: LOOM_EVAL=... python3 -B own_tests.py GALLERY_FOLDER ; prints every miss, then the counts; exit 1 on a miss."""
import sys,os,json,pathlib,copy,tempfile,collections
G=pathlib.Path(sys.argv[1]).resolve();sys.path.insert(0,str(G));import gallery as g
EV=os.environ['LOOM_EVAL'];T=pathlib.Path(tempfile.mkdtemp());bad=[];cnt=collections.Counter()
def t(what,want,got):
    cnt[got]+=1
    if want!=got:bad.append(what);print('MISS',what,'| want',want,'| got',got,flush=True)
ex=lambda k:g.load((G/'examples'/(k+'.json')).read_bytes())
def run(n,d,**k):
    try:return g.run(n,d,EV,T/'lock',**k)['status']
    except Exception as e:return 'CRASH '+type(e).__name__
N,X,U,Y='NOT_A_QUESTION','NOT_SHOWN','UNKNOWN','SHOWN'
def q(n,k,want,/,**ch):
    d=copy.deepcopy(ex(k));d['question'].update(ch);t(f'{k} {ch}',want,run(n,d))
def e(n,k,want,/,**ch):
    d=copy.deepcopy(ex(k));d['evidence'].update(ch);t(f'{k} evidence {ch}',want,run(n,d))
for x in (0,1,-1,True,2.0,'2',None,[2]):q('prime','01-prime',N,n=x)
q('prime','01-prime',N,claim='square');q('prime','01-prime',N,more=1);q('prime','01-composite',N,n=1)
for ch in (dict(s=0),dict(t=3),dict(claim='x'),dict(edges=[[1,3,2]]),dict(edges=[[0,2,2]]),dict(edges=[[1,2]]),dict(edges={}),dict(edges=[[1,2,True]]),dict(distance='2'),dict(distance=2.0)):q('shortest','02-distance',N,**ch)
for ch in (dict(d=1),dict(d=0),dict(d=4),dict(d=9),dict(claim='x'),dict(x=0),dict(y=0),dict(x=-3)):q('pell','03-pell',N,**ch)
q('pell','03-no-minus',N,d=4);q('pell','03-no-minus',N,d=1)
for ch in (dict(m=2),dict(n=2),dict(A=[[2,0]]),dict(D=[[2],[0]]),dict(D=[]),dict(A=[[True]]),dict(A=2),dict(claim='x')):q('matrix','04-smith',N,**ch)
for ch in (dict(b=[]),dict(b=[1,0]),dict(m=0),dict(claim='x')):q('matrix','04-obstruction',N,**ch)
for ch in (dict(claim='x'),dict(edges=[[0,1],[1,2],[2,3]]),dict(edges=[[0,1,1]]),dict(n=2)):q('planarity','05-planar',N,**ch)
for ch in (dict(coefficients=[2,0,2]),dict(coefficients=[1]),dict(coefficients=[]),dict(claim='x'),dict(coefficients=[2,0,1,0])):q('polynomial','06-eisenstein',N,**ch)
for ch in (dict(G=[[1,1]]),dict(G=[[1,1,2]]),dict(d=0),dict(claim='x'),dict(n=2),dict(d=-1)):q('code','07-code',N,**ch)
q('code','07-code-zero',N,d=1)
for ch in (dict(A=[],B=[]),dict(A=[[0]]),dict(B=[[0,1],[1,2]]),dict(A=[[0,1],[1]]),dict(method='fast'),dict(claim='same'),dict(A=5)):q('groups','08-group',N,**ch)
t('unknown checker',N,run('primes',ex('01-prime')))
for d in ([],5,{},{'evidence':{}},{**ex('01-prime'),'program':{}}):t(f'envelope {str(d)[:40]}',N,run('prime',d))
t('evidence left out',X,run('prime',{'question':ex('01-prime')['question']}))
e('prime','01-prime',X,proof={'leaf':1});e('prime','01-prime',X,proof={'leaf':False});e('prime','01-prime',X,more=1);e('prime','01-prime',X,proof=[]);e('prime','01-composite',X,factors=[3,True]);e('prime','01-composite',X,factors=[-3,-3])
e('shortest','02-distance',X,S=[1,True]);e('shortest','02-distance',X,P=[0,2.0]);e('shortest','02-distance',X,path={});e('code','07-code',X,witness=[[1],[1,1,-1]])
for n,k in (('prime','01-prime'),('matrix','04-smith'),('shortest','02-distance')):
    t(k+' healthy',Y,run(n,ex(k)));t(k+' cut',U,run(n,ex(k),w=50))
t('distance 2 shown, 3 asked',U,run('shortest',ex('02-binding')))
def raises(what,f):
    try:f()
    except (ValueError,RecursionError,OSError):return
    bad.append(what);print('MISS',what,'is let through')
raises('member twice',lambda:g.load(b'{"a":1,"a":2}'));raises('NaN',lambda:g.load(b'[NaN]'));raises('8 MB',lambda:g.load(b' '*8_000_001+b'1'))
sv=g.CAT_SHA;g.CAT_SHA='0'*64;t('catalogue hash',U,run('prime',ex('01-prime')));g.CAT_SHA=sv
sv=g.P;import shutil;(T/'p').mkdir();shutil.copytree(G/'templates',T/'p/templates');shutil.copy(G/'TEMPLATES.json',T/'p')
f=T/'p/templates/prime.json';f.write_bytes(f.read_bytes()+b' ');g.P=T/'p';t('template hash',U,run('prime',ex('01-prime')));g.P=sv
fake=T/'fake';shutil.copy(EV,fake);fake.open('ab').write(b'\0');
t('evaluator with one more byte',U,g.run('prime',ex('01-prime'),fake,T/'lock')['status'])
# ---- records
def rec(n,k,w=10**6,c=10**6):
    d=ex(k);r=T/'r';g.run(n,d,EV,T/'lock',w,c,record=r);doc,x=g.make_start(n,d,w,c);return doc,x,r.read_bytes()
doc,want,b=rec('prime','01-composite');R=[json.loads(l) for l in b.splitlines()]
dn,wn,bn=rec('prime','01-prime-false');ds,ws,bs=rec('prime','01-composite',w=100)
def val(what,rows,d=doc,x=want,raw=None):
    s=raw if raw is not None else b'\n'.join(g.raw(r) for r in rows)+b'\n'
    try:st=g.validate_record(s,d,x)[0]
    except (ValueError,TypeError,KeyError,IndexError,RecursionError):st='refused'
    t('record: '+what,'refused',st)
try:t('record: healthy',Y,g.validate_record(b,doc,want)[0])
except ValueError:t('record: healthy',Y,'refused')
def mu(what,f,rows=R,d=doc,x=want):
    r=copy.deepcopy(rows)
    if f(r) is not None:raise AssertionError
    val(what,r,d,x)
ev=[i for i,r in enumerate(R) if r['kind']=='private-event'];st=[i for i,r in enumerate(R) if r['kind']=='private-structure']
i=ev[len(ev)//2];j=st[len(st)//2];fo=[k for k in ev for f in R[k]['fragments'] if f['phase']=='Commit' and isinstance(f['publication'].get('reference'),list) and f['publication']['reference'][0]=='formed' and f['publication'].get('interned') is False][0]
def se(k,*p):
    def f(r,v=p[-1]):
        x=r[k]
        for y in p[:-2]:x=x[y]
        x[p[-2]]=v
    return f
val('no last line feed',None,raw=b[:-1]);val('empty',None,raw=b'\n')
mu('no projection',lambda r:r.pop() and None);mu('only the projection',lambda r:r.__delitem__(slice(0,-1)))
mu('other start in one line',se(i,'start','x'));mu('other observer',se(i,'observer','linked'));mu('batch',se(-1,'batch','x'))
mu('failure beside result',se(-1,'projection','failure','x'));mu('selected_debit',se(-1,'projection','selected_debit',[1,0]));mu('public action',se(-1,'projection','public_actions',[1]));mu('later state',se(-1,'projection','later_readable_state',{'a':1}))
mu('unknown kind',se(i,'kind','note'))
for k,v in (('program','x'),('entry','x'),('grant',{'W':1,'C':1}),('admitted_input','x'),('selection',[]),('descriptors',{})):
    def f(r,k=k,v=v):
        for y in r[:-1]:y['start_context'][k]=v
    mu('context everywhere: '+k,f)
mu('context changed in one line',se(i,'start_context','schedule','x'))
mu('structure balance',se(j,'available',[1,1]));mu('structure prefix',se(j,'committed_prefix',0))
for k,v in (('initial',[1,1]),('balances_before',[1,1]),('committed_prefix_before',0),('requested',[0,0]),('settled',[1,1]),('committed_prefix_after',0),('committed_pair',[0,0])):mu('event '+k,se(i,k,v))
mu('debit of kind truth value',lambda r:r[ev[0]].update(event_debit=[True,False]));mu('debit negative',se(i,'event_debit',[-1,0]));mu('debit of three',lambda r:r[i]['event_debit'].append(0))
mu('empty terminal',se(i,'terminal',{}));mu('stop only, still a commit',se(i,'terminal',{'stop':{}}));mu('stop with commit in the middle',lambda r:r[i]['terminal'].update(stop={}));mu('last event also stop',lambda r:r[ev[-1]]['terminal'].update(stop={}))
mu('two commits',lambda r:r[i]['fragments'].append(copy.deepcopy(r[i]['fragments'][-1])));mu('commit without fragment',lambda r:r[i].update(fragments=[]))
mu('commit ordinal',lambda r:r[i]['terminal']['commit'].update(commit_ordinal=99999))
def form(r):
    for f in r[fo]['fragments']:
        if f['phase']=='Commit':f['publication']['reference'][1]=77
mu('formation name',form)
mu('first event not entry',se(0,'event','call'))
mu('one paid event left out',lambda r:r.pop(i) and None)
mu('no accesses',se(-1,'private_projection_accesses',[]));mu('access of another value',lambda r:r[-1]['private_projection_accesses'][0].update(reference='empty'))
RN=[json.loads(l) for l in bn.splitlines()];mu('false run, text made positive',se(-1,'projection','result',wn),RN,dn,wn)
RS=[json.loads(l) for l in bs.splitlines()]
def cutp(r):r[-1]['projection'].pop('stop');r[-1]['projection']['result']=ws;r[-1]['private_projection_accesses']=copy.deepcopy(R[-1]['private_projection_accesses'])
mu('stopped run with a positive projection',cutp,RS,ds,ws)
mu('unpaid stop with a charge',lambda r:[y for y in r if y['kind']=='private-event'][-1].update(event_debit=[1,0]),RS,ds,ws)
# construction stops are genuine records: the pair must be reported
r=g.run('prime',ex('01-prime'),EV,T/'lock',c=14)
if 'price' not in r:print('KNOWN genuine construction stop called:',r['message'])
print('own tests: misses',len(bad),dict(cnt));shutil.rmtree(T);sys.exit(bool(bad))
