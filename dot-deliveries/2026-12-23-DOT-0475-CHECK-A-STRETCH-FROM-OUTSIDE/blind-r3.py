import pathlib,subprocess,json,time,hashlib,resource,random
D=pathlib.Path(__file__).resolve().parent;Q=D.parent;W=Q/'work/blind-plants'
resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30))
def run(args):
 t=time.monotonic()
 try:p=subprocess.run(['python','-B',str(D/'stretch.py'),*args],capture_output=True,timeout=5);return dict(exit=p.returncode,seconds=time.monotonic()-t,response=json.loads(p.stdout))
 except Exception as e:return dict(status='UNKNOWN',reason=type(e).__name__)
for k,p in enumerate(sorted(W.glob('P[0-9][0-9][0-9]'))):
 s=p/'start.json';r=p/'record.jsonl';m=p/'manifest.json';states=json.loads(m.read_bytes())['states'];js=list(range(len(states)-1));random.Random(475+k).shuffle(js);checks=[];files=[]
 for j in js:
  a=run(['check',str(s),str(r),str(m),str(j)]);checks.append(dict(index=j,**a))
  if a.get('exit')==0:
   f=p/f'checked-{j}.json';f.write_text(json.dumps(a['response'])+'\n');files.append(str(f))
 b=run(['join',str(s),str(m),*files])
 with (D/'BLIND-R3-RUNS.jsonl').open('a') as out:out.write(json.dumps(dict(id=p.name,checks=checks,join=b))+'\n')
