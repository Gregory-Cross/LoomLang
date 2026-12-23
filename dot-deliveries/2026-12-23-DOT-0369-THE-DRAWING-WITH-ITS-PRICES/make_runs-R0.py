"""Own ten current E3 starts plus long run; no external process beyond pinned evaluator."""
import json,sys,subprocess,resource,hashlib,pathlib,fcntl,time
P=pathlib.Path(sys.argv[1]);ev=pathlib.Path(sys.argv[2]);lock=pathlib.Path(sys.argv[3]);assert hashlib.sha256(ev.read_bytes()).hexdigest()=='c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad'
def definition(sites,root='r',param='x'):return dict(parameters=[param],root=root,sites=sites)
def plain(sites):return {'main':definition(sites)}
def make(name,defs,W=100,C=100,pool=None,offer='seven',selection=None,obs='ordinary'):
 p={'empty':['tuple',[]],'none':['case','option',2,0,'empty'],'zero':0,'one':1,'five':5,'seven':7};p.update(pool or {})
 return ({'batch':'DOT0369','start':name,'context':{'admission':'demo','admission_map':'map','build':'linux','descriptors':{'canonical':'K','hash':'H','profile':'a3b-pair'},'export':'b','program':name,'schedule':'no-external-interruption','scope':'serial-root'},'builtin_pool':['empty','none'],'pool':p,'admissions':{'input':offer},'offered':['input'],'grant':dict(W=W,**({'C':C} if C is not None else {})),'declarations':[],'program':{'entry':'main','definitions':defs},'selection':selection or ['main','entry',1]},obs)
add=plain({'r':['tuple',['a','b']], 'a':['prim','add',['x1','c1']], 'x1':['local','main.x'],'c1':['literal','five'],'b':['prim','add',['x2','c2']],'x2':['local','main.x'],'c2':['literal','five']})
form=plain({'r':['case','option',1,'t'],'t':['tuple',['x','c']],'x':['local','main.x'],'c':['literal','five']})
simple=plain({'r':['prim','add',['x','c']],'x':['local','main.x'],'c':['literal','five']})
invoke=definition({'r':['call','f',['x']],'x':['local','main.x']})
f={'parameters':['v'],'rules':[{'patterns':[['con','option',1,[['var','z']]]],'body':'k'}], 'sites':{'k':['local','f.r0.z']}}
case=plain({'r':['case_of','s','option',[[0,'e'],[1,'b']],None],'s':['local','main.x'],'e':['literal','zero'],'b':['local','main.r.b1']})
loop=plain({'r':['case_of','cmp','order',[[0,'k'],[1,'k2'],[2,'call']],None],'cmp':['prim','compare',['x1','z']],'x1':['local','main.x'],'z':['literal','zero'],'k':['literal','zero'],'k2':['literal','zero'],'call':['call','main',['sub']],'sub':['prim','sub',['x2','one']],'x2':['local','main.x'],'one':['literal','one']})
cases=[
 make('01-repeat-add',add,200,40,selection=['main','b',1],obs='linked-exact'),
 make('02-new-tuple-case',form,30,20),
 make('03-work-cut',simple,3,20),
 make('04-construction-cut',form,30,2),
 make('05-refusal',simple,100,None),
 make('06-no-matching-rule',{'main':invoke,'f':f},10,0),
 make('07-rule-fits',{'main':invoke,'f':f},15,0,pool={'some':['case','option',2,1,'seven']},offer='some'),
 make('08-jump',loop,200,100,offer='one'),
 make('09-analysis',case,15,0,pool={'some':['case','option',2,1,'seven']},offer='some'),
 make('10-zero-paid',simple,0,0),
 make('11-thousand',loop,100000,100000,pool={'big':160},offer='big')]
def cap():
 resource.setrlimit(resource.RLIMIT_AS,(2**30,2**30));resource.setrlimit(resource.RLIMIT_FSIZE,(32*2**20,32*2**20))
for d,obs in cases:
 key=d['start'];raw=json.dumps(d,ensure_ascii=False,separators=(',',':')).encode()
 (P/'work/starts'/f'{key}.json').write_bytes(raw)
 f=P/'work/records'/f'{key}.jsonl';err=f.with_suffix('.err');st=time.monotonic()
 with lock.open('a') as lk:
  fcntl.flock(lk,fcntl.LOCK_EX)
  try:
   with f.open('wb') as o,err.open('wb') as e:
    try:r=subprocess.run([str(ev.resolve()),d['batch']+'/'+key,obs,'program-stdin',str(len(raw))],input=raw,stdout=o,stderr=e,timeout=5,preexec_fn=cap);rc=r.returncode
    except subprocess.TimeoutExpired:rc='timeout'
  finally:fcntl.flock(lk,fcntl.LOCK_UN)
 b=f.read_bytes()
 print(json.dumps(dict(name=key,observer=obs,exit=rc,bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),input_sha256=hashlib.sha256(raw).hexdigest(),lines=b.count(b'\n'),stderr=err.read_text(errors='replace'),seconds=round(time.monotonic()-st,6))),flush=True)
