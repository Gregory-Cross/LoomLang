#!/usr/bin/env python3
"""Bound-source Linux development run. No Windows gate, never installed."""
import argparse,collections,contextlib,fcntl,hashlib,json,os,pathlib,re,resource,runpy,selectors,shutil,signal,subprocess,sys,time,tempfile
P=pathlib.Path; HERE=P(__file__).resolve().parent
sys.dont_write_bytecode=True
if hasattr(sys,'set_int_max_str_digits'):sys.set_int_max_str_digits(0)
STAMP='LINUX DEVELOPMENT ONLY — machine-code check and Windows gate NOT RUN; not an installed/accepted run'
CAP=4*1024**3; LINE=8*1024**2; BYTES=2*1024**3; BLOCK=65536
FLAGS=['-std=c11','-O0','-fno-inline','-fno-lto','-Wall','-Wextra','-Werror','-D_POSIX_C_SOURCE=200809L','-fstack-usage']
H=lambda b:hashlib.sha256(b).hexdigest()
raw=lambda x:json.dumps(x,ensure_ascii=False,separators=(',',':')).encode()
def need(x,msg):
 if not x:raise ValueError(msg)
def bind(p,entry):
 b=p.read_bytes();need(len(b)==entry['bytes'] and H(b)==entry['sha256'],'source hash/size mismatch: '+entry['path']);return b
def cap():resource.setrlimit(resource.RLIMIT_AS,(CAP,CAP))
@contextlib.contextmanager
def slot(lock):
 with lock.open('a') as f:
  old=signal.signal(signal.SIGALRM,lambda *a: (_ for _ in ()).throw(TimeoutError('shared slot acquisition 180s; no child launched')))
  signal.alarm(180)
  try:fcntl.flock(f,fcntl.LOCK_EX)
  finally:signal.alarm(0);signal.signal(signal.SIGALRM,old)
  try:yield
  finally:fcntl.flock(f,fcntl.LOCK_UN)
def source_manifest():
 m=json.loads((HERE/'SOURCE-BINDINGS.json').read_bytes())
 def read(k):
  return [x for s in m[k] for x in json.loads(bind(HERE/s['path'],s))]
 return m['pin'],read('base'),read('post')
def safe_file(root,rel):
 p=root/rel;need(p.resolve().is_relative_to(root.resolve()) and p.is_file(),'missing bound input: '+rel);return p
def tool(name,explicit=None,min_major=None):
 p=shutil.which(explicit or name)
 need(p,f'{name} missing; install it from your system package manager, or give --{name}')
 p=str(P(p).resolve());args=[p,'-dumpfullversion','-dumpversion'] if name=='gcc' else [p,'-version']
 v=subprocess.run(args,capture_output=True,text=True,timeout=10,preexec_fn=cap)
 need(v.returncode==0,f'{name} version query failed')
 s=v.stdout.strip();match=re.match(r'(\d+)',s)
 need(match is not None,f'{name} version unreadable: {s[:80]}')
 if min_major:need(int(match[1])>=min_major,f'{name} {s} is older than this Linux wrapper supports (>= {min_major}); no build attempted')
 return p,s,H(P(p).read_bytes())
def run_tool(args,cwd,seconds=60):
 p=subprocess.run(list(map(str,args)),cwd=cwd,capture_output=True,timeout=seconds,preexec_fn=cap)
 need(p.returncode==0,'build step failed (exit '+str(p.returncode)+'): '+p.stderr.decode(errors='replace')[-1200:])
 return p
