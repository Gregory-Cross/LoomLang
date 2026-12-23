"""Held-out reader hypotheses translated to first-visible-wire discrepancy predicates.
These are explicit record-level mutations when predicate fires, not independent end-to-end evaluator variants."""
import json,pathlib,base64,collections,copy,hashlib,sys
from run import module,bounded,mutants,read_docs,jline
P=pathlib.Path(__file__).resolve().parent
def hit(raw,obs,rc,b):
 if rc!=0:return set()
 rr=[json.loads(x)for x in b.split(b'\n')if x];ev=[x for x in rr if x['kind']=='private-event'];out=set()
 try:d=json.loads(raw)
 except Exception:d={}
 # exact wire hypotheses: any event matching the predicate can have the specified modification applied locally.
 if any(x['event']=='entry' and x.get('activation')is None for x in ev):out.add('R01')
 formed_empty=[];calls={x['committed_prefix_after']:x for x in ev if x['event']=='call' and x['debit_attempted']}
 for x in ev:
  fr={f['phase']:f for f in x['fragments']};q=fr.get('Quote',{});s=fr.get('Stage',{});r=x.get('event');src=x.get('source',{});ops=src.get('operands',[])
  ns=q.get('natural_add_price')or q.get('natural_sub_price')
  if r=='add' and len(ops)==2 and ops[0].get('site')==ops[1].get('site') and ops[0].get('paid_event')!=ops[1].get('paid_event'):out.add('R02')
  if r=='add' and ns and ns['R']>ns['m']:out.add('R03')
  if r=='sub' and 'natural'in s and s['natural']==0 and 'SizePass'in fr:
   reads=fr['SizePass']['digit_reads'];vals=[sum(y['digit']<<y['index'] for y in reads if y['position']==i)for i in(1,2)]
   if vals[0]<vals[1]:out.add('R04')
  if ns and fr.get('WorkCheck',{}).get('affordable')is False and 'width_evidence'in fr['WorkCheck']:out.add('R05')
  # R06: only nested numeric payload >1. Source ref resolved from document or already formed headers/slots.
  if r=='case' and q.get('contribution_reads',[{}])[0].get('contribution')==1 and ops:
   ref=ops[0].get('reference')
   pool=d.get('pool',{})
   def contents(z,visited=set()):
    if not isinstance(z,str) or z not in pool or z in visited:return []
    v=pool[z]
    if type(v)==int:return[v]
    if v[0]=='natural':return[int(v[2][::-1],2)]
    return sum((contents(a,visited|{z})for a in(v[1]if v[0]=='tuple'else[v[4]])),[])
   v=pool.get(ref)if isinstance(ref,str)else None
   if isinstance(v,list)and v[0]in ('tuple','case')and any(t>1 for t in contents(ref)):out.add('R06')
  if r=='tuple' and len(s.get('slots',[]))!=len({json.dumps(z,sort_keys=True)for z in s.get('slots',[])}):out.add('R07')
  if r=='tuple' and s.get('header')=={'kind':'tuple','arity':0}:
   if formed_empty and s.get('reference')not in formed_empty:out.add('R08')
   formed_empty.append(s.get('reference'))
  if r=='compare':
   w=s.get('order_witness',{})
   if w.get('method')=='digits' and type(w.get('first_difference'))is int and w['first_difference']>0:out.add('R09')
   if w.get('method')=='width' and w.get('digit_reads')==[]:out.add('R10')
  if r=='get':
   pos=fr.get('PositionCheck',{})
   if pos.get('arity')==0 and not pos.get('in_range')and pos.get('accesses')==[]:out.add('R11')
   if pos.get('in_range')and s.get('accesses') and s['accesses'][0].get('index')==0:out.add('R12')
  pc=fr.get('PairCheck',{})
  if pc.get('work_affordable')is False and pc.get('construction_affordable')is False and x.get('terminal',{}).get('stop',{}).get('axis')=='work':out.add('R13')
  if r=='call' and any(z.get('paid_event',{}).get('commit_ordinal')in calls for z in q.get('prepayment',[])):out.add('R15')
  if fr.get('HostStop',{}).get('after')=='hold' and 'Release'in fr and 'Stage'not in fr and 'Commit'not in fr:out.add('R18')
 for x in rr:
  if x.get('selection',{}).get('kind')=='Q-CaseNone' if isinstance(x.get('selection'),dict)else False:out.add('R14')
  if x.get('transition')=='rule-selection':
   if any(z.get('discarded_bindings') and z.get('failing_position',0)>1 for z in x.get('rejected',[])):out.add('R16')
   if x.get('selection')=='unmatched' and x.get('call_commit_ordinal'):out.add('R17')
 if ev and obs=='linked-exact' and rr[-1].get('projection',{}).get('available')!=ev[-1]['settled']:out.add('R19')
 if ev and obs=='ordinary':
  z=d.get('selection')
  if isinstance(z,list)and len(z)==3:
   defs=d.get('program',{}).get('definitions',{})
   if z[0]not in defs or (z[1]!='entry' and z[1]not in defs[z[0]]['sites']):out.add('R20')
 return out
def main():
 covers=json.loads((P/'COVER.json').read_text());selected={(x['group'],x['id'])for x in covers['selected']}
 m=module(compile(mutants.SRC,'model-mutant','exec'));rows=[];unknown=0
 for g,n,b,_ in read_docs():
  if g=='candidate' and (g,n)not in selected:continue
  for o in('ordinary','linked-exact'):
   r,_,rec=bounded(m,b,o)
   if type(r[0])!=int:unknown+=1;continue
   hits=hit(b,o,r[0],rec)
   if hits:rows.append(dict(group=g,id=n,observer=o,hits=sorted(hits)))
 fam={f'R{i:02}':dict(original=0,added=0)for i in range(1,21)}
 for r in rows:
  for x in r['hits']:fam[x]['added' if r['group']=='candidate'else'original']+=1
 with (P/'READER-HITS.jsonl').open('w')as f:
  for r in rows:f.write(jline(r))
 (P/'READER-SUMMARY.json').write_text(json.dumps(dict(unknown_cells=unknown,faults=fam),indent=2)+'\n')
 print(json.dumps(fam))
if __name__=='__main__':main()
