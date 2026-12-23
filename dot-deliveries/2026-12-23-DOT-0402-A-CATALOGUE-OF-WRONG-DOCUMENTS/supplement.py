"""Separate frozen repair/transport and independent reader pass."""
import copy,hashlib,json,pathlib,subprocess,tempfile,time,sys,fcntl
import runner
P=pathlib.Path(__file__).resolve().parent
cat=json.loads((P/'catalogue.json').read_text());g=cat['good'];cases=[]
def put(i,d,e,why):cases.append((i,runner.wire(d),d,e,why,None,None))
def raw(i,b,d,e,why,k=None,length=None):cases.append((i,b,d,e,why,k,length))
base=g['E3'];b=runner.wire(base)
for label,old,new in [('utf8-cont','CAT',b'C\xc3AT'),('utf8-overlong','CAT',b'C\xc0\xafT'),('utf8-surrogate','CAT',b'C\xed\xa0\x80T'),('utf8-range','CAT',b'C\xf4\x90\x80\x80T'),('bom','"batch"',b'\xef\xbb\xbf"batch"')]:
    raw(label,b.replace(old.encode(),new,1),base,'TOOL','strict scalar UTF-8 / lexical document start')
for label,data in [('space',b' \t\r\n'+b+b' \t\r\n'),('empty-string',b.replace(b'"CAT"',b'""',1)),('normalization',b.replace(b'"CAT"',b'"e\xcc\x81"',1))]:
    doc=json.loads(data);raw(label,data,doc,'RUN','legal exact strings or whitespace')
for label,ln in [('frame-short',len(b)-1),('frame-long',len(b)+1),('frame-leading-zero','0'+str(len(b))),('frame-signed','+'+str(len(b)))]:
    raw(label,b,base,'TOOL','counted input exactly canonical decimal length',length=ln)
raw('key-mismatch',b,base,'TOOL','key differs from batch/start',k='CAT/no')
# Clean single subtree mutations correcting original ambiguities.
d=copy.deepcopy(g['CASE']);d['program']['definitions']['d']['sites']['b']=['local','d.r.b0'];put('branch-scope-local',d,'TOOL','else cannot see branch binder')
d=copy.deepcopy(g['RULE']);d['program']['definitions']['f']={'parameters':['p','q'],'sites':{},'rules':[]};put('empty-rule-isolated',d,'PRE:empty-rule-definition','replace entire definition so no disconnected site; one subtree, not one scalar')
# Valid site-name sisters with dangling root avoided using a whole definition change.
for name,label in [('a.b','dot'),('','empty'),('entry','entry')]:
    d=copy.deepcopy(base);d['program']['definitions']['d']={'parameters':['p'],'sites':{name:['local','d.p']},'root':name}
    put('site-name-'+label,d,'TOOL','site name restriction; rename reference with site together (one definition replacement, not scalar)')
# No unrooted choice-ground: same invalid descriptor but not reachable by root.
d=copy.deepcopy(g['POOL']);d['builtin_pool']=[];d['pool']['c'][2]=3;put('unrooted-bad-descriptor-legal',d,'RUN','legal unique acyclic unrooted case descriptor unused; sister has invalid rooted descriptor')
# One branch omission with no disconnected site using compact clean branch definition.
d=copy.deepcopy(g['CASE']);d['program']['definitions']['d']['sites']['r'][4]=None;del d['program']['definitions']['d']['sites']['b'];put('incomplete-coverage-isolated',d,'PRE:incomplete-case-coverage','remove else and its site; one coherent tree rewrite')
# Repeated absent root is allowed; count a fault along each separate path.
d=copy.deepcopy(g['POOL']);d['builtin_pool']=['c','c'];put('root-repeat-legal',d,'RUN','duplicate reserved root allowed')
d['pool']['c'][2]=3;put('root-repeat-two-grounds',d,'TOOL','two grounds intentional root multiplicity')
# Deep valid unused constructor pattern near lexical depth limit.
def depth(v):return 1+max(map(depth,v.values() if isinstance(v,dict) else v),default=0) if isinstance(v,(dict,list)) else 0
def deep(n):
    d=copy.deepcopy(base);d['declarations']={'foo':1};p=['var','x']
    for _ in range(n):p=['con','foo',0,[p]]
    d['program']['definitions']['f']={'parameters':['p'],'sites':{'r':['literal','z']},'rules':[{'patterns':[p],'body':'r'}]}
    return d
n=max(i for i in range(30) if depth(deep(i))<=64)
for i in (n,n+1):
    d=deep(i);put('depth-'+str(depth(d)),d,'RUN' if i==n else 'TOOL','64 open containers max; add one constructor layer')
def execute(exe,b,d,obs,override,length):
    if length is None:return runner.one(exe,b,d,obs,override)
    with tempfile.TemporaryFile() as o,tempfile.TemporaryFile() as e:
        r=subprocess.run([exe,override or runner.key(d),obs,'program-stdin',str(length)],input=b,stdout=o,stderr=e,preexec_fn=runner.caps,timeout=5)
        o.seek(0);x=o.read();e.seek(0);y=e.read()
    return {'status':'TOOL' if r.returncode==2 and not x and y else 'INCOMPLETE','exit':r.returncode,'stdout_bytes':len(x),'stderr':y.decode('utf8','replace')}
if __name__=='__main__':
    exe=str(pathlib.Path(sys.argv[1]).resolve());lock=sys.argv[2];out=pathlib.Path(sys.argv[3])
    with open(lock,'a') as lk:
        fcntl.flock(lk,fcntl.LOCK_EX)
        for i,b,d,e,why,k,length in cases:
            for obs in ('ordinary','linked-exact'):
                r=execute(exe,b,d,obs,k,length);r.update(id=i,observer=obs,expected=e,why=why,input_hex=b.hex(),argv_key=k or runner.key(d),argv_length=str(len(b) if length is None else length))
                print(json.dumps(r,ensure_ascii=False,separators=(',',':')))
        # Source page reader frozen independently; malformed lexical docs retain original bytes.
        for f in sorted(out.glob('*.json')):
            b=f.read_bytes();d=json.loads((out/'good.json').read_bytes())
            for obs in ('ordinary','linked-exact'):
                r=runner.one(exe,b,d,obs);r.update(id='READER-'+f.stem,observer=obs,input_sha256=hashlib.sha256(b).hexdigest());print(json.dumps(r,ensure_ascii=False,separators=(',',':')))