def stage(inputs,work):
 pin,base,post=source_manifest();tree=work/'tree';stamp=work/'source-seal.json';id=H((HERE/'SOURCE-BINDINGS.json').read_bytes())
 if tree.exists():
  need(stamp.is_file() and json.loads(stamp.read_bytes())==dict(pin=pin,binding=id),'work tree not made by this source binding; use a fresh --work')
 else:
  tree.mkdir()
  patches=[]
  for e in base:
   p=safe_file(inputs,e['path']);b=bind(p,e);rel=e['path']
   if rel.endswith('.patch') and 'last-lines-four/series/' in rel:patches.append(p)
   else:
    dest=tree/rel;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(b)
  need(len(patches)==8,'eight bound patches required')
  for p in sorted(patches,key=lambda p:p.name):
   scope=["--include=compiler/**","--include=reference/ocaml/**","--include=examples/**"]
   run_tool(['git','apply','--check',*scope,p],tree)
   run_tool(['git','apply',*scope,p],tree)
  stamp.write_bytes(raw(dict(pin=pin,binding=id)))
 for e in post:bind(safe_file(tree,e['path']),e)
 actual={str(p.relative_to(tree)) for p in tree.rglob('*') if p.is_file()}
 need(actual=={x['path'] for x in post},'unexpected or missing post-assembly file')
 return tree
def reference_profile(tree,dest):
 # Independent exact regular projection, NOT old Windows pin renewal.
 # Explicit inventory and SHA of post-series source and staged bytes.
 r=runpy.run_path(str(tree/'reference/ocaml/run.py'));src=tree/'reference/ocaml/src'
 expected=json.loads((HERE/'REFERENCE-PROFILE.json').read_bytes())
 for x in expected:
  b=(src/x['raw']).read_bytes()
  need(H(b)==x['raw_sha'] and len(b)==x['raw_bytes'],'reference raw source mismatch: '+x['name'])
  beg=b'(* probe only *)';end=b'(* end probe only *)';parts=b.split(beg)
  need(len(parts)==x['read_regions']+1 and end not in parts[0] and all(y.count(end)==1 for y in parts[1:]),'reference region mismatch: '+x['name'])
  b=parts[0]+b''.join(y.split(end,1)[1] for y in parts[1:])
  if x['name']=='program.ml':
   beg=b'(* B15 probe *)';end=b'(* end probe *)'
   span=re.compile(re.escape(beg)+rb'(?:(?!'+re.escape(beg)+rb').)*?'+re.escape(end),re.DOTALL)
   need(b.count(beg)==b.count(end)==len(span.findall(b))==28,'B15 region mismatch')
   b=span.sub(lambda m:b'()'+re.sub(rb'[^\r\n]',b' ',m[0][2:]),b)
  b=r['guard_profile'](b,False)
  need(H(b)==x['staged_sha'] and len(b)==x['staged_bytes'],'regular projected source mismatch: '+x['name'])
  (dest/x['name']).write_bytes(b)
 return r
