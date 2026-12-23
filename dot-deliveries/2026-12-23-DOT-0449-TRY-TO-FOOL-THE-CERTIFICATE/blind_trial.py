"""Score frozen independent text/start pairs, not native executions."""
import pathlib,hashlib,json,collections
import checker as new,checker_original as old
D=pathlib.Path(__file__).resolve().parent
Q=D.parent; B=Q/'blind'
def sha(x):return hashlib.sha256(x).hexdigest()
# parent frozen artifact; do not change it.
for l in (B/'FREEZE.sha256').read_text().splitlines():
 h,p=l.split('  ',1);assert sha((B/p).read_bytes())==h,p
rows=[]
for x in json.loads((B/'RULES.json').read_text()):
 d=(B/x['start']).read_bytes(); c=(B/x['mutant']).read_bytes()
 g=(Q/'inputs'/x['good_c']).read_bytes();d0=(Q/'inputs'/x['good_document']).read_bytes();m=(Q/'inputs'/x['meta']).read_bytes()
 for b,k in [(d,'start_sha256'),(c,'mutant_sha256'),(g,'good_c_sha256'),(d0,'good_document_sha256'),(m,'meta_sha256')]:
  assert sha(b)==x[k],x['id']
 doc=json.loads(d);base=json.loads(d0)
 r={'id':x['id'],'rule':x['rule'],'base':x['base'],'sha256':sha(c),'start_sha256':sha(d),
    'old_baseline_exact_start':old.check(base,g),'new_baseline_exact_start':new.check(base,g),
    'old_good_text_at_test_start':old.check(doc,g),'new_good_text_at_test_start':new.check(doc,g),
    'old_mutant':old.check(doc,c),'new_mutant':new.check(doc,c),
    'native_status':'NOT_RUN','conditional_expected_difference':x['expected_difference']}
 assert r['old_baseline_exact_start'][0] and r['new_baseline_exact_start'][0],x['id']
 r['checker_evidence']='text-refusal' if r['new_good_text_at_test_start'][0] and not r['new_mutant'][0] else 'source-or-binding-confounded' if not r['new_good_text_at_test_start'][0] else 'accepted'
 rows.append(r)
(D/'BLIND-RESULTS.jsonl').write_text(''.join(json.dumps(r,sort_keys=True)+'\n' for r in rows))
print('rows',len(rows),'distinct',len({x['sha256'] for x in rows}),'checker evidence',collections.Counter(x['checker_evidence'] for x in rows),'accepted old/new',sum(x['old_mutant'][0] for x in rows),sum(x['new_mutant'][0] for x in rows))
print('baseline confounds',[x['id'] for x in rows if not x['new_good_text_at_test_start'][0]])
