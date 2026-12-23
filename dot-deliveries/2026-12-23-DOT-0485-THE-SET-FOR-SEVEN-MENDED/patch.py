import pathlib,json,csv,difflib
q=pathlib.Path(__file__).resolve().parents[1];d=q/'delivery';s=next((q/'inputs/cloud-deliveries').glob('*set-for-seven'))/'set'
rows=[json.loads(l) for l in (d/'NEW-RESULTS.jsonl').open()]
assert len(rows)==40 and all(x['exact'] and x['exit']==0 for x in rows)
(d/'supplement-starts.jsonl').write_bytes((d/'NEW-STARTS.jsonl').read_bytes())
(d/'supplement-expected.tsv').write_text('name\tobserver\texit\tbytes\tsha256\n'+''.join('\t'.join(str(r[k]) for k in ('name','observer','exit','bytes','sha256'))+'\n' for r in rows))
readme=(s/'README.md').read_text()+'''
## Proposed boundary supplement

The original 508 documents and their expected records stay byte-for-byte unchanged.
The citation table is corrected separately where a mismatch was identified; this is
not a proof that every cited key is tested. A granted single admission ground gives a
report and exit 0; several grounds or a document error can give exit 2 and no record.
A return with a refusal/stop is not an abort; judge exact expected exit and output
together. A crash, timeout, unavailable build or incomplete prefix never passes.
The supplement contains 20 new documents with digest-only expected records:
\`python3 supplement-run.py './evaluator {key} {observer} program-stdin {bytes}'\`.
Both observers are required. This checker compares records, not a proof of semantic
correctness. A build may report resource limits distinct from semantic allowance.
The old small set's 174 documents are unchanged; a provisional expanded small set
runs those plus these 20 (194). No minimality assertion.
'''
(d/'README-revised.md').write_text(readme)
p=[]
def diff(old,new,name):
 p.extend(difflib.unified_diff(old.splitlines(keepends=True),new.splitlines(keepends=True),fromfile='a/set/'+name if old else '/dev/null',tofile='b/set/'+name))
diff((s/'SET.tsv').read_text(),(d/'SET-citations.tsv').read_text(),'SET.tsv')
diff((s/'README.md').read_text(),readme,'README.md')
for name in ['supplement-starts.jsonl','supplement-expected.tsv','supplement-run.py']:
 diff('',(d/name).read_text(),name)
(d/'set.patch').write_text(''.join(p))
