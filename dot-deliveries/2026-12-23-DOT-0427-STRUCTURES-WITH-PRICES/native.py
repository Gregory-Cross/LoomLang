"""Sealed 0302 workshop executable; stream parse records, retain summaries."""
import structures as s
from examples import *
import sys,hashlib,subprocess,os,tempfile,resource,time,json,fcntl
sys.setrecursionlimit(30000)
exe,lock=sys.argv[1:3]
assert hashlib.sha256(open(exe,'rb').read()).hexdigest()=='c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad'
CAP=64*1024*1024
def limit():
 resource.setrlimit(resource.RLIMIT_AS,(4*1024**3,4*1024**3))
 resource.setrlimit(resource.RLIMIT_FSIZE,(CAP,CAP))
def test(key,op,args):
 v,p=s.run(op,*args);raw=s.encode(s.make_start(op,args,*p[:2],key))
 with tempfile.TemporaryFile() as o,tempfile.TemporaryFile() as e:
  with open(lock,'rb') as lk:
   fcntl.flock(lk,fcntl.LOCK_EX);t=time.monotonic()
   try:res=subprocess.run([exe,'DOT0427/'+key,'ordinary','program-stdin',str(len(raw))],input=raw,stdout=o,stderr=e,timeout=15,preexec_fn=limit);rc=res.returncode
   except subprocess.TimeoutExpired:rc='TIMEOUT'
   sec=time.monotonic()-t;fcntl.flock(lk,fcntl.LOCK_UN)
  size=o.tell();o.seek(0);h=hashlib.sha256();W=C=E=0;proj=[];parse=True
  for line in o:
   h.update(line)
   try:
    row=json.loads(line)
    if row['kind']=='private-event': W+=row['event_debit'][0];C+=row['event_debit'][1];E+=row['committed_prefix_after']-row['committed_prefix_before']
    if row['kind']=='public-projection':proj.append(row['projection'])
   except (ValueError,KeyError,TypeError):parse=False
  e.seek(0);err=e.read(2000).decode('utf8','backslashreplace')
 val=proj[0].get('result') if len(proj)==1 else None
 exp=s.show(v)
 # E3 display preserves tuple order; no whitespace in name; exact comparison.
 print(json.dumps(dict(id=key,op=op,expected=p,actual=[W,C,E],expected_result=exp,actual_result=val,exit=rc,parsed=parse,stderr=err,bytes=size,sha256=h.hexdigest(),input_sha256=hashlib.sha256(raw).hexdigest(),seconds=sec,passed=rc==0 and parse and not err and size<CAP and val==exp and list(p)==[W,C,E]),ensure_ascii=False),flush=True)
q=((),());h=m=st=()
for n in range(1,1001):
 q,_=s.run('queue_push',q,n);h,_=s.run('heap_push',h,n);m,_=s.run('map_insert',m,n,n);st,_=s.run('set_add',st,n)
 if n not in (1,2,4,8,16,32,64,128,256,512,1000):continue
 # All operations at small n; larger only cheap paths, record caps honest.
 tests=[('queue_push',(q,n+1)),('queue_pop',(q,)),('heap_push',(h,n+1)),('heap_pop',(h,)),('heap_min',(h,)),('map_insert',(m,n+1,n)),('map_get',(m,n)),('set_add',(st,n+1)),('set_has',(st,n))]
 if n<=32:tests += [('queue_ok',(q,)),('heap_ok',(h,)),('map_ok',(m,)),('set_ok',(st,)),('count_list',(s.linked(range(n)),())),('chain_shortest',(n,))]
 for op,args in tests:test(f'n{n}-{op}',op,args)
