"""Five isolated one-site mutations. Exact actual shelf JSON and separately resolved Lean definitions."""
from pathlib import Path
import subprocess,json,hashlib,copy,sys
P=Path(__file__).resolve().parent
faults=[
 ('n-index','idx0',['literal','one'],'(s "idx0") (.nat 0)','(s "idx0") (.nat 1)',6,3,'yes','no'),
 ('q-index','idx1',['literal','zero'],'(s "idx1") (.nat 1)','(s "idx1") (.nat 0)',6,3,'yes','no'),
 ('subtract-instead-of-add','calc',['prim','sub',['q1','q2']],'.prim (s "calc") .add','.prim (s "calc") .sub',0,1,'no','yes'),
 ('wrong-order-tag','look',['case_of','test','order',[[0,'yes']],'no'],'[(1,.lit (s "yes") yes)]','[(0,.lit (s "yes") yes)]',3,1,'no','yes'),
 ('accept-else','no',['literal','true'],'(.lit (s "no") no)','(.lit (s "no") yes)',3,1,'no','yes'),
]
def mutate_json(base,site,replacement):
 t=copy.deepcopy(base);t['program']['definitions']['main']['sites'][site]=replacement
 return t
def main():
 s=(P/'Shelf/DoubleStatement.lean').read_text()
 j=(P/'Shelf/DoubleJSON.lean').read_text().split('\n',1)[1]
 proof=(P/'Shelf/DoubleExpanded.lean').read_text().split('\n',1)[1]
 for name,site,new,oldtext,newtext,n,q,healthy,wrong in faults:
  assert s.count(oldtext)==1,(name,oldtext)
  text=s.replace(oldtext,newtext)+'\n'+j+'\n'+proof+f'''
open LoomE3 LoomE3.ShelfDouble
#eval (outcome program none (input {n} {q}) ⟨1000,1000⟩).result
#eval total (outcome program none (input {n} {q}) ⟨1000,1000⟩).trace
'''
  path=P/f'Mutant-{name}.lean';path.write_text(text)
  run=subprocess.run([str(P/'run.sh'),path.name],stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
  log=run.stdout.decode(errors='replace')
  errors=[l for l in log.splitlines() if ': error' in l]
  print(json.dumps({'fault':name,'site':site,'input':[n,q],'healthy':healthy,'wrong':wrong,'exit':run.returncode,'first_errors':errors[:5],'log_sha256':hashlib.sha256(run.stdout).hexdigest(),'log_bytes':len(run.stdout),'witness_tail':log.splitlines()[-9:]}))
  assert run.returncode!=0 and errors, 'mutant did not break proof'
  (P/f'FAIL-{name}.log').write_text(log)
if __name__=='__main__':main()
