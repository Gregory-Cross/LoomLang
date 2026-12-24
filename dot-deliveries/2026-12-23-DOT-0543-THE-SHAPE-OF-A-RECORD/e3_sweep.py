import json,pathlib,subprocess,hashlib,time,collections,sys
from check_shape import check_line,wire
P=pathlib.Path;s=json.load(open('delivery/E3-schema.json'));p=P('inputs/compiler/m2/editions/E3/EDITION.md');n=0;bad=0
for l in p.read_bytes().split(b'\n'):
 if l.startswith(b'{'):
  try:x=json.loads(l)
  except ValueError:continue
  if x.get('kind') not in ('private-event','private-structure','public-projection','pre-entry'):continue
  n+=1;ok,msg=check_line(s,l+b'\n');bad+=not ok;print(json.dumps(dict(case='page-example',line=n,fit=ok,reason=msg,sha256=hashlib.sha256(l+b'\n').hexdigest())))
if '--page' in sys.argv:sys.exit(bool(bad))
exe=P('native-build/evaluator').resolve();starts=json.load(open('inputs/reference/ocaml/a3b-program-starts.json'));tot=collections.Counter();h=hashlib.sha256();bytesn=0
for x in starts:
 raw=wire(x);key=x['batch']+'/'+x['start']
 for obs in ('ordinary','linked-exact'):
  proc=subprocess.run([str(exe),key,obs,'program-stdin',str(len(raw))],input=raw,capture_output=True,timeout=15);tot['offers']+=1;h.update(proc.stdout);bytesn+=len(proc.stdout);bads=[]
  for i,l in enumerate(proc.stdout.splitlines(keepends=True),1):
   ok,msg=check_line(s,l);tot['fit' if ok else 'bad']+=1
   if not ok:bads.append(dict(line=i,reason=msg,sha256=hashlib.sha256(l).hexdigest()))
  if proc.returncode not in (0,2):tot['nonterminal']+=1
  if proc.returncode==2:tot['refusal']+=1
  print(json.dumps(dict(case=key,observer=obs,exit=proc.returncode,bytes=len(proc.stdout),sha256=hashlib.sha256(proc.stdout).hexdigest(),line_count=len(proc.stdout.splitlines()),bad=bads)),flush=True)
print(json.dumps(dict(totals=dict(tot),bytes=bytesn,sha256=h.hexdigest())),file=sys.stderr)