COMPAT=b"""module List = struct
include Stdlib.List
let find_index f l = let rec go i = function [] -> None | x::r -> if f x then Some i else go (i+1) r in go 0 l
let filter_mapi f l = let rec go i a = function [] -> rev a | x::r -> go (i+1) (match f i x with None -> a | Some y -> y::a) r in go 0 [] l
end
"""
def plain_no_text(detail):
 # Human summary of the exact emitter diagnostic, not an invented
 # reference admission ground. The detail is always retained.
 x=detail.lower()
 if 'definition by rules that may not match' in x:return 'Current compiler capability: it cannot lower a rule definition that may have no matching head. That source may still be legal.'
 if 'nesting beyond 64' in x:return 'The document exceeds the 64-open-container text bound.'
 if 'duplicate key' in x:return 'A JSON object repeats a member name.'
 if 'utf-8 bom' in x:return 'The document starts with a byte-order mark, which the required UTF-8 text form excludes.'
 if 'numeral' in x or 'e4 number' in x:return 'The written number is not an admitted natural-number literal form.'
 if 'escaped string' in x:return 'The counted document does not permit escaped strings.'
 if 'two parents' in x:return 'A written site has two parent occurrences outside the allowed source-tree form.'
 if 'site that nothing reaches' in x:return 'A written site is unattached to its definition root.'
 if 'no site' in x:return 'A written occurrence refers to a site not present in the definition.'
 if 'literal without an entry' in x:return 'A literal reference has no pool entry.'
 if 'call that fits no definition' in x:return 'The named call does not resolve to a definition of the required arity.'
 if 'one binder in scope' in x:return 'The local reference does not resolve to exactly one binder in scope.'
 if 'two things with one name' in x:return 'Two declared things in this scope use the same name.'
 if 'name' in x and 'mark of the printed form' in x:return 'A declared choice name contains punctuation reserved for printed values.'
 if 'members of a definition' in x:return 'A written definition has missing or unexpected fields.'
 if 'members of the program' in x:return 'The program has missing or unexpected fields.'
 if 'entry with one parameter' in x:return 'The trial entry must have exactly one formal parameter.'
 if 'entry with one body' in x:return 'The trial entry needs one plain root body.'
 if 'one offered handle' in x:return 'The trial start must offer exactly one input handle.'
 if 'choice form of a rule' in x or 'choice form of a pattern' in x:return 'A written rule or pattern has an unsupported shape.'
 if 'subject pool value' in x:return 'A pool value is not in the required catalogue representation.'
 if 'subject descriptors' in x or 'context' in x:return 'The context or descriptor fields do not fit the selected source contract.'
 if 'e4 members' in x:return 'The E4 start has missing or unexpected document members.'
 if 'parts' in x or 'unknown form' in x:return 'A written expression has an invalid form or component count; see its exact source site.'
 if 'names' in x:return 'A definition, site or binder name does not meet the written source restrictions.'
 if 'declarations' in x or 'builtin pool' in x:return 'The declared choices or reserved pool list have an invalid document shape.'
 return 'The emitter declined this source or start. Use its exact diagnostic below; this is not by itself a reference refusal.'

