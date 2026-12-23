"""No evaluator invocation: validate stored reference stream SHA == own baseline SHA, then mutate record fields.
Original lock wait expired before launch; this independently scoped fallback applies only to proven identical bytes.
"""
import pathlib,json,gzip,hashlib,base64,importlib.util,collections
from run import P,read_docs,jline
from reader_faults import hit
spec=importlib.util.spec_from_file_location('reader_mutate',P/'reader-mutate.py');rm=importlib.util.module_from_spec(spec);spec.loader.exec_module(rm)
Q=P.parent;old=next((Q/'inputs/cloud-deliveries').glob('*whole-test-set*'))/'set'
def rec(p):
 return {(a,b):c.encode() for a,b,c in map(json.loads,gzip.open(p/'records.jsonl.gz','rt',encoding='utf8',newline='\n'))}
records={'trial':rec(old),'patch':rec(Q/'set')}
docs={(g,n):b for g,n,b,_ in read_docs()}
base=list(map(json.loads,(P/'BASELINE.jsonl').open()));rows=[];unknown=[];matches=0;refuse=0
for x in base[:860]:
 g,n,o=x['group'],x['id'],x['observer'];rc,h=x['result']
 if rc==2 and x['reference']['exit']==2:refuse+=1;continue
 if rc!=0 or x['reference']['exit']!=0 or x['reference'].get('sha256')!=h:
  unknown.append([g,n,o]);continue
 b=records[g][n,o]
 assert hashlib.sha256(b).hexdigest()==h,(g,n,o)
 matches+=1
 for fault in sorted(hit(docs[g,n],o,rc,b)):
  rr,z=rm.change(fault,docs[g,n],o,rc,b)
  if (rr,z)!=(rc,b):rows.append(dict(fault=fault,group=g,id=n,observer=o,before=[rc,h],after=[rr,hashlib.sha256(z).hexdigest()]))
fam={f'R{i:02}':0 for i in range(1,21)}
for r in rows:fam[r['fault']]+=1
with (P/'READER-ARCHIVE-WITNESSES.jsonl').open('w')as f:
 for r in rows:f.write(jline(r))
(P/'READER-ARCHIVE-SUMMARY.json').write_text(json.dumps(dict(identical_success_streams=matches,identical_refusal_status=refuse,unavailable=unknown,original_hits=fam),indent=2)+'\n')
print(matches,refuse,len(unknown),fam)
