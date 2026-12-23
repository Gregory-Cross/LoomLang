from pathlib import Path
import json,subprocess,hashlib
P=Path(__file__).parent;Q=P.parent;clone=Q/'visitor-command-test/LoomLang';record=Q/'visitor-command-test/loom-linux/record.jsonl';raw=record.read_bytes();lines=raw.splitlines(keepends=True)
x=json.loads(lines[3]);x['event_debit']=[32,3];corrupt=b''.join(lines[:3])+(json.dumps(x,separators=(',',':'))+'\n').encode()+b''.join(lines[4:])
x=json.loads(lines[-1]);x['projection']['result']=999;fake=b''.join(lines[:-1])+(json.dumps(x,separators=(',',':'))+'\n').encode()
with open(P/'RECORD-HELPER-CONTROLS.jsonl','w') as f:
 for k,b,e in [('changed-debit',corrupt,1),('missing-ending',b''.join(lines[:-1]),1),('changed-result',fake,0)]:
  record.write_bytes(b);r=subprocess.run(['python3','docs/start/read_record.py','../loom-linux/record.jsonl'],cwd=clone,capture_output=True,timeout=12)
  print(json.dumps({'key':k,'status':r.returncode,'expected':e,'match':r.returncode==e,'stdout':r.stdout.decode(),'stderr':r.stderr.decode(),'sha256':hashlib.sha256(b).hexdigest()}),file=f)
 record.write_bytes(raw)
