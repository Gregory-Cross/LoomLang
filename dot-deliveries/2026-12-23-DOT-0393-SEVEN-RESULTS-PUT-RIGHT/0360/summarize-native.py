from pathlib import Path
import collections,json
D=Path(__file__).resolve().parent
rows=[json.loads(x) for x in (D/'R1-NATIVE-PLAN.jsonl').read_text().splitlines()]
expected={x['key']:x for x in rows};assert len(expected)==len(rows)==321
raw=(D/'R1-NATIVE-REPLAY.jsonl').read_bytes()
pieces=raw.splitlines(keepends=True)
tail=None
if pieces and not pieces[-1].endswith(b'\n'):
 tail=pieces.pop().hex()
actual={}
counts=collections.Counter()
for line in pieces:
 x=json.loads(line)
 k=x['key'];assert k in expected and k not in actual;krow=expected[k]
 assert x['cohort']==krow['cohort']
 a=krow['expected']
 match=x['status']=='RETURN' and all(x[z]==a[z] for z in ('result','W','C','E'))
 assert match==x['match']
 actual[k]=x
 counts[(x['cohort'],x['status'],x['match'],str(x.get('cap')))]+=1
not_logged=[dict(key=r['key'],cohort=r['cohort']) for r in sorted(rows,key=lambda r:r['cohort']!='new') if r['key'] not in actual]
out=dict(planned=len(rows),logged=len(actual),campaign_exit=int((D/'R1-native-replay.exit').read_text()),counts=[dict(cohort=c,status=s,match=m,cap=cap,count=v) for (c,s,m,cap),v in sorted(counts.items())],not_logged=not_logged,partial_line_hex=tail,mismatches=[x for x in actual.values() if not x['match']],first_not_logged_may_have_been_in_flight=bool(not_logged))
print(json.dumps(out,indent=2,ensure_ascii=False))
