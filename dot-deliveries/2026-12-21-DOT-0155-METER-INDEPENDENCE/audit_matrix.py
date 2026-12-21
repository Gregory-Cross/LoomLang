"""Read emitted files only; audit rectangularity, grades and distinct lanes."""
from collections import Counter
import csv
import json
from pathlib import Path

root=Path(__file__).resolve().parent
with (root/'MATRIX.tsv').open(encoding='utf-8',newline='') as f:
    rows=list(csv.DictReader(f,delimiter='\t'))
supplier=json.loads((root/'INVENTORY.json').read_bytes())
summary=json.loads((root/'SUMMARY.json').read_bytes())
table={z['id']:z for z in summary['mutations']}
assert len(rows)==10080
assert len({(r['mutation'],r['case'],r['arm']) for r in rows})==10080
no_budget=set()
lane_grades=Counter()
for row in rows:
    assert None not in row and all(v is not None for v in row.values())
    m=int(row['mutation'])
    c=int(row['case'])
    assert 1<=m<=40 and 1<=c<=84
    assert row['lane']==('P' if c in (71,72) else 'I')
    lane_grades[row['lane'],row['arm'],row['grade']]+=1
    if row['exposure']=='V':
        assert row['first_changed_quote_step']!=''
    else:
        assert row['first_changed_quote_step']==''
        assert row['grade']=='A'
    if row['grade']=='G':
        assert row['budget']=='' and row['arm']!='fixed'
        no_budget.add((table[row['mutation']]['row'],table[row['mutation']]['component'],
                       supplier[c-1]['id']))
    else:
        assert int(row['budget'])>=0
    if row['grade']=='D':
        assert row['first_disagreement']!='' and row['disagreement_field']=='requested_quote'
    else:
        assert row['first_disagreement']==''
    if row['grade']=='F':
        assert row['first_same_request_doc_divergence']!='' and row['arm']=='shared'
    if row['grade']=='A':
        assert row['first_same_request_doc_divergence']==''
assert no_budget=={(n,'W','structural.'+n+'.one-less') for n in
                   ('entry','literal','variable','call')}|{('tuple','R','tuple.empty.one-less')}
assert sum(1 for r in rows if r['case']=='83' and r['arm']=='fixed' and r['grade']=='D')==40
assert sum(z for (lane,_,_),z in lane_grades.items() if lane=='P')==240
assert sum(z for (lane,_,_),z in lane_grades.items() if lane=='I')==9840
assert lane_grades['I','fixed','D']==532
assert lane_grades['P','fixed','D']==8
assert lane_grades['I','reader_only','D']==527
assert lane_grades['P','reader_only','D']==8
assert lane_grades['I','shared','F']==527
assert lane_grades['P','shared','F']==8
assert sum(z for (_,_,g),z in lane_grades.items() if g=='G')==10
print('matrix export: 10,080 unique rows; 9,840 integer-model and 240 symbolic; 10 invalid generations; line 83 fixed exposes all 40; PASS')
