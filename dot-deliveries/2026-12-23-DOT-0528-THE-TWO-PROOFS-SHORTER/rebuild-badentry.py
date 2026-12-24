"""Transform supplied exact 0522 BadEntry.lean using provided checked site-path library.
No input modifications; output goes to new path. Library is a candidate source, not a proof oracle:
Lean checking is mandatory. All substitutions preserve declared theorem header.
"""
from pathlib import Path
import re,sys
old=Path(sys.argv[1]).read_text()
def endparen(s,i):
 n=1;j=i+1;inside=False
 while n:
  c=s[j]
  if c=='"':inside=not inside
  if not inside:
   if c=='(':n+=1
   elif c==')':n-=1
  j+=1
 return j
i=old.index(' := by\n')+len(' := by\n');header,body=old[:i],old[i:]
matches={}
for m in re.finditer(r'\(\.(?:loc|lit|letIn|call|tup|cas|caseOf|prim|len|get) ⟨"main","(s\d+)"⟩',body):
 t=body[m.start():endparen(body,m.start())]
 key=m[1]
 assert key not in matches or matches[key]==t
 matches[key]=t
for k,v in sorted(matches.items(),key=lambda kv:-len(kv[1])):body=body.replace(v,'at_main_'+k)
header=header.replace('import LoomE3.Programs.Pell10.Entry','import LoomE3.Programs.Pell10.SiteSearch\nimport LoomE3.Programs.Pell10.ShortMain528').replace('open LoomE3 Shelf10 Proof506 Entry506','open LoomE3 Shelf10 Proof506 Entry506 ShortMain528')
s=header+body
def end(s,i,a,b):
 n=1;j=i+1
 while n:
  if s[j]==a:n+=1
  if s[j]==b:n-=1
  j+=1
 return j
out=[]
for l in s.splitlines(keepends=True):
 m=re.match(r'\s*have hh\d+ : Computes shelf \[',l)
 if m and not l.rstrip().endswith(':= by'):
  i=end(l,m.end()-1,'[',']')
  a=re.match(r'\s+at_main_s\d+\s+\(',l[i:])
  if a:
   j=i+a.end()-1;k=end(l,j,'(',')');z=l.index(' :=',k);l=l[:k]+' _'+l[z:]
 out.append(l)
s=''.join(out)
pat=r'(?m)^(\s*have hh\d+ : Computes shelf .*?\(\.case ⟨"order",3⟩ ([012]) \(\.tuple \[\]\)\).*? := by)\n(\s*)have hh : ([^\n]+) := by omega\n\s*have hc := computes_compare \(s := .*?\) (hh\d+) (hh\d+)\n\s*simpa only .* using hc'
def rr(m):
 h=re.sub(r'(\(\.case ⟨"order",3⟩ [012] \(\.tuple \[\]\)\)).*? := by$',r'\1 _',m[1])
 return h+' := '+{'0':'comparedLT','1':'comparedEq','2':'comparedGT'}[m[2]]+' '+m[5]+' '+m[6]+' (by omega)'
s,n=re.subn(pat,rr,s);assert n==64
Path(sys.argv[2]).write_text(s)
