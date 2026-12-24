"""Portable Python exact byte digest comparer; evaluator command argv follows --."""
import json,sys,pathlib,subprocess,hashlib,threading,io
p=pathlib.Path(__file__).resolve().parent
args=sys.argv[1:];chosen=set()
while len(args)>=2 and args[0]=='--case':chosen.add(args[1]);args=args[2:]
args=args[1:] if args and args[0]=='--' else args
if not args:raise SystemExit('Usage: python run.py -- evaluator [fixed args ...]')
bad=total=0
for f in sorted(p.glob('answers-*.jsonl')):
 for line in f.read_text(encoding='utf8').splitlines():
  r=json.loads(line)
  if chosen and r['name'] not in chosen:continue
  path=p/'documents'/f'{r["name"]}.json'
  if path.exists():raw=path.read_bytes()
  else:raw=b''.join(x.read_bytes() for x in sorted(path.parent.glob(path.name+'.part-*')))
  assert hashlib.sha256(raw).hexdigest()==r['document_sha256'];doc=json.loads(raw);assert raw.endswith(b'\n');raw=raw[:-1]
  for o,w in r['answers'].items():
   total+=1;h=hashlib.sha256();size=err=0;timed=[False]
   with subprocess.Popen([*args,doc['batch']+'/'+doc['start'],o,'program-stdin',str(len(raw))],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE) as x:
    def give():
     try:x.stdin.write(raw);x.stdin.close()
     except OSError:pass
    errors=[]
    def drain():
     while True:
      chunk=x.stderr.read(65536)
      if not chunk:break
      errors.append(len(chunk))
    def stop():timed[0]=True;x.kill()
    t=threading.Thread(target=give,daemon=True);e=threading.Thread(target=drain,daemon=True);t.start();e.start();timer=threading.Timer(60 if r['name'].startswith('counter-') else 20,stop);timer.start();over=False
    try:
     while True:
      chunk=x.stdout.read(65536)
      if not chunk:break
      size+=len(chunk);h.update(chunk)
      if size>max(16*1024*1024,w['bytes']+65536):over=True;x.kill();break
     code=x.wait()
    finally:timer.cancel();t.join(1);e.join(1)
   ok=not timed[0] and not over and code==w['exit'] and not errors and size==w['bytes'] and h.hexdigest()==w['sha256']
   state='MATCH' if ok else 'NOT RUN limit' if timed[0] or over else 'DIFFERENT'
   bad+=not ok;print(r['name'],o,state,flush=True)
print(total,'purchases;',bad,'not matching or not run')
sys.exit(bool(bad))
