"""Direct Linux experiment only: no PE/gate/pin or changed C unit."""
import sys,os,pathlib,json,hashlib,time,subprocess,resource,selectors,signal,fcntl,contextlib,collections,shutil
Q=pathlib.Path(sys.argv[1]).resolve();T=pathlib.Path(sys.argv[2]).resolve();REF=pathlib.Path(sys.argv[3]).resolve()
sys.path.insert(0,str(T/'compiler/m2/machine'))
import a1_bundle,a1_emit
H=lambda b:hashlib.sha256(b).hexdigest()
LOCK=Q.parent/'loom-workshop-r5/build.lock';CAP=4*1024**3;SECONDS=60;BYTES=2*1024**3;LINE=8*1024**2
FLAGS=['-std=c11','-O0','-fno-inline','-fno-lto','-Wall','-Wextra','-Werror','-D_POSIX_C_SOURCE=200809L','-fstack-usage']
SHIM=Q/'delivery/linux-shim';BUILD=T/'native';BUILD.mkdir(exist_ok=True)
def limit():resource.setrlimit(resource.RLIMIT_AS,(CAP,CAP))
@contextlib.contextmanager
def slot():
 with LOCK.open('a') as f:
  old=signal.signal(signal.SIGALRM,lambda *a: (_ for _ in ()).throw(TimeoutError('shared slot deferred')))
  signal.alarm(180)
  try:fcntl.flock(f,fcntl.LOCK_EX)
  finally:signal.alarm(0);signal.signal(signal.SIGALRM,old)
  try:yield
  finally:fcntl.flock(f,fcntl.LOCK_UN)
def build(case,raw):
 try:units,meta=a1_bundle.bundle(raw,'production',None,0)
 except Exception as e:return None,dict(status='NO_TEXT',diagnostic=str(e)[:160])
 dest=BUILD/case;dest.mkdir(exist_ok=True);start=time.monotonic()
 for n,b in units.items(): (dest/n).write_bytes(b)
 info=dict(status='TEXT',source_sha=H(raw),program_c_sha=H(units['program.c']),unit_sha={n:H(b) for n,b in units.items()})
 compiled=[]
 for n in sorted(units):
  if not n.endswith('.c'):continue
  # Shared runtime objects bind all headers and exact translation-unit bytes.
  k=H(units[n]+b''.join(units[x] for x in sorted(units) if x.endswith('.h'))+b'\0'.join(f.encode() for f in FLAGS)+b''.join(x.read_bytes() for x in sorted(SHIM.glob('*.h'))))
  o=BUILD/(k+'.o')
  if not o.is_file():
   p=subprocess.run(['gcc',*FLAGS,'-I',str(SHIM),'-I',str(dest),'-c',str(dest/n),'-o',str(o)],capture_output=True,timeout=45,preexec_fn=limit)
   if p.returncode:return None,info|dict(status='BUILD_ERROR',unit=n,diagnostic=p.stderr.decode(errors='replace')[-2000:],build_s=round(time.monotonic()-start,6))
  compiled.append(str(o))
 exe=dest/'program';p=subprocess.run(['gcc',*compiled,'-o',str(exe)],capture_output=True,timeout=30,preexec_fn=limit)
 if p.returncode:return None,info|dict(status='LINK_ERROR',diagnostic=p.stderr.decode(errors='replace')[-2000:],build_s=round(time.monotonic()-start,6))
 return exe,info|dict(status='BUILT',exe_sha=H(exe.read_bytes()),build_s=round(time.monotonic()-start,6),exe_bytes=exe.stat().st_size)