class Builder:
 def __init__(self,args):
  self.a=args;self.work=P(args.work).resolve();self.work.mkdir(parents=True,exist_ok=True)
  self.lock=P(args.lock).resolve() if args.lock else self.work/'slot'
  self.gcc,self.gver,self.gsha=tool('gcc',args.gcc,8)
  self.tree=stage(P(args.inputs).resolve(),self.work)
  sys.path.insert(0,str(self.tree/'compiler/m2/machine'))
  import a1_bundle,a1_emit
  self.bundle=a1_bundle;self.emitter=a1_emit
  self.native=self.work/'native';self.native.mkdir(exist_ok=True)
  self.ref=None;self.rver=None;self.ref_info=None
 def reference(self):
  if self.ref:return self.ref
  o,ver,oh=tool('ocamlopt',self.a.ocamlopt)
  d=self.work/'reference';d.mkdir(exist_ok=True)
  exe=d/'evaluator';seal=d/'seal.json'
  expect=dict(compiler=oh,version=ver,profile_sha=H((HERE/'REFERENCE-PROFILE.json').read_bytes()),compat_sha=H(COMPAT))
  if exe.is_file():
   z=json.loads(seal.read_bytes());need(z['build']==expect and z['exe_sha']==H(exe.read_bytes()),'reference cache seal mismatch')
  else:
   r=reference_profile(self.tree,d);(d/'compat.ml').write_bytes(COMPAT)
   run_tool([o,'-c','compat.ml'],d)
   for m in r['MODULES']:
    if (d/(m+'.mli')).is_file():run_tool([o,'-open','Compat','-c',m+'.mli'],d)
    run_tool([o,'-open','Compat','-c',m+'.ml'],d)
   run_tool([o,'-o','evaluator','compat.cmx',*(m+'.cmx' for m in r['MODULES'])],d)
   seal.write_bytes(raw(dict(build=expect,exe_sha=H(exe.read_bytes()))))
  self.ref=exe;self.rver=ver;self.ref_info=json.loads(seal.read_bytes())
  return exe
 def build(self,start):
  try:units,meta=self.bundle.bundle(start,'production',None,0)
  except Exception as e:return None,dict(status='NO_TEXT',message=str(e)[:300])
  # Unit/headers/flags/tool and exact shim bytes define cache identity.
  headers=b''.join(units[n] for n in sorted(units) if n.endswith('.h'))
  shim=HERE/'linux-shim';sh=b''.join(p.read_bytes() for p in sorted(shim.glob('*.h')))
  common=headers+sh+raw(FLAGS)+self.gsha.encode()
  identity=H(common+b''.join(n.encode()+units[n] for n in sorted(units)))
  d=self.native/identity;d.mkdir(exist_ok=True)
  exe=d/'program';seal=d/'image.json';binfo=dict(status='BUILT',source_sha=H(start),unit_sha={n:H(b) for n,b in units.items()},gcc_version=self.gver,gcc_sha=self.gsha,program_c_sha=H(units['program.c']))
  if exe.is_file():
   q=json.loads(seal.read_bytes());need(q['image']==identity and q['exe_sha']==H(exe.read_bytes()),'native cache seal mismatch')
   return exe,binfo|dict(exe_sha=q['exe_sha'],build_s=0,cache=True)
  t=time.monotonic()
  for n,b in units.items():(d/n).write_bytes(b)
  objects=[]
  for n,b in sorted(units.items()):
   if not n.endswith('.c'):continue
   key=H(common+n.encode()+b);o=self.native/(key+'.o');ostamp=self.native/(key+'.sha')
   if o.is_file():need(ostamp.is_file() and ostamp.read_text().strip()==H(o.read_bytes()),'runtime object cache seal mismatch')
   else:
    run_tool([self.gcc,*FLAGS,'-I',shim,'-I',d,'-c',d/n,'-o',o],d)
    ostamp.write_text(H(o.read_bytes())+'\n')
   objects.append(o)
  run_tool([self.gcc,*objects,'-o',exe],d)
  q=dict(image=identity,exe_sha=H(exe.read_bytes()));seal.write_bytes(raw(q))
  return exe,binfo|dict(exe_sha=q['exe_sha'],build_s=round(time.monotonic()-t,6),cache=False)
# Streaming comparison, no raw stream persistence.
class Stream:
 def __init__(self):
  self.h=hashlib.sha256();self.n=0;self.lines=0;self.last=None;self.partial=b'';self.q=bytearray();self.err=hashlib.sha256();self.errn=0;self.errbuf=b'';self.reason=None;self.killed=False;self.eof=False
 def output(self,b,queue,maxbytes):
  self.h.update(b);self.n+=len(b)
  if queue:self.q.extend(b)
  if self.n>maxbytes:self.reason='byte-cap'
  ls=(self.partial+b).split(b'\n');self.partial=ls.pop()
  if len(self.partial)>LINE:self.reason='line-cap'
  for l in ls:
   self.lines+=1;self.last=l
   if len(l)+1>LINE:self.reason='line-cap'
 def error(self,b):
  self.err.update(b);self.errn+=len(b)
  if len(self.errbuf)<1024**2:self.errbuf+=b[:1024**2-len(self.errbuf)]
  if self.errn>1024**2:self.reason='stderr-cap'
 def outcome(self,exit):
  if self.reason:return self.reason,None
  if exit==2 and self.n==0 and any(l.startswith((b'refused:',b'program:',b'document:',b'reader:')) for l in self.errbuf.split(b'\n')):return 'refusal',None
  if exit!=0:return 'exit-'+str(exit),None
  if self.partial or not self.last:return 'missing-ending',None
  try:
   x=json.loads(self.last)
   if self.lines==1 and x.get('kind')=='pre-entry':return 'report',None
   if x.get('kind')!='public-projection':return 'missing-ending',None
   pr=x.get('projection',{})
   if 'stop'in pr:return 'stop',None
   if 'result'in pr:return 'result',pr['result']
   if 'failure'in pr:return 'failure','failure'
  except Exception:pass
  return 'missing-ending',None
 def summary(self,exit,ru,elapsed):
  kind,value=self.outcome(exit)
  if value is not None and len(str(value))>120:value=dict(result_sha=H(raw(value)),display='large result')
  return dict(status=kind,result=value,exit=exit,bytes=self.n,lines=self.lines,sha256=self.h.hexdigest(),stderr_sha256=self.err.hexdigest(),stderr_bytes=self.errn,diagnostic=(self.errbuf.splitlines()[0].decode('utf-8',errors='replace')[:240] if self.errbuf.splitlines() else None),seconds=round(elapsed,6),rss_kib=ru.ru_maxrss)
