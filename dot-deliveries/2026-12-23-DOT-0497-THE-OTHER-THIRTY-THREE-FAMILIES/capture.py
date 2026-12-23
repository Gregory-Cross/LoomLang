from pathlib import Path
import hashlib,json,subprocess
q=Path(__file__).resolve().parent.parent;p=q/'delivery/second-set';h=lambda x:hashlib.sha256(x).hexdigest()
rows=[];out=[]
for n,dig in json.loads((p/'selection.json').read_text()).items():
 raw=(p/'documents'/n).read_bytes();assert h(raw)==dig;d=json.loads(raw);raw=raw[:-1];ans={}
 for o in ('ordinary','linked-exact'):
  r=subprocess.run([str(q/'build/evaluator'),d['batch']+'/'+d['start'],o,'program-stdin',str(len(raw))],input=raw,capture_output=True,timeout=20)
  ans[o]={'sha256':h(r.stdout),'bytes':len(r.stdout),'exit':r.returncode,'stderr_sha256':h(r.stderr),'stderr_bytes':len(r.stderr)}
 ok=all(x['exit']==0 and not x['stderr_bytes'] and x['bytes']<=200000 for x in ans.values())
 out.append(dict(name=d['start'],document=dig,eligible=ok,answers=ans))
 if ok:rows.append(dict(name=d['start'],document=dig,answers=ans))
(p/'expected.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in rows));(p/'capture.json').write_text(json.dumps(out,indent=2)+'\n');print(len(rows),len(out))
