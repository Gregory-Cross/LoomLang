"""Public-field and prior exact-wire replay, distinctly labelled."""
import pathlib,subprocess,json,hashlib,sys,resource,threading
resource.setrlimit(resource.RLIMIT_AS,(4*1024**3,4*1024**3))
p=pathlib.Path(__file__).resolve().parent;bad=0;total=0
for mode,file in [('projection','expected.jsonl'),('wire','prior-wire.jsonl')]:
 for line in (p/file).read_text().splitlines():
  r=json.loads(line);raw=(p/'documents'/f'{r["name"]}.json').read_bytes();assert hashlib.sha256(raw).hexdigest()==r['document_sha256'];d=json.loads(raw);raw=raw[:-1]
  for o,w in r['answers'].items():
   total+=1;h=hashlib.sha256();size=0;tail=b'';err=0;cap=16*1024*1024 if mode=='wire' else 200000;over=False
   with subprocess.Popen([sys.argv[1],d['batch']+'/'+d['start'],o,'program-stdin',str(len(raw))],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE) as x:
    def give():
     try:x.stdin.write(raw);x.stdin.close()
     except OSError:pass
    def drain():
     nonlocal_dummy=None
     while True:
      chunk=x.stderr.read(65536)
      if not chunk:break
      errors.append(len(chunk))
    errors=[];t=threading.Thread(target=give,daemon=True);e=threading.Thread(target=drain,daemon=True);t.start();e.start()
    timer=threading.Timer(20,x.kill);timer.start()
    try:
     while True:
      b=x.stdout.read(65536)
      if not b:break
      size+=len(b);h.update(b)
      if size>cap:over=True;x.kill();break
      if mode=='projection':tail+=b
     code=x.wait()
    finally:timer.cancel();t.join(1);e.join(1)
   if over:state='NOT RUN answer cap'
   elif code!=0 or errors:state='NOT RUN or different exit/diagnostic'
   elif mode=='wire':state='MATCH' if h.hexdigest()==w['sha256'] and size==w['bytes'] else 'DIFFERENT'
   else:
    try:
     last=json.loads(tail.rstrip(b'\n').split(b'\n')[-1]);got={k:v for k,v in last['projection'].items() if k in ('result','stop','selected_debit','available')}
     state='MATCH' if last['kind']=='public-projection' and got==w else 'DIFFERENT'
    except (ValueError,KeyError,IndexError):state='UNREADABLE'
   bad+=state!='MATCH';print(mode,r['name'],o,state)
print(total,'purchases',bad,'nonmatches/limits; modes differ')
sys.exit(bool(bad))