def classify(a,b,common,first):
 # common counts equal bytes, first byte difference or premature EOF marker.
 normal={'result','failure','report'}
 if a['status']==b['status']=='refusal' and a['bytes']==b['bytes']==0:return 'MATCHED_REFUSAL'
 if a['status'] in normal and b['status'] in normal:
  if not first and common>0 and common==a['bytes']==b['bytes'] and a['sha256']==b['sha256'] and a['status']==b['status']:return 'MATCH'
  return 'DIFFERENCE'
 if a['status'] in normal and b['status']=='missing-ending':return 'DIFFERENCE'
 if a['status'] in normal and b['status']=='refusal':return 'DIFFERENCE'
 if a['status']=='refusal' and b['status'] in normal:return 'DIFFERENCE'
 return 'INCOMPLETE'
def streams(launch,compare,seconds,maxbytes):
 names=['reference','compiled'] if compare else ['compiled']
 ps={};ss={};times={};done={};sel=selectors.DefaultSelector();paused=set();first=None;common=0
 try:
  for n in names:
   times[n]=time.monotonic();p=launch(n);ps[n]=p;ss[n]=Stream()
   sel.register(p.stdout,selectors.EVENT_READ,(n,'o'));sel.register(p.stderr,selectors.EVENT_READ,(n,'e'))
  while sel.get_map() or paused or len(done)<len(ps):
   now=time.monotonic()
   for n,p in ps.items():
    s=ss[n]
    if n not in done and not s.reason and now-times[n]>=seconds:s.reason='time-cap'
    if n not in done and s.reason and not s.killed:
     s.killed=True
     try:os.kill(p.pid,signal.SIGKILL)
     except ProcessLookupError:pass
   if compare:
    a,b=ss['reference'],ss['compiled']
    if not first:
     k=min(len(a.q),len(b.q))
     if k:
      x,y=a.q[:k],b.q[:k]
      if x==y:common+=k
      else:
       j=next(i for i,(u,v) in enumerate(zip(x,y)) if u!=v)
       common+=j;first=dict(kind='byte-difference',offset=common,reference_chunk_sha=H(x),compiled_chunk_sha=H(y))
      del a.q[:k];del b.q[:k]
     if not first:
      for n,other in [('reference','compiled'),('compiled','reference')]:
       if ss[n].eof and not ss[n].q and ss[other].q:first=dict(kind='early-end',offset=common,short=n)
    for n,p in ps.items():
     s=ss[n]
     if first:s.q.clear()
     if n in paused and (first or len(s.q)<BLOCK*8):
      sel.register(p.stdout,selectors.EVENT_READ,(n,'o'));paused.remove(n)
     if n not in paused and not first and len(s.q)>LINE and not s.eof:
      sel.unregister(p.stdout);paused.add(n)
   for n,p in ps.items():
    if n not in done and n not in paused and all(k.data[0]!=n for k in sel.get_map().values()):
     pid,status,ru=os.wait4(p.pid,os.WNOHANG)
     if pid:
      p.returncode=os.waitstatus_to_exitcode(status);done[n]=(p.returncode,ru,time.monotonic()-times[n])
   if not sel.get_map() and not paused:
    if len(done)==len(ps):break
    time.sleep(.01);continue
   for k,_ in sel.select(.05):
    n,typ=k.data;s=ss[n]
    # Stop at first excess byte of the configured stdout cap.
    size=min(BLOCK,maxbytes+1-s.n) if typ=='o' else BLOCK
    b=os.read(k.fd,max(1,size))
    if not b:
     sel.unregister(k.fileobj)
     if typ=='o':s.eof=True
    elif typ=='o':
     s.output(b,compare and not first,maxbytes)
     if s.reason:
      sel.unregister(k.fileobj);k.fileobj.close();s.eof=True
    else:
     s.error(b)
     if s.reason:
      sel.unregister(k.fileobj);k.fileobj.close()
  # Last buffered bytes after both EOFs: compare again if needed.
  if compare and not first:
   a,b=ss['reference'],ss['compiled'];k=min(len(a.q),len(b.q))
   x,y=a.q[:k],b.q[:k]
   if x==y:common+=k
   else:
    j=next(i for i,(u,v) in enumerate(zip(x,y)) if u!=v);common+=j;first=dict(kind='byte-difference',offset=common,reference_chunk_sha=H(x),compiled_chunk_sha=H(y))
   if not first and len(a.q)!=len(b.q):first=dict(kind='early-end',offset=common,short='reference' if len(a.q)<len(b.q) else 'compiled')
  z={n:ss[n].summary(*done[n]) for n in names}
  status=classify(z['reference'],z['compiled'],common,first) if compare else ('RUN' if z['compiled']['status'] in ('result','failure','report') else 'INCOMPLETE')
  return dict(status=status,compared_bytes=common if compare else None,first_difference=first,streams=z)
 finally:
  sel.close()
  for n,p in ps.items():
   if p.returncode is None:
    try:os.kill(p.pid,signal.SIGKILL)
    except ProcessLookupError:pass
    p.wait()
   p.stdout.close();p.stderr.close()
