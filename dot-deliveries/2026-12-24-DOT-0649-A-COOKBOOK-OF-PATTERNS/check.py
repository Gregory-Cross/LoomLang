"""Check page and all frozen healthy/mistake ledgers against exact source files. Optional fresh execution is run-text.py / run-mistakes.py."""
import hashlib,json,re
from pathlib import Path
d=Path(__file__).resolve().parent
H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
rows={r['name'].removesuffix('.loom'):r for r in map(json.loads,(d/'TEXT-RESULTS.jsonl').read_text().splitlines())}
plan=json.loads((d/'PLAN.json').read_text())
assert len(rows)==len(plan)==36
for p in plan:
 n=p['name'];r=rows[n]
 assert H(d/'text'/f'{n}.loom')==r['text_sha']
 assert H(d/'documents'/f'{n}.json')==r['doc_sha']
 e=r['evaluation'];assert e['kind']=='result' and str(e['result'])==str(p['expected']) and not e['reason'] and e['exit']==0
page=(d/'PATTERNS.md').read_text()
prices=re.findall(r'\*\*(\d+)/(\d+) → (\d+)/(\d+)\*\*',page)
assert len(prices)==10
for i,pr in enumerate(prices,1):
 names=[r for r in rows if r.startswith(f'{i:02}-')]
 a=next(r for r in names if r.endswith('-small'));b=next(r for r in names if r.endswith('-double'))
 assert list(map(int,pr))==rows[a]['evaluation']['paid']+rows[b]['evaluation']['paid']
for n in [4,8,32,64]:
 a=rows[f'tail-e3-tail-{n}']['evaluation'];b=rows[f'tail-e3-pending-{n}']['evaluation']
 assert a['paid']==rows[f'tail-e4-tail-{n}']['evaluation']['paid']
 assert b['paid']==rows[f'tail-e4-pending-{n}']['evaluation']['paid']
 assert f"|{n}|{a['paid'][0]}/{a['paid'][1]}|{b['paid'][0]}/{b['paid'][1]}|" in page
for ed in [3,4]:
 assert f"E{ed} "+("last/pending record bytes " if ed==3 else "")+f"{rows[f'tail-e{ed}-tail-64']['evaluation']['bytes']}/{rows[f'tail-e{ed}-pending-64']['evaluation']['bytes']}" in page
errors=list(map(json.loads,(d/'MISTAKES-RESULTS.jsonl').read_text().splitlines()))
assert len(errors)==10
for r in errors:
 assert H(d/'mistakes'/f"{r['name']}.json")==r['start_sha']
 assert r['message'] in (d/'MISTAKES.md').read_text()
 assert r['kind'] in ['document-refused','pre-entry','result','stop']
readers=list(map(json.loads,(d/'reader/RESULTS.jsonl').read_text().splitlines()))
assert len(readers)==2
for r,expected in zip(readers,['option.1(8)','option.0(⟨⟩)']):
 n=r['name'];e=r['evaluation']
 assert H(d/'reader'/n)==r['text_sha'] and H(d/'reader'/n.replace('.loom','.json'))==r['doc_sha']
 assert e['kind']=='result' and e['result']==expected and not e['reason']
 assert f"**{e['paid'][0]}/{e['paid'][1]}**" in page
print('36 frozen source/result/price rows, 10 mistake rows, page figures checked')
