"""Proposed command entries; keep all existing PROVED entries unchanged.
Usage: python -B candidate.py CARD_DIR NUMBER INPUT.json [--count]
CARD_DIR is verified public-input staging directory, never an installed tree.
The count is bounded by bound author's model's LONGEST. No theorem claimed.
"""
import json,sys,pathlib
from formulas import prime,pell,eisen
from shift_r2 import r2
import model
D=pathlib.Path(__file__).parent
ENTRIES={'08':('prime','prime-tree shape'),'10':('pell','positive-plus period triples'),'12':('polynomial','monic signed coefficients, known Eisenstein prime and shift')}
def command(num, x, count=False):
 if num not in ENTRIES:raise ValueError('unsupported program')
 name,scope=ENTRIES[num]
 # Adapter read, shape validation before formula or count.
 d=x['data'];model.run.adapt(name,d)
 p=json.loads(next((model.Q/'inputs/examples').glob(num+'-*/program.json')).read_text())
 a=dict(number=num,status='no proved number',scope=scope)
 try:
  if num=='12' and d['question']['claim']!='eisenstein':raise ValueError('no modular enumeration formula')
  formula={'08':prime,'10':pell,'12':eisen}[num]
  if num=='12' and d['question']['claim']=='eisenstein'and d['evidence']['shift']==1:formula=r2
  a['draft']=formula(p,d)
 except ValueError as e:a['draft']=None;a['note']=str(e)
 if count:
  doc,_,_=model.run.make_start(p,name,dict(data=d,grant=dict(W=0,C=0)))
  out=model.ns['count'](doc)
  a['count']=None if out is None else out[:2]
  a['count_status']='cap / no exact pair' if out is None else 'author model count; ordinary evaluator not run by command'
 return a
if __name__=='__main__':
 if len(sys.argv) not in (4,5) or (len(sys.argv)==5 and sys.argv[4]!='--count'):raise SystemExit('usage: candidate.py CARD_DIR NUMBER INPUT.json [--count]')
 print(json.dumps(command(sys.argv[2],json.loads(pathlib.Path(sys.argv[3]).read_text()),len(sys.argv)==5)))