def launch_pair(builder,exe,start,observer,compare):
 _,offer,binding=builder.emitter.prepare(start,observer);key=binding['key']
 def go(name):
  data=start if name=='reference' else offer if offer.endswith(b'\n') else offer+b'\n'
  # Public input only, no output records stored. Child consumes a bounded
  # temporary input descriptor; parent cannot hang feeding a full pipe.
  with tempfile.TemporaryFile() as inp:
   inp.write(data);inp.seek(0)
   if name=='reference':
    p=subprocess.Popen([str(builder.ref),key,observer,'program-stdin',str(len(start))],stdin=inp,stdout=subprocess.PIPE,stderr=subprocess.PIPE,preexec_fn=cap,env={'LANG':'C.UTF-8'})
   else:
    r,w=os.pipe()
    try:p=subprocess.Popen([str(exe)],stdin=inp,stdout=subprocess.PIPE,stderr=subprocess.PIPE,pass_fds=(w,),env={'LOOM_M1_READY':str(w),'LANG':'C.UTF-8'},preexec_fn=cap)
    finally:os.close(w)
    sel=selectors.DefaultSelector();sel.register(r,selectors.EVENT_READ)
    ok=bool(sel.select(5)) and os.read(r,1)==b'R';sel.close();os.close(r)
    if not ok:
     try:os.kill(p.pid,signal.SIGKILL)
     except ProcessLookupError:pass
     p.wait();raise ValueError('Linux child readiness pipe unavailable')
  return p
 return streams(go,compare,builder.a.seconds,builder.a.max_bytes)
