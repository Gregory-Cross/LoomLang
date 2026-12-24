"""Safe small synthetic native controls only. No replacement of indices, pointer, operator,
capacity, control flow, arbitrary tokens, or preprocessor. Strings only.
"""
import json,pathlib,sys,hashlib,subprocess,os,tempfile,time,resource,re
q=pathlib.Path(sys.argv[1]).resolve();sys.path.insert(0,str(q/'tree/compiler/m2/machine'))
import a1_bundle,a1_emit
sha=lambda b:hashlib.sha256(b).hexdigest()
def capture(exe,offer):
 r,w=os.pipe()
 try:
  p=subprocess.Popen([str(exe)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env={'LC_ALL':'C.UTF-8','LOOM_M1_READY':str(w)},pass_fds=(w,),preexec_fn=lambda: resource.setrlimit(resource.RLIMIT_FSIZE,(8_000_000,8_000_000)))
  os.close(w);w=-1
  try:b,e=p.communicate(offer if offer.endswith(b'\n')else offer+b'\n',timeout=15)
  except subprocess.TimeoutExpired:p.kill();p.communicate();raise
  ready=os.read(r,8)
  if len(b)>8_000_000:raise ValueError('capture limit')
  return p.returncode,b,e,ready
 finally:
  os.close(r)
  if w>=0:os.close(w)
def first(a,b,path=''):
 if type(a)!=type(b):return path+' type'
 if type(a)==dict:
  for k in sorted(set(a)|set(b)):
   if k not in a or k not in b:return path+'/'+k+' presence'
   z=first(a[k],b[k],path+'/'+k)
   if z:return z
 elif type(a)==list:
  if len(a)!=len(b):return path+' length'
  for i,(x,y) in enumerate(zip(a,b)):
   z=first(x,y,path+'/'+str(i))
   if z:return z
 elif a!=b:return path+' value'
def difference(a,b):
 if a==b:return 'exact'
 A=a.split(b'\n');B=b.split(b'\n')
 for j,(x,y) in enumerate(zip(A,B),1):
  if x!=y:
   try:return f'{j} '+(first(json.loads(x),json.loads(y)) or 'serialization')
   except Exception:return f'{j} non-json'
 return 'line count'
def compile_case(d,cases):
 raw=json.dumps(d,separators=(',',':')).encode();bundle,_=a1_bundle.bundle(raw,'production',None,0)
 orig=bundle['program.c'];source=(q/'texts'/f"{d['start']}.c").read_bytes();assert orig.endswith(source)
 prefix=orig[:-len(source)]
 ref=pathlib.Path('q0574/build/evaluator').resolve();assert sha(ref.read_bytes())=='72af4fbb6f2ed4f521e5a60a287808e2afaed76c025f78dae0e595f4613c1bd8'
 with tempfile.TemporaryDirectory(dir=q,prefix='native-') as td:
  t=pathlib.Path(td)
  for k,v in bundle.items():(t/k).write_bytes(v)
  # Compile unchanged runtime independently of variant; each generated text linked fresh.
  objs=[]
  for p in t.glob('*.c'):
   if p.name=='program.c':continue
   z=p.with_suffix('.o');subprocess.run(['gcc','-std=gnu11','-O1','-I',str(q/'shim'),'-I',str(t),'-c',str(p),'-o',str(z)],check=True,capture_output=True,timeout=40);objs.append(z)
  for c in [{'kind':'healthy'},*cases]:
   v=source
   if c['kind']!='healthy':
    lines=source.decode().splitlines(keepends=True);i=c['line']-1;line=lines[i];a,b=c['offset'],c['end'];assert line[a:b]==c['old']
    # Narrow independent diagnostic-only proof: exact line compares i and returns static strings.
    expected='if(i==0) return read?"empty read source root":"empty root";\n'
    assert line==expected
    assert (c['old'],c['new']) in [('0','1'),('==','>'),('read','false')]
    lines[i]=line[:a]+c['new']+line[b:];v=''.join(lines).encode()
   (t/'program.c').write_bytes(prefix+v);img=t/'image'
   try:
    subprocess.run(['gcc','-std=gnu11','-O0','-I',str(q/'shim'),'-I',str(t),str(t/'program.c'),*map(str,objs),'-o',str(img)],check=True,capture_output=True,timeout=40)
    for obs in ('ordinary','linked-exact'):
     _,offer,_=a1_emit.prepare(raw,obs);rc,data,err,ready=capture(img,offer)
     p=subprocess.run([str(ref),d['batch']+'/'+d['start'],obs,'program-stdin',str(len(raw))],input=raw,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=15)
     print(json.dumps(dict(start=d['start'],kind=c['kind'],observer=obs,C_sha=sha(v),native_exit=rc,ref_exit=p.returncode,native_sha=sha(data),ref_sha=sha(p.stdout),native_bytes=len(data),ref_bytes=len(p.stdout),ready=ready==b'R',stderr_bytes=len(err),ref_stderr_bytes=len(p.stderr),difference=difference(data,p.stdout),whole=(rc==p.returncode==0 and not err and not p.stderr and ready==b'R' and data==p.stdout)),separators=(',',':')),flush=True)
   except Exception as e:print(json.dumps(dict(start=d['start'],kind=c['kind'],status='NOT RUN',reason=type(e).__name__)),flush=True)
if __name__=='__main__':
 name=sys.argv[2];d=next(x for x in json.loads((q/'delivery/STARTS.json').read_bytes())if x['start']==name)
 lines=(q/'texts'/f'{name}.c').read_text().splitlines(keepends=True);line='if(i==0) return read?"empty read source root":"empty root";\n'
 j=lines.index(line);cases=[]
 for kind,old,new in [('diagnostic-number','0','1'),('diagnostic-sign','==','>'),('diagnostic-word','read','false')]:
  a=line.index(old);cases.append(dict(kind=kind,line=j+1,offset=a,end=a+len(old),old=old,new=new))
 compile_case(d,cases)
