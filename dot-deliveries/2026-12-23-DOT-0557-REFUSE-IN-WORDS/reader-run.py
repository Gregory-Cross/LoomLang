import pathlib,hashlib,sys,csv
P=pathlib.Path
for manifest in ('q0557/reader-docs.sha256','q0557/CANDIDATE.sha256','q0557/reader-predictions.sha256'):
 for l in P(manifest).read_text().splitlines():
  h,p=l.split(maxsplit=1)
  assert hashlib.sha256(P(p).read_bytes()).hexdigest()==h,(p,h)
sys.path.insert(0,'q0557/e4-fixed/compiler/m2/machine')
import a1_emit
print('module',a1_emit.__file__)
tot=0; good=0
for d in csv.DictReader(open('q0557/reader-predictions.tsv'),delimiter='\t'):
 raw=P('q0557/reader-docs',d['doc']+'.json').read_bytes()
 for method,arg in [('emit','production'),('prepare','ordinary')]:
  try:
   result=getattr(a1_emit,method)(raw,arg)
   actual='accept'; note='returned '+type(result).__name__
  except ValueError as e:
   actual='refuse'; note='ValueError '+str(e)[:150]
  except Exception as e:
   actual='crash'; note=type(e).__name__+' '+str(e)[:150]
  passed=actual==d[method]
  good+=passed;tot+=1
  print(d['doc'],method,'expected='+d[method],'actual='+actual,passed,note)
print('TOTAL',good,tot)
