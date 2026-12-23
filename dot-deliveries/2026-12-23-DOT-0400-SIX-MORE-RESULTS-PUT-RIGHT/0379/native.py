import pathlib,json,subprocess,fcntl,resource,time,hashlib,base64,gzip,importlib.util
from notation import *
P=pathlib.Path(__file__).parent;Q=P.parent
A=next((Q/'inputs/dot-deliveries').glob('*0374*'));spec=importlib.util.spec_from_file_location('old',A/'notation.py');old=importlib.util.module_from_spec(spec);spec.loader.exec_module(old)
def cap():
 resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30));resource.setrlimit(resource.RLIMIT_FSIZE,(8000000,8000000))
exe=Q.parent/'workshop-base356/build/evaluator';lock=Q.parent/'loom-workshop-r5/build.lock';assert sha(exe.read_bytes())=='c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad'
scens=[('P1','p1-ample',None,3,[31,2],None),('P1','p1-cut',(3,5),None,[3,0],'main.sum'),('P1','p1-exact',(31,2),3,[31,2],None),('P2','p2',None,2,[27,2],None),('P3','p3',None,0,[80,5],None),('P4','p4',None,1,[15,3],None),('P4-planted','p4-planted',None,4,[15,3],None),('P5','p5',None,'prime.0(⟨⟩)',[189,15],None),('P5','p5-cut',(2,10),None,[2,0],'check.s3'),('P5','p5-next',(5,10),None,[5,2],'check.s5')]
modes=[('explicit','loom',lambda s:old.parse(s,graph_only=True)[0]),('nested','nested',parse_nested),('compact','compact',parse_compact)]
(P/'native-captures').mkdir(exist_ok=True)
def archive(name,b):
 z=gzip.compress(b,mtime=0);parts=[]
 for i in range(0,len(z),65000):
  n=f'native-captures/{name}-{i//65000:02}.gz.b64';(P/n).write_bytes(base64.b64encode(z[i:i+65000])+b'\n');parts.append(n)
 return {'bytes':len(b),'sha256':sha(b),'gzip_sha256':sha(z),'parts':parts}
with open(P/'NATIVE.jsonl','w') as log,open(P/'NATIVE-CAPTURES.jsonl','w') as ac:
 for pr,scenario,grant,result,paid,stop in scens:
  first=None
  for mode,ext,parse in modes:
   d=json.load(open(P/'programs'/f'{pr}.start.json'));g=parse((P/'programs'/f'{pr}.{ext}').read_text());assert canon(g)==canon(d['program']);d['program']=g
   d['batch']='N0379';d['start']=scenario
   if grant:d['grant']={'W':grant[0],'C':grant[1]}
   data=canon(d)
   with open(lock,'a') as lk:
    fcntl.flock(lk,fcntl.LOCK_EX)
    with open(Q/'native.out','w+b') as o,open(Q/'native.err','w+b') as e:
     t=time.monotonic()
     try:st=subprocess.run([str(exe),'N0379/'+scenario,'ordinary','program-stdin',str(len(data))],input=data,stdout=o,stderr=e,timeout=12,preexec_fn=cap).returncode
     except subprocess.TimeoutExpired:st='TIMEOUT'
     elapsed=time.monotonic()-t;o.seek(0);e.seek(0);raw=o.read();err=e.read()
    fcntl.flock(lk,fcntl.LOCK_UN)
   try:rs=[json.loads(x) for x in raw.splitlines()]
   except ValueError:rs=[]
   fin=rs[-1] if rs else {};proj=fin.get('projection',{});ev=[x for x in rs if x.get('kind')=='private-event'];last=ev[-1] if ev else {}
   exact=(sha(data),sha(raw),sha(err),st)==first if first else True
   if first is None:first=(sha(data),sha(raw),sha(err),st)
   checks={'complete':st==0 and not err and fin.get('kind')=='public-projection','same_bytes':exact,'paid':last.get('committed_pair')==paid,'expected_ending':(last.get('site')==stop and 'stop' in proj) if stop else proj.get('result')==result}
   row={'scenario':scenario,'mode':mode,'status':st,'input_sha256':sha(data),'stdout_sha256':sha(raw),'stdout_bytes':len(raw),'stderr_sha256':sha(err),'stderr_bytes':len(err),'seconds':round(elapsed,6),'projection':proj,'paid':last.get('committed_pair'),'site':last.get('site'),'requested':last.get('requested'),'deficits':last.get('deficits'),'left':last.get('settled'),'paid_events':len([x for x in ev if x.get('terminal',{}).get('commit')]),'calls':sum(x.get('event')=='call' for x in ev),'compares':sum(x.get('event')=='compare' for x in ev),'body_first':[x.get('site') for x in ev[1:5]],'checks':checks}
   log.write(json.dumps(row,ensure_ascii=False,separators=(',',':'))+'\n');log.flush()
   if mode=='explicit' or not all(checks.values()):
    ac.write(json.dumps({'scenario':scenario,'mode':mode,'input':archive(scenario+'-'+mode+'-input',data),'stdout':archive(scenario+'-'+mode+'-stdout',raw),'stderr':archive(scenario+'-'+mode+'-stderr',err)},separators=(',',':'))+'\n');ac.flush()
   print(scenario,mode,st,row['paid'],proj,checks,flush=True)
