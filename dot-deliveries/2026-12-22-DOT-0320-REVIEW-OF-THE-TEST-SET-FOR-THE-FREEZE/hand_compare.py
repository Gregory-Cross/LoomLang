"""Compare the already-frozen manual hand ledger; no native execution.
Numerical table below is a structured transcription after freeze of HAND-RECORDS.md.
"""
import gzip,json,hashlib,csv,pathlib
S=pathlib.Path('../suite/set')
rows={r['name']:r for r in map(json.loads,open(S/'EXPECTED.jsonl'))}
records={}
for l in gzip.open(S/'records-today.jsonl.gz','rt'):
 n,o,t=json.loads(l);records[n,o]=t
def live(end,w,c,e,result=None,selected=None,available=None):
 d={'exit':0,'ending':end,'W':w,'C':c,'events':e,'result':result}
 if selected is not None:d.update(selected=selected,available=available)
 return d
def report(cause):return {'exit':0,'ending':'report','cause':cause}
def err(n=None,ending='document error'):return {'exit':2,'ending':ending if n is None else str(n)+' grounds','grounds':n}
pred={}
def both(n,ordinary,linked=None):pred[n]=[ordinary,linked if linked is not None else ordinary]
for phase in ('before-quote','hold'):both('stop-'+phase+'-at-an-add',live('stop '+phase,4,0,5,'power-loss'),live('stop '+phase,4,0,5,'power-loss',[0,0],[95,99]))
both('stop-commit-at-an-add-with-its-exact-price',live('stop commit',27,1,4,'timer'),live('stop commit',27,1,4,'timer',[24,1],[0,0]))
both('stop-hold-at-the-entry',live('stop hold',0,0,1,'power-loss'),live('stop hold',0,0,1,'power-loss',[0,0],[99,99]))
both('cut-of-construction-gives-the-work-back',live('cut construction',3,0,4),live('cut construction',3,0,4,None,[0,0],[29,0]))
both('cut-of-work-and-construction-in-compare-names-work',live('cut work',3,0,4),live('cut work',3,0,4,None,[0,0],[2,0]))
both('cut-of-work-and-construction-names-work',live('cut work',3,0,4),live('cut work',3,0,4,None,[1,0],[5,1]))
both('cut-of-work-in-sub-equal-widths',live('cut work',3,0,4))
both('cut-of-work-in-sub-one-wider',live('cut work',3,0,4))
both('a-failure-ends-everything-without-a-cut',live('failure',4,0,4,['f',[1]]))
both('a-refused-call-with-rules-tries-none',live('cut work',2,0,3))
both('report-no-grant-at-all',report('missing-required-grant'))
both('report-a-visit-of-zero',live('return',2,0,2,0),report('visit-zero'))
both('report-unknown-site',live('return',2,0,2,1),report('unknown-occurrence'))
both('report-an-empty-rule-list',err(2))
both('report-a-missing-analysis-row',report('missing-operation-row'),err(2))
both('five-grounds-in-declarations',err(5))
both('report-constructor-number-out-of-range',report('case-number-out-of-range'))
both('grounds-come-before-the-screen',report('unadmitted-handle'))
both('operand-of-compare-is-an-analysis',err(ending='analysis as operand'))
both('no-site-stands-apart',err())
both('binary-has-w-digits',err())
both('names-of-a-length-the-document-has',live('return',16,7,6,'⟨2,2⟩'))
both('one-site-at-both-places-of-a-prim',live('return',103,10,10,12),live('return',103,10,10,12,[1,0],[165,96]))
both('an-unmapped-number-runs-else',live('return',3,0,3,6))
both('analysis-of-an-empty-choice-is-covered',live('return',2,0,2,'option.0(⟨⟩)'))
both('stop-commit-at-the-second-visit',live('stop commit',15,6,9,'power-loss'),live('stop commit',15,6,9,'power-loss',[3,2],[92,97]))
both('report-selected-inner-entry-is-structural',live('return',4,0,4,1),report('structural-selection'))
both('report-repeated-branch-number-apart',report('duplicate-branch-number'))
both('report-uncovered-analysis',report('incomplete-case-coverage'))
both('report-undeclared-choice-in-a-pattern',report('undeclared-pattern-choice'))
with open('HAND-COMPARE.jsonl','w') as f:
 for n,ps in pred.items():
  for o,want in zip(('ordinary','linked-exact'),ps):
   have=rows[n]['today'][o];actual={k:have['result']['cause'] if k=='cause' else have[k] for k in want}
   assert actual==want,(n,o,want,actual)
   f.write(json.dumps({'name':n,'source':rows[n]['source'],'observer':o,'hand':want,'author_subset':actual,'agree':True},ensure_ascii=False)+'\n')
print('31 documents 62 observer hand semantic ledgers match',sum(rows[n]['source']=='new' for n in pred),'author-new')
# Exact known pre-entry report records from derived source fields, not full event wire.
def loc(kind,**kw):return {'kind':kind,**kw}
def exact(n,o,category,cause,locus,**extras):
 d=json.load(open(S/(n+'.json')))
 r={'batch':d['batch'],'start':d['start'],'observer':o,'kind':'pre-entry','report':{'category':category,'cause':cause,'detail':cause,'phase':'pre-entry','subject':{'kind':'program','program':d['context']['program']},'locus':locus,**extras}}
 t=json.dumps(r,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n'
 return {'name':n,'observer':o,'record':t,'sha256':hashlib.sha256(t.encode()).hexdigest(),'equal':t==records.get((n,o))}
cases=[
('report-no-grant-at-all',('ordinary','linked-exact'),'configuration','missing-required-grant',loc('export',export='b'),{}),
('report-a-visit-of-zero',('linked-exact',),'configuration','visit-zero',loc('selection',selection=['d','n0',0]),{}),
('report-unknown-site',('linked-exact',),'configuration','unknown-occurrence',loc('selection',selection=['d','y',1]),{}),
('report-a-missing-analysis-row',('ordinary',),'profile','missing-operation-row',loc('occurrence',definition='d',occurrence='x'),{'operation':'analysis','profile':'a3a-pair'}),
('report-constructor-number-out-of-range',('ordinary','linked-exact'),'admission','case-number-out-of-range',loc('constructor',definition='d',occurrence='x'),{'choice':'a','alternative':2,'count':2}),
('grounds-come-before-the-screen',('ordinary','linked-exact'),'admission','unadmitted-handle',loc('handle',admission_map='M',offered=['k']),{}),
('report-selected-inner-entry-is-structural',('linked-exact',),'admission','structural-selection',loc('selection',selection=['f','entry',1]),{}),
('report-repeated-branch-number-apart',('ordinary','linked-exact'),'admission','duplicate-branch-number',loc('occurrence',definition='d',occurrence='x'),{'choice':'a','position':2,'alternative':1,'count':2}),
('report-uncovered-analysis',('ordinary','linked-exact'),'admission','incomplete-case-coverage',loc('occurrence',definition='d',occurrence='x'),{}),
('report-undeclared-choice-in-a-pattern',('ordinary','linked-exact'),'admission','undeclared-pattern-choice',loc('rule-head',definition='f',rule=0,parameter_position=1,payload_depth=1),{'choice':'z'})]
r=[exact(n,o,ca,c,l,**e) for n,obs,ca,c,l,e in cases for o in obs]
with open('HAND-EXACT.jsonl','w') as f:
 for x in r:f.write(json.dumps(x,ensure_ascii=False)+'\n')
print('exact pre-entry bytes',sum(x['equal'] for x in r),'of',len(r))
assert all(x['equal'] for x in r)
