"""Recompare exact first captures and mutate copied records only, not evaluator."""
import sys,pathlib,json,copy,importlib.util
P=pathlib.Path(__file__).resolve().parent
# module needs evaluator argv and lock solely for preflight; no native child is launched by import.
spec=importlib.util.spec_from_file_location('reader',P/'reach-run.py');M=importlib.util.module_from_spec(spec);spec.loader.exec_module(M)
panel={r['key']:r for r in json.load(open(P/'R1-REACH-PANEL.json'))}
results=[];matched=0
for r in map(json.loads,open(P/'R1-REACH-RUNS.jsonl')):
 row=panel[r['key']];obs=r['observer'];name=r['key']+'-'+obs
 S=P/'R1-REACH-RAW';a=(S/(name+'.stdout')).read_bytes();b=(S/(name+'.stderr')).read_bytes()
 assert M.sha(a)==r['stdout_sha256']and M.sha(b)==r['stderr_sha256']
 act,_=M.analyze(a,b,r['exit'],row['expected'],row['doc'],obs);ok,diff=M.expected_compare(act,row['expected']);matched+=ok
 results.append({'key':r['key'],'observer':obs,'match':ok,'diff':diff,'checks':act.get('checks',{}),'actual_class':act['class']})
(P/'R1-REACH-RECOMPARE.json').write_text(json.dumps(results,separators=(',',':'))+'\n')
print('recompare',matched,len(results))
def event(rs,site):return next(r for r in rs if r.get('kind')=='private-event'and r.get('site')==site)
def struct(rs,site,transition):return next(r for r in rs if r.get('kind')=='private-structure'and r.get('site')==site and r.get('transition')==transition)
def proj(rs):return rs[-1]['projection']
def setkey(a,k,v):
 if type(a)is dict:
  if k in a:a[k]=v;return True
  return any(setkey(x,k,v)for x in a.values())
 if type(a)is list:return any(setkey(x,k,v)for x in a)
 return False
def swap_cuts(rs):
 idx=[i for i,r in enumerate(rs)if r.get('transition')=='analysis-subject-cut'];assert len(idx)==2;rs[idx[0]],rs[idx[1]]=rs[idx[1]],rs[idx[0]]
def digit_order(rs):
 r=event(rs,'main.r');x=next(y for y in M.keys(r,'digit_reads'));assert len(x)>=4;x.reverse()
mutants=[
 ('else-missing','else-one-branch',lambda r:struct(r,'main.r','analysis-select')['selection'].update(kind='Q-CaseNone')),
 ('written-arm-position','branch-reversed',lambda r:struct(r,'main.r','analysis-select')['selection'].update(position=1)),
 ('get-first','get-second',lambda r:proj(r).update(result=0)),
 ('lost-carry','carry-bit4',lambda r:proj(r).update(result=15)),
 ('final-sample','inner-selected',lambda r:proj(r).update(available=event(r,'main.r')['settled'])),
 ('no-unreached','rule-unreached-work',lambda r:r.remove(struct(r,'main.r','rule-selection'))),
 ('sub-null-width','sub-work-unknown-C',lambda r:event(r,'main.r')['requested'].__setitem__(1,2)),
 ('wrong-cut-order','nested-subject-cut',swap_cuts),
 ('old-new-equal-name','two-equal-formations',lambda r:setkey(next(x for x in event(r,'main.b')['fragments']if x['phase']=='Stage'),'reference','fresh')),
 ('early-binder','nested-head',lambda r:setkey(event(r,'f.x'),'bound_at_prefix',4)),
 ('low-first','compare-high-to-low',digit_order),
 ('tuple3-low','tuple-three',lambda r:event(r,'main.r')['event_debit'].__setitem__(0,7)),
 ('second-arg-duplicated','multiargument',lambda r:proj(r).update(result='⟨1,1⟩')),
 ('activation-stays-two','call-of-call',lambda r:setattr_activation(r)),
 ('inner-tag-ignored','nested-head',lambda r:struct(r,'main.r','rule-selection').update(selection='unmatched')),
 ('builtin-none','builtin-analysis',lambda r:struct(r,'main.r','analysis-select')['selection'].update(kind='Q-CaseNone'))
]
def setattr_activation(rs):
 x=[r for r in rs if r.get('site')=='f.r'and r.get('kind')=='private-event'];assert len(x)==2;x[-1]['activation']=2
out=[]
for label,key,alter in mutants:
 row=panel[key];obs='linked-exact'if label=='final-sample'else'ordinary';a=(P/'R1-REACH-RAW'/(key+'-'+obs+'.stdout')).read_bytes();raw=[json.loads(l)for l in a.splitlines()];alter(raw)
 b=('\n'.join(json.dumps(x,ensure_ascii=False,separators=(',',':'))for x in raw)+'\n').encode()
 act,_=M.analyze(b,b'',0,row['expected'],row['doc'],obs);ok,diff=M.expected_compare(act,row['expected']);out.append({'fault':label,'key':key,'observer':obs,'detected':not ok,'diff':diff,'copied_stdout_sha256':M.sha(b)})
(P/'R1-RECORD-MUTATIONS.json').write_text(json.dumps(out,ensure_ascii=False,indent=1)+'\n')
print('copied record controls',sum(r['detected']for r in out),len(out))
assert matched==len(results)and all(r['detected']for r in out)