def offer(builder,b,observer,compare):
 z=dict(notice=STAMP,start_sha=H(b),observer=observer,compare_requested=compare)
 try:
  # One natural slot per offer: sequential build/ref preparation then pair.
  # No long panel lock, no concurrency beyond the requested pair.
  with slot(builder.lock):
   exe,build=builder.build(b)
   z['build']=build
   if not exe:return z|dict(status='NO_TEXT',message=plain_no_text(build['message']),compiler_detail=build['message'])
   if compare:
    builder.reference();z['reference_build']=builder.ref_info
   r=launch_pair(builder,exe,b,observer,compare)
  return z|r
 except (ValueError,TimeoutError,subprocess.TimeoutExpired,OSError) as e:
  detail=str(e)[:500]
  if 'descriptor labels other than K0 and H0' in detail:return z|dict(status='INCOMPLETE',message='Text made, but the offer preparation requires canonical K0 and hash H0. No execution or comparison was launched.',compiler_detail=detail)
  return z|dict(status='INCOMPLETE',message=detail)
def user_bytes(p):
 p=P(p);need(p.stat().st_size<=8_000_000,'start/input exceeds counted document byte limit')
 return p.read_bytes()
def starts(args,builder):
 if args.start:return [(P(args.start).name,user_bytes(args.start))]
 if args.program:
  x=json.loads(user_bytes(args.input));t=json.loads(user_bytes(args.program))
  sh=runpy.run_path(str(builder.tree/'examples/run.py'))
  d,b,_=sh['make_start'](t,args.kind,x,args.profile)
  return [('program-input',b)]
 # Fixed public E4 set, raw lines as stored with final LF.
 p=builder.tree/'compiler/m2/editions/E4/tests';ns=[l.split('\t')[0] for l in (p/'SET.tsv').read_text().splitlines()[1:]]
 bs=(p/'starts.jsonl').read_bytes().split(b'\n')[:-1];need(len(ns)==len(bs),'edition set framing')
 return [(n,b+b'\n') for n,b in zip(ns,bs)][args.lo:args.hi]
def main():
 p=argparse.ArgumentParser(description=STAMP)
 p.add_argument('--inputs',required=True);p.add_argument('--work',required=True);p.add_argument('--lock');p.add_argument('--gcc');p.add_argument('--ocamlopt')
 g=p.add_mutually_exclusive_group(required=True);g.add_argument('--start');g.add_argument('--program');g.add_argument('--panel',action='store_true')
 p.add_argument('--input');p.add_argument('--kind',default='value');p.add_argument('--profile',default='a4-pair',choices=('a4-pair','a3b-pair'))
 p.add_argument('--compare',action='store_true');p.add_argument('--observer',choices=('ordinary','linked-exact','both'),default='ordinary')
 p.add_argument('--lo',type=int,default=0);p.add_argument('--hi',type=int,default=843)
 p.add_argument('--seconds',type=float,default=60);p.add_argument('--max-bytes',type=int,default=BYTES)
 a=p.parse_args()
 need(0<a.seconds<=60 and 0<a.max_bytes<=BYTES,'bounds must be within experiment caps')
 need(not a.program or a.input,'--program needs --input (shelf data/grant JSON)')
 try:b=Builder(a)
 except (ValueError,TimeoutError,subprocess.TimeoutExpired,OSError) as e:
  print(json.dumps(dict(notice=STAMP,status='SETUP_INCOMPLETE',message=str(e)[:500]),ensure_ascii=False));return 2
 bad=False
 for name,start in starts(a,b):
  for o in ('ordinary','linked-exact') if a.observer=='both' else (a.observer,):
   r=offer(b,start,o,a.compare);r['name']=name
   # No absolute scratch paths in receipt; error details local to this command.
   print(json.dumps(r,ensure_ascii=False,separators=(',',':')),flush=True)
   if r['status'] not in ('MATCH','RUN','MATCHED_REFUSAL'):bad=True
 return 2 if bad else 0
if __name__=='__main__':
 try:sys.exit(main())
 except (ValueError,OSError,subprocess.TimeoutExpired) as e:
  print(json.dumps(dict(notice=STAMP,status='SETUP_INCOMPLETE',message=str(e)[:500]),ensure_ascii=False));sys.exit(2)
