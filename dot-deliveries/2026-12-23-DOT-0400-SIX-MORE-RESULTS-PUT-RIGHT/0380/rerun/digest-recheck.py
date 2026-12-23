import pathlib,sys,json,resource,hashlib,io,base64,lzma
P=pathlib.Path(__file__).resolve().parent/'work';sys.path.insert(0,str(P))
from model import *
from native import records,normcall
resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30))
D=P.parents[1];orig=P.parent/'originals'
pred={r['key']:r for r in map(json.loads,(orig/'PREDICTIONS.jsonl').open())};draw={r['key']:r['doc'] for r in map(json.loads,(orig/'DRAW.jsonl').open())}
rows={}
for r in list(map(json.loads,(D/'NATIVE-R0.jsonl').open()))+list(map(json.loads,(orig/'NATIVE.jsonl').open())):rows[r['key'],r['policy']]=r
for (k,p),r in rows.items():
 m=Model(draw[k],p,'none').run();z=pred[k][p]['base']
 assert r['trace_sha']==z['trace_sha']==sha(enc(m['trace'])) and r['struct_sha']==z['struct_sha']==sha(enc(m['struct'])) and r['calls_sha']==sha(enc([normcall(c)for c in m['calls']]))
 assert r['input_sha256']==sha(enc(draw[k])) and r['projection']['result']==m['terminal']['result'] and not r['stderr_bytes'] and r['exit']==0 and r['cap'] is None
print('PASS 6000 archived input/normal trace/struct/call digests and projected outcomes: prior captures, model rederived, not actual replay')
raw=json.loads(lzma.decompress(base64.b64decode((D/'RAW-CONTROLS.xz.b64').read_bytes())));data={r['path']:base64.b64decode(r['data'])for r in raw}
pr={(r['key'],r['policy']):r['base']for r in json.loads((P/'CONTROLS-MODEL.json').read_text())}
for r in json.loads((D/'CONTROLS-NATIVE.json').read_text()):
 n=f"control-{r['key']}-{r['policy']}";b=data[n+'.stdout'];e=data[n+'.stderr'];assert sha(b)==r['stdout_sha256'] and sha(e)==r['stderr_sha256'] and not e
 a=records(io.BytesIO(b));m=pr[r['key'],r['policy']];assert a['trace']==m['trace'] and a['peak']==m['peak']
print('PASS 16 ordinary raw controls exact trace and peak')
for r in json.loads((D/'LINKED-NATIVE.json').read_text()):
 n=f"linked-{r['key']}-{r['policy']}";b=data[n+'.stdout'];e=data[n+'.stderr'];assert sha(b)==r['stdout_sha256'] and sha(e)==r['stderr_sha256'] and not e
 a=records(io.BytesIO(b));m=pr[r['key'],r['policy']];q=a['projection'];assert a['trace']==m['trace'] and a['peak']==m['peak'] and q['selected_debit']==r['expected_debit'] and q['available']==r['expected_available']
print('PASS 10 linked raw controls exact sample, trace and peak, prior raw captures not rerun')
