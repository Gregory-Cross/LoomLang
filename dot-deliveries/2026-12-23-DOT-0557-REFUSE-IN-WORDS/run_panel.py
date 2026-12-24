import panel,sys,subprocess,pathlib,hashlib,json,traceback,time,tempfile,os
q=panel.q;ed,kind,stage=sys.argv[1:4];lo,hi=map(int,sys.argv[4:6]);sys.path.insert(0,str(q/(ed+'-fixed' if stage=='after' else ed)/'compiler/m2/machine'));import a1_emit
def digest(x):return hashlib.sha256(x).hexdigest()
def writer(raw):
 t=time.perf_counter();where='emit'
 try:
  code,meta=a1_emit.emit(raw,'production')
  out={'writer':'EMIT','code':digest(code),'bytes':len(code)}
  where='prepare'
  a1_emit.prepare(raw,'ordinary')
 except (ValueError,UnicodeError) as e:
  out={'writer':'REFUSE','msg':str(e)[:160],'where':where,**({'code':digest(code),'bytes':len(code)} if where=='prepare' else {})}
 except Exception as e:
  f=traceback.extract_tb(e.__traceback__)[-1]
  out={'writer':'CRASH','msg':type(e).__name__+':'+str(e)[:100],'where':where,'loc':pathlib.Path(f.filename).name+':'+f.name+':'+str(f.lineno),**({'code':digest(code),'bytes':len(code)} if where=='prepare' else {})}
 out['seconds']=round(time.perf_counter()-t,8);return out
def reference(raw):
 try:
  d=json.loads(raw);key=d['batch']+'/'+d['start']
 except (ValueError,TypeError,KeyError,UnicodeError):key='start/unread'
 if '\x00' in key:key='start/unread'
 try:
  with tempfile.TemporaryFile() as f:
   p=subprocess.run([str(q/('ref-'+ed)/'evaluator'),key,'ordinary','program-stdin',str(len(raw))],input=raw,stdout=f,stderr=subprocess.PIPE,timeout=2)
   return {'reference':p.returncode,'refbytes':f.tell(),'refmsg':p.stderr.decode(errors='replace')[:160]}
 except subprocess.TimeoutExpired:return {'reference':'TIMEOUT'}
if kind=='mut':
 data=[(str(i),z[-1],{'template':z[0],'path':list(z[1]),'mode':z[2],'replacement':z[3]}) for i,z in enumerate(panel.panel(ed))]
elif kind=='healthy':
 if ed=='e4':
  raw=(q/ed/'compiler/m2/editions/E4/tests/starts.jsonl').read_bytes().split(b'\n')[:-1]
  data=[(str(i),r+b'\n',{}) for i,r in enumerate(raw)]
 else:data=[(n,r,{}) for n,r in panel.docs(ed)]
else:data=[(n,r,{}) for n,r in panel.fresh(ed)]
for n,raw,meta in data[lo:hi]:
 z={'id':n,'sha256':digest(raw),**meta,**writer(raw)}
 if stage=='before' and kind=='mut':z.update(reference(raw))
 print(json.dumps(z,separators=(',',':'),ensure_ascii=True),flush=True)
