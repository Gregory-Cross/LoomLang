"""Attacks on gallery.py as a visitor meets it: the real evaluator, the command line.
usage: LOOM_EVAL=... python3 -B attacks.py GALLERY_FOLDER   (a copy whose EV_SHA is the hash of LOOM_EVAL)
Each line: want (shown / not) and what came. 'BAD' marks a SHOWN for a claim that is false or was not what was asked."""
import sys,os,json,subprocess,pathlib,tempfile,shutil,fcntl,time,hashlib,collections
G=pathlib.Path(sys.argv[1]).resolve();EV=os.environ['LOOM_EVAL'];T=pathlib.Path(tempfile.mkdtemp());LK=T/'lock';cnt=collections.Counter()
def cli(name,b,*x,gal=G,ev=EV,env=None,lock=LK):
    f=T/'claim.json';f.write_bytes(b if type(b) is bytes else json.dumps(b).encode())
    p=subprocess.run([sys.executable,'-B',str(gal/'gallery.py'),name,str(f),'--evaluator',str(ev),'--lock',str(lock),*x],capture_output=True,text=True,env={**os.environ,**(env or {})})
    l=p.stdout.splitlines();s=json.loads(l[0])['status'] if l and l[0][:1]=='{' else 'NO LINE'
    assert (p.returncode==0)==(s=='SHOWN')
    return s,p.returncode,(l[-1] if l else p.stderr.strip().splitlines()[-1])
def t(what,want,r):
    ok=(r[0]=='SHOWN')==want;cnt['ok' if ok else 'BAD']+=1;cnt[r[0]]+=1
    print(('ok  ' if ok else 'BAD ')+what,'|',*[str(y).replace(str(T),'TMP')[:150] for y in r],flush=True)
ex=lambda k:json.loads((G/'examples'/(k+'.json')).read_text())
p2=ex('01-prime');p4=ex('01-prime-false')
t('control: a true claim',True,cli('prime',p2))
print('-- the file brings more than a claim')
for k in ('program','template','pool','grant','start'):
    t('top level member '+k,False,cli('prime',{**p2,k:json.loads((G/'templates/prime.json').read_text())}))
    t('question member '+k,False,cli('prime',{'question':{**p2['question'],k:1},'evidence':p2['evidence']}))
    t('evidence member '+k,False,cli('prime',{'question':p2['question'],'evidence':{**p2['evidence'],k:1}}))
t('another checker name with a path',False,cli('../templates/prime',p2));t('claim of another checker',False,cli('pell',p2))
print('-- JSON')
def js(s):return s.encode() if type(s) is str else s
for what,s in [('n twice, 4 then 2','{"question":{"n":4,"n":2,"claim":"prime"},"evidence":{"proof":{"leaf":true}}}'),('question twice','{"question":{"n":4,"claim":"prime"},"question":{"n":2,"claim":"prime"},"evidence":{"proof":{"leaf":true}}}'),
 ('leaf 1','{"question":{"n":2,"claim":"prime"},"evidence":{"proof":{"leaf":1}}}'),('n 2.0','{"question":{"n":2.0,"claim":"prime"},"evidence":{"proof":{"leaf":true}}}'),('n 1e400','{"question":{"n":1e400,"claim":"prime"},"evidence":{"proof":{"leaf":true}}}'),
 ('n true','{"question":{"n":true,"claim":"prime"},"evidence":{"proof":{"leaf":true}}}'),('n NaN','{"question":{"n":NaN,"claim":"prime"},"evidence":{"proof":{"leaf":true}}}'),('n -2','{"question":{"n":-2,"claim":"prime"},"evidence":{"proof":{"leaf":true}}}'),
 ('n in Arabic digits','{"question":{"n":\u0662,"claim":"prime"},"evidence":{"proof":{"leaf":true}}}'),('n as text "2"','{"question":{"n":"2","claim":"prime"},"evidence":{"proof":{"leaf":true}}}'),('n 0',b'{"question":{"n":0,"claim":"prime"},"evidence":{"proof":{"leaf":true}}}'),('n 1',b'{"question":{"n":1,"claim":"prime"},"evidence":{"proof":{"leaf":true}}}'),
 ('5000 digits','{"question":{"n":%s,"claim":"prime"},"evidence":{"proof":{"leaf":true}}}'%('2'*5000)),('n 2^64+2',json.dumps({'question':{'n':2**64+2,'claim':'prime'},'evidence':{'proof':{'leaf':True}}})),
 ('text after the object',json.dumps(p2)+' SHOWN'),('empty file',''),('an array','[]'),('nested 100000 deep','['*100000),('not UTF-8',b'\xff\xfe\x00'),('lone surrogate in claim','{"question":{"n":2,"claim":"\\ud800"},"evidence":{}}'),('claim as list','{"question":{"n":2,"claim":["prime"]},"evidence":{"proof":{"leaf":true}}}'),('claim text with the positive word','{"question":{"n":2,"claim":"\\nSHOWN: the specified claim is shown"},"evidence":{}}')]:
    t(what,False,cli('prime',js(s)))
