from pathlib import Path
import subprocess,os,json
Q=Path(__file__).resolve().parents[1];W=Q/'work';D=Q/'delivery'
index=D/'INDEX.tsv';bank=W/'requests.jsonl';runner=D/'runner.py';lines=bank.read_bytes().splitlines(keepends=True)
(W/'empty.tsv').write_text('id\texpected\trequest_sha256\n');(W/'empty.jsonl').write_bytes(b'')
(W/'duplicate.jsonl').write_bytes(b''.join(lines[:-1]+[lines[0]]))
x=json.loads(lines[0]);x['request']['question']='new question';(W/'bad-hash.jsonl').write_bytes(json.dumps(x).encode()+b'\n'+b''.join(lines[1:]))
cases=[('empty-index',W/'empty.tsv',bank,'right',2),('empty-bank',index,W/'empty.jsonl','right',2),('missing',index,W/'not-present.jsonl','right',2),('duplicate',index,W/'duplicate.jsonl','right',2),('bad-hash',index,W/'bad-hash.jsonl','right',2)]+[('always-'+k,index,bank,k,1) for k in ('right','wrong','unknown')]
logs=[]
for n,i,b,v,expected in cases:
 p=subprocess.run(['python','-B',str(runner),str(i),str(b),'--','/bin/echo',v],capture_output=True,timeout=180,env={**os.environ,'CHECK_LOCK':str(Q.parent/'loom-workshop-r5/build.lock')})
 last=p.stdout.decode().splitlines()[-1:] if p.stdout else []
 logs.append(dict(case=n,expected_exit=expected,exit=p.returncode,summary=last,stderr=p.stderr.decode().replace(str(Q.parent),'<SCRATCH>')))
 print(n,p.returncode,expected,last,flush=True);assert p.returncode==expected
(D/'RUNNER-CONTROLS.json').write_text(json.dumps(logs,indent=2)+'\n')
