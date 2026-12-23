from harness import *
# Freeze selection before patch, fixed sorted paths and document order, first 100 actual E3 writer-accepted documents.
def panel():
 result=[];seen=set()
 for p in sorted((S/'reference/ocaml').glob('*.json')):
  try: xs=json.loads(p.read_bytes())
  except:continue
  if not isinstance(xs,list):continue
  for i,d in enumerate(xs):
   try:
    profile=d['context']['descriptors']['profile']
    if profile not in ('a3a-pair','a3b-pair'):continue
    b=written(d);c,_=emit(b,'production')
    if sha(b) in seen:continue
    seen.add(sha(b));result.append((p.name,i,d,sha(b),sha(c)))
   except Exception:continue
   if len(result)==100: return result
 return result
phase=sys.argv[1]
if phase=='before':
 cases=panel();(D/'E3-PANEL.json').write_text(json.dumps([dict(file=p,index=i,input_sha256=h,text_sha256=c) for p,i,_,h,c in cases],indent=2)+'\n')
else:
 cases=[]
 for x in json.loads((D/'E3-PANEL.json').read_text()):
  p=x['file'];i=x['index'];d=json.loads((S/'reference/ocaml'/p).read_bytes())[i];b=written(d);c,_=emit(b,'production');assert sha(b)==x['input_sha256'];cases.append((p,i,d,x['input_sha256'],sha(c)))
for p,i,d,h,c in cases:
 r=trial(d,'ordinary');r.update(file=p,index=i,generated_sha256=c)
 print(json.dumps(r),flush=True)
