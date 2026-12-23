"""Source lexical inventory, not kernel proof audit."""
from pathlib import Path
import re,json,sys
D=Path(sys.argv[1]);sources=sorted([*D.glob('*.lean'),*D.glob('LoomE3/**/*.lean'),D/'checks/Audit.lean']);words=['sorry','admit','axiom','native_decide','unsafe','implemented_by','extern','partial','run_cmd']
def erase(t):
 out=[];i=0;depth=0
 while i<len(t):
  if depth:
   if t.startswith('/-',i):depth+=1;out+=[' ',' '];i+=2;continue
   if t.startswith('-/',i):depth-=1;out+=[' ',' '];i+=2;continue
   out.append('\n' if t[i]=='\n' else ' ');i+=1;continue
  if t.startswith('/-',i):depth+=1;out+=[' ',' '];i+=2;continue
  if t.startswith('--',i):
   e=t.find('\n',i);e=len(t) if e<0 else e;out.extend(' '*(e-i));i=e;continue
  if t[i]=="'":
   match=re.match(r"'(?:\\.|[^'\\\n])'", t[i:])
   if match:
    length=len(match[0]);out.extend(' '*length);i+=length;continue
  if t[i]=='"':
   out.append(' ');i+=1
   while i<len(t):
    c=t[i];out.append('\n' if c=='\n' else ' ');i+=1
    if c=='\\' and i<len(t):out.append(' ');i+=1;continue
    if c=='"':break
   continue
  out.append(t[i]);i+=1
 return ''.join(out)
rows=[]
for p in sources:
 t=erase(p.read_text());f=p.relative_to(D).as_posix()
 for n,line in enumerate(t.split('\n'),1):
  for w in words:
   if re.search(r'\b'+w+r'\b',line):rows.append({'path':f,'line':n,'token':w})
  if re.search(r'\bdecide\s*\+native\b',line):rows.append({'path':f,'line':n,'token':'decide +native'})
print(json.dumps({'files':len(sources),'matches':rows,'scope':'source lexical inventory only; kernel audit blocked'},indent=2))