class State:
 def __init__(self):self.h=hashlib.sha256();self.n=0;self.lines=0;self.buf=b'';self.queue=collections.deque();self.qbytes=0;self.prev=None;self.last=None;self.err=hashlib.sha256();self.errn=0;self.errbuf=b'';self.cap=None;self.end=None;self.killed=False
 def block(self,b,queue):
  self.h.update(b);self.n+=len(b)
  if self.n>BYTES:self.cap='stream-cap';return
  x=self.buf+b;ls=x.split(b'\n');self.buf=ls.pop()
  if len(self.buf)>LINE:self.cap='line-cap';return
  for l in ls:
   if len(l)+1>LINE:self.cap='line-cap';return
   self.lines+=1;self.prev=self.last;self.last=l
   if queue:self.queue.append(l);self.qbytes+=len(l)+1
 def pop(self):
  l=self.queue.popleft();self.qbytes-=len(l)+1;return l
 def errblock(self,b):
  self.err.update(b);self.errn+=len(b)
  if self.errn>1024**2:self.cap='stderr-cap'
  if len(self.errbuf)<4096:self.errbuf+=b[:4096-len(self.errbuf)]
 def summary(self,p,ru,elapsed):
  end=None;paid=None;terminal_complete=False;pre_entry=False
  if not self.buf and self.last:
   try:
    last=json.loads(self.last);pr=last.get('projection',{})
    pre_entry=last.get('kind')=='pre-entry' and self.lines==1
    if last.get('kind')=='public-projection':
     end={k:pr[k] for k in ('result','failure','stop') if k in pr}
     terminal_complete=bool(end)
    if self.prev:
     prev=json.loads(self.prev);paid=prev.get('committed_pair')
   except Exception:pass
  reason=self.cap
  if not reason and p.returncode!=0:
   reason='exit'+str(p.returncode)
   if p.returncode==2 and any(l.startswith((b'refused:',b'program:',b'document:',b'reader:')) for l in self.errbuf.split(b'\n')):reason='document-refusal'
  if not reason and pre_entry:reason='pre-entry-report'
  if not reason and (not terminal_complete or self.buf):reason='missing-terminal'
  if not reason and end and 'stop' in end:reason='logical-stop'
  return dict(bytes=self.n,lines=self.lines,sha= self.h.hexdigest(),exit=p.returncode,seconds=round(elapsed,6),user_s=round(ru.ru_utime,6),system_s=round(ru.ru_stime,6),rss_kib=ru.ru_maxrss,reason=reason,end=end,paid=paid,stderr_sha=self.err.hexdigest(),stderr_bytes=self.errn,
              diagnostic=self.errbuf.decode(errors='replace')[:350] if reason else None)
