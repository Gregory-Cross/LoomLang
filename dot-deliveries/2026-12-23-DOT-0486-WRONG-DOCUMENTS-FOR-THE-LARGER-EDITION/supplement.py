import panel,copy,hashlib,json
from pathlib import Path
def gen():
 for label in ['plain','definition-entry','unused-site','empty-rules','rule-arity','duplicate-pattern','pattern-undeclared','pattern-range','case-undeclared','case-range','analysis-undeclared','branch-duplicate','branch-range','analysis-incomplete','analysis-a3a','rule-a3a','root-descriptor','root-range','root-two-paths','structural-selection','B14','schedule-structural','decl-repeat-builtin','rule-extra','scope-ambiguity','depth64','depth65']:
  x=copy.deepcopy(panel.base);x['start']='S-'+label;d=x['program']['definitions'];f=d['d'];x['pool']['z']=0
  f['sites']={'l':['local','d.x']};f['root']='l';x['selection']=['d','l',1]
  x['declarations']={'X':2}
  if label=='definition-entry':d['entry']=d.pop('d');x['program']['entry']='entry';d['entry']['sites']['l']=['local','entry.x'];x['selection']=['entry','l',1]
  if label=='unused-site':f['sites']['u']=['literal','z']
  if label in ['empty-rules','rule-arity','duplicate-pattern','pattern-undeclared','pattern-range','rule-a3a','rule-extra','scope-ambiguity']:
   g={'parameters':['a'],'sites':{'n':['literal','z']},'rules':[{'patterns':[['var','v']],'body':'n'}]};d['g']=g
   if label=='empty-rules':g['rules']=[];g['sites']={}
   if label=='rule-arity':g['rules'][0]['patterns']=[]
   if label=='duplicate-pattern':g['parameters']=['a','b'];g['rules'][0]['patterns']=[['var','v'],['var','v']]
   if label=='pattern-undeclared':g['rules'][0]['patterns']=[['con','Y',0,[]]]
   if label=='pattern-range':g['rules'][0]['patterns']=[['con','X',2,[]]]
   if label=='rule-a3a':x['context']['descriptors']['profile']='a3a-pair'
   if label=='rule-extra':g['rules'][0]['extra']=None
   if label=='scope-ambiguity':
    g['rules'][0]['patterns']=[['var','b0']];g['sites']={'sub':['literal','z'],'body':['local','g.r0.b0'],'r0':['case_of','sub','X',[[0,'body']],'else'],'else':['literal','z']};g['rules'][0]['body']='r0'
  if label in ['case-undeclared','case-range']:
   f['sites']['r']=['case','Y' if label=='case-undeclared' else 'X',2,'l'];f['root']='r'
  if label.startswith('analysis-') or label.startswith('branch-') or label in ['structural-selection','B14','schedule-structural']:
   f['sites'].update({'b':['literal','z'],'e':['literal','z'],'r':['case_of','l','X',[[0,'b']],'e']});f['root']='r'
   if label=='analysis-undeclared':f['sites']['r'][2]='Y'
   if label=='branch-duplicate':f['sites']['bb']=['literal','z'];f['sites']['r'][3].append([0,'bb'])
   if label=='branch-range':f['sites']['r'][3][0][0]=2
   if label=='analysis-incomplete':f['sites']['r'][4]=None;f['sites'].pop('e')
   if label=='analysis-a3a':x['context']['descriptors']['profile']='a3a-pair'
   if label=='structural-selection':x['selection']=['d','r',1]
   if label=='B14':f['sites']['n']=['literal','z'];f['sites']['q']=['prim','mul',['r','n']];f['root']='q'
   if label=='schedule-structural':x['context']['schedule']={'selection':['d','r',1],'after':'hold','cause':'x'}
  if label.startswith('root-'):
   x['pool']['bad']=['case','Y' if label!='root-range' else 'X',1 if label!='root-range' else 2,0 if label!='root-range' else 2,'z'];x['admissions']['h']='bad'
   if label=='root-two-paths':x['pool']['t']=['tuple',['bad','bad']];x['admissions']['h']='t'
  if label=='decl-repeat-builtin':x['declarations']=[['option',2],['option',2]]
  if label.startswith('depth'):
   n=int(label[5:]);x['pool']['deep']=[None]
   # add nested unknown top member; depth boundary is only parsing, overall schema refuses both.
   x['extra']=0
   for i in range(n-1):x['extra']=[x['extra']]
  for o in ('ordinary','linked-exact'):yield x['start'],o,panel.dump(x)
if __name__=='__main__':
 import reader
 with open(panel.d/'SUPPLEMENT-PRED.jsonl','w') as f:
  for id,o,b in gen():f.write(json.dumps([id,o,hashlib.sha256(b).hexdigest(),len(b),reader.classify(b,o)])+'\n')
