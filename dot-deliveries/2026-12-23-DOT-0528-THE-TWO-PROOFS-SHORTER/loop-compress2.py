from pathlib import Path
import re,sys
d=Path(__file__).parent
for name in sys.argv[1:]:
 p=d/name;s=p.read_text()
 s=s.replace('import LoomE3.Programs.Pell10.RejectSites','import LoomE3.Programs.Pell10.RejectSites\nimport LoomE3.Programs.Pell10.ShortMain528',1)
 s=s.replace('open LoomE3 Shelf10 Proof506 Entry506 RejectSites511','open LoomE3 Shelf10 Proof506 Entry506 RejectSites511 ShortMain528',1)
 # Replace only local price annotations; ensure result and all environments unchanged.
 pat=r'(?m)^(\s*have (?:hh|tag)\d+ : Computes shelf .*?\(\.case (?:⟨"order",3⟩|order) ([012]) (?:\(\.tuple \[\]\)|\.empty)\).*? := by)\n(\s*)have hh : ([^\n]+) := by omega\n\s*have hc := computes_compare \(s := .*?\) (hh\d+) (hh\d+)\n\s*simpa only .* using hc'
 def rr(m):
  h=re.sub(r'(\(\.case (?:⟨"order",3⟩|order) [012] (?:\(\.tuple \[\]\)|\.empty)\)).*? := by$',r'\1 _',m[1])
  return h+' := '+{'0':'comparedLT','1':'comparedEq','2':'comparedGT'}[m[2]]+' '+m[5]+' '+m[6]+' (by omega)'
 s,n=re.subn(pat,rr,s);out=[];ct=0
 def end(s,i,a,b):
  n=1;j=i+1
  while n:
   if s[j]==a:n+=1
   if s[j]==b:n-=1
   j+=1
  return j
 def skip(s,i):
  while s[i].isspace():i+=1
  return i
 def term(s,i):
  i=skip(s,i)
  if s[i]=='(':return end(s,i,'(',')')
  if s[i]=='[':return end(s,i,'[',']')
  return i+len(re.match(r'[^ ]+',s[i:])[0])
 for l in s.splitlines(keepends=True):
  m=re.match(r'\s*have (?:hh|tag)\d+ : (Computes|Passes) shelf \[',l)
  if m and not l.rstrip().endswith(':= by'):
   i=end(l,m.end()-1,'[',']');j=term(l,i);k=term(l,j)
   # Computes value may only be parenthesized; otherwise skip conservative.
   if m[1]=='Passes':
    k=term(l,k)
   if m[1]=='Passes' or l[skip(l,j)]=='(':
    z=l.index(' :=',k)
    l=l[:k]+' _'+l[z:];ct+=1
  out.append(l)
 q=d/'candidate2'/name;q.parent.mkdir(exist_ok=True);q.write_text(''.join(out));print(name,p.stat().st_size,q.stat().st_size,'compare',n,'price',ct)
