import json,pathlib,subprocess,tempfile,fcntl,hashlib,resource,time
r=pathlib.Path.cwd();p=r/'q0382-reader';exe=r/'workshop-base356/build/evaluator';assert hashlib.sha256(exe.read_bytes()).hexdigest()=='c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad'
main=dict(parameters=['x'],root='body',sites={'body':['call','f',['a']],'a':['local','main.x']})
pool={'zero':0,'seven':7,'empty':['tuple',[]],'none':['case','option',2,0,'empty'],'yes':['case','option',2,1,'seven'],'nested':['case','option',2,1,'yes']}
var=lambda x:['var',x]
con=lambda j,sub:['con','option',j,sub]
def rule(pat,body):return dict(patterns=[pat],body=body)
def D(rules,sites):return dict(parameters=['p'],rules=rules,sites=sites)
def doc(name,key,f):
 return dict(batch='DOT0382-reader',start=name,context=dict(admission='A',admission_map='M',build='B',descriptors=dict(canonical='K0',hash='H0',profile='a3b-pair'),export='b',program='overlap',schedule='no-external-interruption',scope='serial-root'),pool=pool,admissions={'input':key},offered=['input'],grant={'W':100,'C':100},declarations=[],program={'entry':'main','definitions':{'main':main,'f':f}},selection=['main','body',1],builtin_pool=[])
a=con(1,[var('v')]);b=var('w');c=con(0,[]);deep=con(1,[con(1,[var('w')])])
cases=[('specific-first',doc('specific-first','yes',D([rule(a,'specific'),rule(b,'fallback')],{'specific':['local','f.r0.v'],'fallback':['literal','zero']})),7,0,[4,0]),('catchall-first',doc('catchall-first','yes',D([rule(b,'fallback'),rule(a,'specific')],{'specific':['local','f.r1.v'],'fallback':['literal','zero']})),0,0,[4,0]),('first-rejected',doc('first-rejected','yes',D([rule(c,'nonebody'),rule(a,'yesbody'),rule(b,'other')],{'nonebody':['literal','zero'],'yesbody':['local','f.r1.v'],'other':['literal','zero']})),7,1,[4,0]),('nested-overlap',doc('nested-overlap','nested',D([rule(a,'outer'),rule(deep,'inside')],{'outer':['local','f.r0.v'],'inside':['local','f.r1.w']})),'option.1(7)',0,[4,0]),('unmatched',doc('unmatched','seven',D([rule(c,'nonea'),rule(c,'noneb')],{'nonea':['literal','zero'],'noneb':['literal','zero']})),None,None,[3,0])]
def cap():resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30));resource.setrlimit(resource.RLIMIT_FSIZE,(8000000,8000000))
for n,d,v,sel,paid in cases:(p/(n+'.json')).write_bytes(json.dumps(d,separators=(',',':')).encode())
(p/'INPUTS.sha256').write_text(''.join(hashlib.sha256((p/(n+'.json')).read_bytes()).hexdigest()+'  '+n+'.json\n' for n,*_ in cases))
for name,d,expect,chosen,expectedpaid in cases:
 raw=(p/(name+'.json')).read_bytes()
 with open(r/'loom-workshop-r5/build.lock','r') as l,tempfile.TemporaryFile() as o,tempfile.TemporaryFile() as e:
  fcntl.flock(l,fcntl.LOCK_EX);t=time.monotonic()
  try:rc=subprocess.run([str(exe),d['batch']+'/'+d['start'],'ordinary','program-stdin',str(len(raw))],input=raw,stdout=o,stderr=e,timeout=12,preexec_fn=cap).returncode
  except subprocess.TimeoutExpired:rc='timeout'
  o.seek(0);out=o.read();e.seek(0);err=e.read();fcntl.flock(l,fcntl.LOCK_UN)
 lines=[json.loads(x) for x in out.split(b'\n') if x] if rc==0 else []
 proj=next((x.get('projection') for x in reversed(lines) if x.get('kind')=='public-projection'),{})
 pri=[x for x in lines if x.get('kind')=='private-event'];paid=pri[-1].get('committed_pair') if pri else None
 rulelines=[x for x in lines if x.get('kind') in ('rule-selection','rule-select','rule-match') or 'rejected' in x or 'selected' in x and 'RuleSelection'==x.get('phase')]
 print(json.dumps(dict(name=name,rc=rc,projection=proj,paid=paid,expected=expect,expected_selected=chosen,match=rc==0 and (proj.get('result')==expect if expect is not None else 'failure' in proj) and paid==expectedpaid,rulelines=rulelines,bytes=len(out),sha=hashlib.sha256(out).hexdigest(),stderr=err.decode('utf8','replace'),seconds=round(time.monotonic()-t,6)),ensure_ascii=False),flush=True)
