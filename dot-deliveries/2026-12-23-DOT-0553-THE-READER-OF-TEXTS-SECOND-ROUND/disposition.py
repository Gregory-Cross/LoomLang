"""Separate repeat only reference outside/abort cases; report exit and generic class."""
import panel,json,subprocess,collections,pathlib,sys,hashlib
root=panel.root;out=panel.out;ev=pathlib.Path(sys.argv[3]).resolve();draw,_=panel.draws();cnt=collections.Counter()
for row in json.load(open(out/'EXEC-LEDGER.json')):
 if row[-1]!='reference outside/abort':continue
 family,n,obs,_=row
 b=(json.dumps(draw(int(n)),ensure_ascii=False,separators=(',',':'))+'\n').encode() if family=='drawn' else (root/'compiler/m2/editions/E3/tests/documents'/(n+'.json')).read_bytes()[:-1];d=json.loads(b)
 try:k=d.get('fixture_key') or d['batch']+'/'+d['start'];k.encode();assert '\0' not in k
 except Exception:k='start/unread'
 p=subprocess.run([str(ev),k,obs,'program-stdin',str(len(b))],input=b,capture_output=True,timeout=10)
 err=p.stderr.lower();typ='plain-refusal' if p.returncode==2 and not p.stdout and err and b'fatal error'not in err else 'fatal' if b'fatal error'in err or p.returncode<0 else 'other'
 cnt[family,p.returncode,typ,'duplicate pool values in draw' if family=='drawn' and d['pool']['x']==d['pool']['y'] else 'not narrowed']+=1
print(sorted(cnt.items()))