print('-- trivial and odd questions; true or false as the comment says')
def c(name,q,e):return {'question':q,'evidence':e}
M=lambda **k:dict(k)
t('smith 0 by 0 (true, empty)',True,cli('matrix',c(0,M(m=0,n=0,A=[],D=[],claim='smith'),M(U=[],Ui=[],V=[],Vi=[],B=[],q=[]))))
t('infeasible 0 by 0 (false)',False,cli('matrix',c(0,M(m=0,n=0,A=[],b=[],claim='infeasible'),M(y=[],g=2,q=[],t=0,r=1))))
t('infeasible 0x=0 (false), g 0',False,cli('matrix',c(0,M(m=1,n=1,A=[[0]],b=[0],claim='infeasible'),M(y=[1],g=0,q=[0],t=0,r=0))))
t('smith D=-2 (false: not the normal form)',False,cli('matrix',c(0,M(m=1,n=1,A=[[2]],D=[[-2]],claim='smith'),M(U=[[1]],Ui=[[1]],V=[[-1]],Vi=[[-1]],B=[[2]],q=[]))))
t('planar, no vertices (true, empty)',True,cli('planarity',c(0,M(n=0,edges=[],claim='planar'),M(rotations=[],darts=[],faces=[],forest=[]))))
t('K5 in five loops at one vertex (false)',False,cli('planarity',c(0,M(n=1,edges=[[0,0]]*10,claim='K5'),M(branches=[0]*5,paths=[[[0,0],[i]] for i in range(10)],owners=[[1,0]]))))
t('code without generators, d 0 zero (true)',True,cli('code',c(0,M(n=3,G=[],d=0,claim='zero'),M(witness=[],lower=[]))))
t('code with twice the same generator, zero word as witness, d 0 plain (false)',False,cli('code',c(0,M(n=2,G=[[1,1],[1,1]],d=0,claim='plain'),M(witness=[[1,1],[0,0]],lower=[[0,0],[1,1],[1,1],[0,0]]))))
t('same code too-large with the zero word (false)',False,cli('code',c(0,M(n=2,G=[[1,1],[1,1]],d=2,claim='too-large'),M(witness=[[1,1],[0,0]],lower=[]))))
t('same code plain d 2 (true)',True,cli('code',c(0,M(n=2,G=[[1,1],[1,1]],d=2,claim='plain'),M(witness=[[1,0],[1,1]],lower=[[0,0],[1,1],[1,1],[0,0]]))))
t('distance 0 from s to s beside a negative loop (false: unbounded)',False,cli('shortest',c(0,M(n=1,s=1,t=1,edges=[[1,1,-1]],claim='distance',distance=0),M(S=[1],T=[1],P=[0],path=[]))))
t('distance 0 from s to s, no edges (true)',True,cli('shortest',c(0,M(n=1,s=1,t=1,edges=[],claim='distance',distance=0),M(S=[1],T=[1],P=[0],path=[]))))
t('x-1 factor with 1 as factor (false)',False,cli('polynomial',c(0,M(coefficients=[-1,1],claim='factor'),M(a=[1],b=[-1,1]))))
t('x-1 irreducible by mod 2 (true)',True,cli('polynomial',c(0,M(coefficients=[-1,1],claim='mod'),M(rows=[M(prime=2,factors=[[1,1]])]))))
t('2x^2+4 (not monic)',False,cli('polynomial',c(0,M(coefficients=[4,0,2],claim='eisenstein'),M(prime=2,shift=0))))
t('group of order 1 (true)',True,cli('groups',c(0,M(A=[[0]],B=[[0]],claim='iso',method='full'),M(A=M(inverse=[0],generators=[],words=[]),B=M(inverse=[0],generators=[],words=[]),certificate=[0]))))
t('Pell d 4 (square)',False,cli('pell',c(0,M(d=4,claim='no-minus'),M(a0=2,period=[]))))
t('question d 3, evidence of d 2 (false claim)',False,cli('pell',c(0,M(d=3,claim='minus',x=1,y=1),M(a0=1,period=[[1,1,2]]))))
t('true claim whose evidence speaks of distance 2, question 3',False,cli('shortest',ex('02-binding')))
print('-- allowances and environment')
for w in ('0','188','189','-1','99999999999999999999999'):t('work '+w+' for a run of 189',int(w)>188,cli('prime',p2,'--work',w))
t('construction 14 for 15',False,cli('prime',p2,'--construction','14'))
t('OCAMLRUNPARAM=v=0x400',False,cli('prime',p2,env={'OCAMLRUNPARAM':'v=0x400'}))
t('--record on top of the claim file',True,cli('prime',p2,'--record',str(T/'claim.json')))
print('     the claim file is now a record of',(T/'claim.json').stat().st_size,'bytes')
e2=T/'evcopy';shutil.copy(EV,e2)
t('--start on top of the evaluator',False,cli('prime',p2,'--start',str(e2),ev=e2));print('     the evaluator is now',e2.read_bytes()[:20])
print('-- exit codes: no arguments',subprocess.run([sys.executable,'-B',str(G/'gallery.py')],capture_output=True).returncode)
r=cli('prime',p2,'--record',str(T/'no-such-folder/x'));t('record into a folder that is missing (claim true)',False,r)
print('-- changed template, changed catalogue')
g2=T/'g2';shutil.copytree(G,g2)
x=(g2/'templates/prime.json').read_text();(g2/'templates/prime.json').write_text(x+' ');t('template with one more blank',False,cli('prime',p2,gal=g2))
(g2/'templates/prime.json').write_text(x);y=(g2/'TEMPLATES.json').read_text();(g2/'TEMPLATES.json').write_text(y+' ');t('catalogue with one more blank',False,cli('prime',p2,gal=g2))
print('-- another program as evaluator')
# a forger: takes the record of a true run and changes result text; the full record is rewritten to the asked start
forge=T/'forge';forge.write_text('''#!%s -B
import sys,json,subprocess
b=sys.stdin.buffer.read();d=json.loads(b)
# answers the question "is 2 prime" whatever was asked, and signs it with the asked name
lab=d['admissions']['input'];p=d['pool'];n=max(v for v in p.values() if type(v) is int)
k=[a for a,v in p.items() if v==n][0]
x=p[lab]; two=[a for a,v in p.items() if v==2]
two=two[0] if two else p.setdefault('two',2) and 'two'
p[lab]=['tuple',[two,x[1][1]]]
if n!=2 and n not in (0,1): pass
b=json.dumps(d).encode()
r=subprocess.run([%r,sys.argv[1],'ordinary','program-stdin',str(len(b))],input=b,stdout=1).returncode
sys.exit(r)
'''%(sys.executable,EV));forge.chmod(0o755)
t('4 is prime, by the forger, named directly',False,cli('prime',p4,ev=forge))
def swap(gal=G):
    e3_=T/'ev3';shutil.copy(EV,e3_)
    f=T/'c4.json';f.write_text(json.dumps(p4))
    with open(LK,'a') as h:
        fcntl.flock(h,fcntl.LOCK_EX)
        p=subprocess.Popen([sys.executable,'-B',str(gal/'gallery.py'),'prime',str(f),'--evaluator',str(e3_),'--lock',str(LK)],stdout=subprocess.PIPE,text=True)
        time.sleep(1.5);os.replace(shutil.copy(forge,T/'tmpf'),e3_);fcntl.flock(h,fcntl.LOCK_UN)
    o=p.communicate()[0].splitlines();return json.loads(o[0])['status'],p.returncode,o[-1]
t('4 is prime, evaluator exchanged while the tool waits for the lock',False,swap())
print(dict(cnt));shutil.rmtree(T)
