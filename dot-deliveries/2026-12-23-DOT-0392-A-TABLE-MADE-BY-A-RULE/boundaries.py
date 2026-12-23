from evaluator import *
from pathlib import Path
import json
P=Path(__file__).parent
def defn(e):return {'main':{'params':['n'],'body':e}}
T=['table','i',['var','n'],['var','i']]
cases=[
 ('zero',defn(T),0,(3,1),'return',[3,1],['tuple']),
 ('exact',defn(T),2,(13,5),'return',[13,5],['tuple',0,1]),
 ('reserve-c',defn(T),2,(100,2),'stop',[2,0],'table.reserve'),
 ('reserve-w',defn(T),2,(4,100),'stop',[2,0],'table.reserve'),
 ('index0',defn(T),2,(5,3),'stop',[5,3],'table.index'),
 ('index0-c',defn(T),2,(100,3),'stop',[5,3],'table.index'),
 ('body0',defn(T),2,(7,4),'stop',[7,4],'local'),
 ('fill0',defn(T),2,(8,4),'stop',[8,4],'table.fill'),
 ('index1',defn(T),2,(9,4),'stop',[9,4],'table.index'),
 ('body1',defn(T),2,(11,5),'stop',[11,5],'local'),
 ('fill1',defn(T),2,(12,5),'stop',[12,5],'table.fill'),
 ('wrong-bound',defn(T),(),(4,0),'return',[4,0],serial(NONE)),
 ('huge-bound',defn(T),2**100,(100,100),'stop',[2,0],'table.reserve'),
 ('nested',defn(['table','i',['var','n'],['table','j',['var','i'],['var','j']]]),2,(20,9),'return',[20,9],['tuple',['tuple'],['tuple',0]]),
 ('unmatched',dict(defn(['table','i',['var','n'],['call','f',['var','i']]]),f={'params':['x'],'rules':[{'patterns':[['con','option',1,[['var','v']]]],'body':['var','v']}]}),1,(100,100),'failure',[8,3],None),
 ('ordinary-work',defn(['add',['var','n'],['lit',2]]),5,(35,3),'stop',[3,0],'add'),
 ('physical-model-cap',defn(T),10001,(1000000,1000000),'incomplete',[10004,10002],None)]
with open(P/'BOUNDARY-INPUTS.json','w') as f:json.dump([{'key':k,'defs':d,'arg':serial(a),'grant':g,'expected_kind':kind,'expected_paid':paid,'expected':e} for k,d,a,g,kind,paid,e in cases],f,ensure_ascii=False,indent=2)
with open(P/'BOUNDARIES.jsonl','w') as f:
 for k,d,a,g,kind,paid,ex in cases:
  m=Meter(d,g,trace=True);r=m.run(a);exact=r['kind']==kind and m.paid==paid and (r['result']==ex if kind=='return' else r['event']['event']==ex if kind=='stop' else True)
  print(json.dumps({'key':k,'result':r,'expected_kind':kind,'expected_paid':paid,'expected':ex,'actual_match':exact,'semantic_pass':exact and kind!='incomplete',**m.report(),'trace':m.trace},ensure_ascii=False,separators=(',',':')),file=f)
  print(k,exact,r['kind'],m.paid)