def launch(exe,raw,observer,native):
 key=json.loads(raw);key=key['batch']+'/'+key['start']
 if native:
  _,offer,binding=a1_emit.prepare(raw,observer)
  # Exact child ready pipe, supplied by this Linux experiment, not a gate.
  r,w=os.pipe()
  try:
   child=subprocess.Popen([str(exe)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,pass_fds=(w,),env={'LOOM_M1_READY':str(w),'LANG':'C.UTF-8'},preexec_fn=limit)
  finally:os.close(w)
  sel=selectors.DefaultSelector();sel.register(r,selectors.EVENT_READ)
  if not sel.select(5) or os.read(r,1)!=b'R':
   os.close(r);sel.close();child.kill();child.wait();raise RuntimeError('Linux readiness pipe failed')
  os.close(r);sel.close()
  data=offer
  if not data.endswith(b'\n'):data+=b'\n'
 else:
  child=subprocess.Popen([str(REF),key,observer,'program-stdin',str(len(raw))],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env={'LANG':'C.UTF-8'},preexec_fn=limit)
  data=raw
 try:child.stdin.write(data)
 except BrokenPipeError:pass
 finally:child.stdin.close()
 return child
def field_difference(a,b):
 try:
  x,y=json.loads(a),json.loads(b)
  def rec(x,y,p=''):
   if type(x)!=type(y):return p or '/'
   if isinstance(x,dict):
    if x.keys()!=y.keys():return p+'/<members>'
    for k in x:
     r=rec(x[k],y[k],p+'/'+k)
     if r:return r
   elif isinstance(x,list):
    if len(x)!=len(y):return p+'/<length>'
    for i,(u,v) in enumerate(zip(x,y)):
     r=rec(u,v,p+'/'+str(i))
     if r:return r
   elif x!=y:return p or '/'
   return None
  return rec(x,y)
 except Exception:return None
def run_pair(exe,raw,observer,which='pair'):
 ps={};ss={};times={};ru={};sel=selectors.DefaultSelector();first=None;compared=0
 names=['reference','compiled'] if which=='pair' else [which]
 try:
  for name in names:
   t=time.monotonic();p=launch(exe,raw,observer,name=='compiled')
   times[name]=t;ps[name]=p;ss[name]=State()
   sel.register(p.stdout,selectors.EVENT_READ,(name,'o'))
   sel.register(p.stderr,selectors.EVENT_READ,(name,'e'))
  blocked=set()
  while sel.get_map() or blocked or len(ru)<len(ps):
   now=time.monotonic()
   # Reap only own children after output drains; per-side deadline.
   for name,p in ps.items():
    s=ss[name]
    if not s.cap and now-times[name]>=SECONDS and (p.returncode is None):
     s.cap='timeout'
    if s.cap and p.returncode is None and not s.killed:
     # Do not let Popen.kill() poll/reap first: one owned child signal,
     # then our wait4 records its exact exit and resource use.
     s.killed=True
     try:os.kill(p.pid,signal.SIGKILL)
     except ProcessLookupError:pass
   # Bound queues and compare lines, not output files.
   if which=='pair':
    a,b=ss['reference'],ss['compiled']
    while not first and a.queue and b.queue:
     x,y=a.pop(),b.pop();compared+=1
     if x!=y:
      at=next((i for i,(u,v) in enumerate(zip(x,y)) if u!=v),min(len(x),len(y)))
      first=dict(line=compared,byte_offset=at,reference_sha=H(x),compiled_sha=H(y),reference_bytes=len(x)+1,compiled_bytes=len(y)+1,field=field_difference(x,y))
      # Exact byte hashes/field pointer only; no raw record body.
    for name,p in ps.items():
     s=ss[name]
     if first:s.queue.clear();s.qbytes=0
     if name in blocked and (first or s.qbytes<LINE):
      sel.register(p.stdout,selectors.EVENT_READ,(name,'o'));blocked.remove(name)
     if name not in blocked and not first and s.qbytes>2*LINE and p.stdout in (k.fileobj for k in sel.get_map().values()):
      sel.unregister(p.stdout);blocked.add(name)
   for name,p in ps.items():
    if p.returncode is not None:continue
    if name not in blocked and all(k.data[0]!=name for k in sel.get_map().values()):
     pid,status,r=os.wait4(p.pid,os.WNOHANG)
     if pid==0:continue
     p.returncode=os.waitstatus_to_exitcode(status);ru[name]=(r,time.monotonic()-times[name])
     if which=='pair' and not first:
      other='compiled' if name=='reference' else 'reference'
      if not ss[name].queue and ss[other].queue:
       first=dict(line=compared+1,short=name,kind='missing-after-end')
   if not sel.get_map() and not blocked:
    if len(ru)==len(ps):break
    time.sleep(.01);continue
   events=sel.select(.1)
   for k,_ in events:
    name,typ=k.data;s=ss[name]
    try:b=os.read(k.fd,65536)
    except OSError:b=b''
    if not b:sel.unregister(k.fileobj);continue
    if typ=='e':s.errblock(b)
    else:s.block(b,which=='pair' and not first)
   if which=='pair' and not first:
    for name,p in ps.items():
     if p.returncode is not None and not ss[name].queue:
      other='compiled' if name=='reference' else 'reference'
      if ss[other].queue:first=dict(line=compared+1,short=name,kind='missing-after-end')
  for name,p in ps.items():
   if name not in ru:
    _,status,r=os.wait4(p.pid,0);p.returncode=os.waitstatus_to_exitcode(status);ru[name]=(r,time.monotonic()-times[name])
  result={name:ss[name].summary(ps[name],*ru[name]) for name in names}
  if which=='pair':
   a,b=result['reference'],result['compiled']
   result['compared_lines']=compared
   result['first']=first
   result['equal_complete']=not first and not a['reason'] and not b['reason'] and a['sha']==b['sha'] and a['bytes']==b['bytes'] and a['lines']==b['lines']
   result['same_complete_stop']=a['reason']=='logical-stop' and b['reason']=='logical-stop' and a['sha']==b['sha']
   result['same_report']=a['reason']=='pre-entry-report' and b['reason']=='pre-entry-report' and a['sha']==b['sha'] and not first
  return result
 finally:
  sel.close()
  for p in ps.values():
   if p.returncode is None:
    try:p.kill()
    except ProcessLookupError:pass
    p.wait()
   p.stdout.close();p.stderr.close()
def main():
 plan=json.loads((Q/'delivery/PLAN.json').read_bytes())
 ids=sys.argv[4:] or [r['id'] for r in plan]
 for r in plan:
  if r['id'] not in ids:continue
  id=r['id'];b=(T/'starts'/(id+'.json')).read_bytes();assert H(b)==r['start_sha']
  try:
   with slot():exe,info=build(id,b)
   print(json.dumps(dict(id=id,arm=r['arm'],build=info)),flush=True)
   if not exe:continue
   for observer in r['observers']:
    with slot():result=run_pair(exe,b,observer)
    print(json.dumps(dict(id=id,arm=r['arm'],observer=observer,mode='pair',result=result)),flush=True)
  except (TimeoutError,subprocess.TimeoutExpired) as e:print(json.dumps(dict(id=id,arm=r['arm'],incomplete=str(e)[:120])),flush=True)
  except Exception as e:print(json.dumps(dict(id=id,arm=r['arm'],incomplete=type(e).__name__+': '+str(e)[:160])),flush=True)
if __name__=='__main__':main()
