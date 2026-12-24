import pathlib,json,subprocess,hashlib,collections
q=pathlib.Path(__file__).resolve().parents[1];docs=q/'inputs/compiler/m2/editions/E3/tests/documents';binaries=[q/x/'evaluator' for x in ('base-build','patched-build')];counts=collections.Counter();dig=[hashlib.sha256(),hashlib.sha256()];dif=[]
for p in sorted(docs.glob('*.json')):
 raw=p.read_bytes();
 try:d=json.loads(raw);key='%s/%s'%(d['batch'],d['start']);key.encode()
 except (ValueError,KeyError,TypeError):key='x/x'
 for obs in ['ordinary','linked-exact']:
  counts['offers']+=1;rr=[]
  for f,h in zip(binaries,dig):
   try:r=subprocess.run([str(f),key,obs,'program-stdin',str(len(raw))],input=raw,capture_output=True,timeout=20,cwd='/',env={});t=(r.returncode,r.stdout,r.stderr);rr.append(t)
   except (subprocess.TimeoutExpired,ValueError,OSError):rr.append(None);continue
   h.update(str(r.returncode).encode()+b'\0');
   for x in [r.stdout,r.stderr]:h.update(str(len(x)).encode()+b'\0'+x)
  if None in rr:counts['incomplete']+=1
  elif rr[0]==rr[1]:counts['all_bytes_equal']+=1;counts['exit_'+str(rr[0][0])]+=1
  else:
   counts['different']+=1;dif.append({'start':p.stem,'observer':obs,'exit':[x[0] for x in rr],'stdout_equal':rr[0][1]==rr[1][1],'stderr_equal':rr[0][2]==rr[1][2]})
print(json.dumps({'counts':counts,'digests':[h.hexdigest() for h in dig],'differences':dif},indent=2))
