"""Transcribe the two independent hand reports' ending/sample predictions before comparing."""
import json,pathlib,sys,collections
r=pathlib.Path(sys.argv[1]);a=list(map(json.loads,(r/'work/final-comparison.jsonl').read_text().splitlines()));actual={(x['name'],x['observer']):x for x in a}
# name, ending, intended result/stop cause/axis or pre-entry cause, selected debit, available.
rows=[
('row-top-entry-before','stop','why',[0,0],[1000000000,1000000000]),
('row-get-outside-work','stop','work',[0,0],[4,0]),
('refuses-a-stop-in-no-definition','document-error',None,None,None),
('or-of-equal-widths-refused-for-work','stop','work',[0,0],[32,3]),
('refuses-an-entry-with-two-parameters','document-error',None,None,None),
('bare-none-bound-by-a-let','return','option.0(⟨⟩)',[1,0],[0,0]),
('self-call-not-in-last-place','return',36,[1,0],[554,33]),
('stops-with-a-cause-outside-ASCII','stop','é≤𝔽 /',[1,0],[999999999,1000000000]),
('refuses-a-loose-site-under-rules','document-error',None,None,None),
('row-local-read-commit','stop','why',[1,0],[0,0]),
('row-literal-read-commit','stop','why',[1,0],[0,0]),
('two-calls-that-give-a-bare-none','return','⟨option.0(⟨⟩),option.0(⟨⟩)⟩',[5,3],[0,0]),
('utf8-edges','return',5,[1,0],[0,0]),
('refuses-no-hash','document-error',None,None,None),
('report-empty-grant','pre-entry','missing-required-grant',None,None),
('read-stopped-at-its-hold','stop','timer',[0,0],[999999999,1000000000]),
('analysis-inside-a-shared-operand','return',2,[24,2],[0,0]),
('row-compare-wrong-kind-work','stop','work',[0,0],[4,0]),
('row-case-form-before','stop','why',[0,0],[999999998,1000000000]),
('rules-that-nobody-calls','return','option.0(⟨⟩)',[5,0],[0,0]),
('64-open-and-a-call-in-last-place','return',0,[1,0],[999999997,1000000000]),
('branch-twice-of-choice-declared-twice','document-error',None,None,None),
('equal-value-formed-twice','return','⟨9,9,order.1(⟨⟩)⟩',[13,4],[0,0]),
('refuses-a-pattern-with-two-children','document-error',None,None,None),
('refuses-a-sign','document-error',None,None,None),
('refuses-an-arm-in-the-else','document-error',None,None,None),
('refuses-an-unknown-call','document-error',None,None,None),
('refuses-close-angle-in-choice','document-error',None,None,None),
('refuses-more-in-context','document-error',None,None,None),
('refuses-open-angle-in-choice','document-error',None,None,None),
('refuses-root-and-rules','document-error',None,None,None),
('row-compare-different-width-before','stop','why',[0,0],[999999997,1000000000]),
('row-divmod-funded-before','stop','why',[0,0],[999999997,1000000000]),
('row-get-inside-before','stop','why',[0,0],[999999997,1000000000]),
('row-get-outside-hold','stop','why',[0,0],[5,0]),
('row-get-wrong-kind-commit','stop','why',[6,0],[0,0]),
('row-length-tuple-hold','stop','why',[0,0],[3,2]),
('row-length-wrong-kind-commit','stop','why',[4,0],[0,0]),
('row-local-read-hold','stop','why',[0,0],[1,0]),
('ruled-call-stopped-hold','stop','why',[0,0],[999999998,1000000000])]
out=[]
for n,end,v,de,av in rows:
 for o in ('ordinary','linked-exact'):
  x=actual[n,o];p=x['public'];detail=x['detail'];value=p.get('result') if end=='return' else detail.get('axis',detail.get('cause')) if end=='stop' else detail.get('cause') if end=='pre-entry' else None
  good=x['ending']==end and value==v and (o!='linked-exact' or de is None or (p.get('selected_debit'),p.get('available'))==(de,av))
  out.append(dict(name=n,observer=o,predicted=[end,v,de,av] if o=='linked-exact' else [end,v],actual=[x['ending'],value,p.get('selected_debit'),p.get('available')],agree=good,digest=x['model_sha'],whole_ref_agrees=x['agree']))
print(json.dumps(out,ensure_ascii=False,indent=2))
