"""Separate diagnostic, not parser acceptance: distinguish report-only/screened."""
import collections,pathlib,sys
q=pathlib.Path(sys.argv[1]);sys.path.insert(0,str(q/'inputs/compiler/m2/machine'));import a1_emit
c=collections.Counter()
for f in (q/'delivery').glob('panel-*.tsv'):
 for line in f.read_text().splitlines():
  p,n,a,b,v,why=line.split('\t')
  if v!='PARSE':continue
  t,_=a1_emit.emit((q/'inputs/compiler/m2/editions/E3/tests/documents'/f'{n}.json').read_bytes()[:-1],'production')
  k='report-only' if b'(void)r; return M1_INVALID;' in t else 'screened' if b'analysis as a live primitive operand' in t else 'other'
  c[k]+=1
print(sorted(c.items()))
