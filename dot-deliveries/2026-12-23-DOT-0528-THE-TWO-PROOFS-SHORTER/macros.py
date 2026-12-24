from pathlib import Path
import re
d=Path('q0528/work/lean/LoomE3/Programs/Shortest')
def endpart(s,i):
 if s[i]!='(':return re.match(r'[^\s()⟩,]+',s[i:]).end()+i
 depth=0
 for j in range(i,len(s)):
  if s[j]=='(':depth+=1
  if s[j]==')':depth-=1
  if depth==0:return j+1
 raise ValueError
def flatten(s):
 s=s.strip()
 if s.startswith('(') and endpart(s,0)==len(s):s=s[1:-1].strip()
 kind=re.match(r'obtains_(cons|one|two)\s+',s)
 if kind is None:return None
 i=kind.end();args=[]
 while i<len(s):
  if s[i].isspace():i+=1;continue
  j=endpart(s,i);args.append(s[i:j]);i=j
 if kind[1]=='cons' and len(args)==2:
  rest=flatten(args[1]);return [args[0]]+rest if rest else None
 if kind[1]=='two' and len(args)==2 or kind[1]=='one' and len(args)==1:return args
for p in d.glob('*.lean'):
 if p.name in ['ShortestShelf.lean','WalkMath.lean']:continue
 s=p.read_text();n=0
 # Flatten argument lists only; call remains explicit theorem for readable price reasoning.
 for m in reversed(list(re.finditer(r'\(obtains_(?:cons|one|two)\s',s))):
  # skip nested occurrences because will transform outer; nested macro, if already replaced, flatten may fail.
  try:j=endpart(s,m.start());v=flatten(s[m.start():j])
  except (ValueError,AttributeError,IndexError):continue
  if v and len(v)>1:
   s=s[:m.start()]+'(got%['+', '.join(v)+'])'+s[j:];n+=1
 # pure textual expansion aliases only in proof code (all occurrences are proof terms)
 s=s.replace('(computes_get_inside (computes_loc rfl) computes_lit rfl)','field%')
 s=s.replace('(computes_loc rfl)','loc%')
 s=s.replace('computes_lit','lit%')
 if s!=p.read_text():
  if 'import LoomE3.Programs.ProofCompact' not in s:s='import LoomE3.Programs.ProofCompact\n'+s
  p.write_text(s)
  print(p.name,n)
