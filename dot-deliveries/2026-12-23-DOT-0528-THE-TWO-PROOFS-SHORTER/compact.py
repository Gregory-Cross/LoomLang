import re,pathlib,json
p=pathlib.Path('q0528/work/lean/LoomE3/Programs/Shortest')
old=pathlib.Path('q0522/work/refactored/reference/lean/E3/LoomE3/Programs/Shortest')
P=r'\(\.(?:loc|lit|letIn|call|tup|cas|caseOf|prim|len|get)\s+⟨"([^"]+)",\s*"([^"]+)"⟩'
def spans(s):
 for m in re.finditer(P,s):
  i=m.start();depth=0;quote=False;esc=False
  for j in range(i,len(s)):
   c=s[j]
   if quote:
    if esc:esc=False
    elif c=='\\':esc=True
    elif c=='"':quote=False
   elif c=='"':quote=True
   elif c=='(':depth+=1
   elif c==')':
    depth-=1
    if depth==0:
     yield i,j+1,m[1],m[2],s[i:j+1]
     break
def norm(s):return re.sub(r'\s+','',s)
root=(old/'ShortestShelf.lean').read_text()
allsp=list(spans(root)); 
sites={(d,z):norm(e) for _,_,d,z,e in allsp}
routes={};stack=[];counts={}
for i,j,d,z,e in allsp:
 while stack and i>=stack[-1][1]:stack.pop()
 if not stack: routes[d,z]=[]
 else:
  par=stack[-1];key=par[:2];k=counts.get(key,0);counts[key]=k+1
  routes[d,z]=routes[par[2],par[3]]+[k]
 stack.append((i,j,d,z))

audit=[]
for f in old.glob('*.lean'):
 if f.name=='ShortestShelf.lean':continue
 s=f.read_text(); repl=[];end=0
 # replace only expressions in proof term (theorem signature untouched), or finiteTail definition
 for i,j,d,z,e in spans(s):
  if i<end or len(e)<82 or sites.get((d,z))!=norm(e):continue
  # ensure not in theorem signature: determine preceding nearest theorem and its := by
  k=s.rfind('\ntheorem ',0,i);k2=s.rfind('\ndef ',0,i)
  if k>k2 and s.find(':= by',k)>i:continue
  repl.append((i,j,f'(ProofCompact.atPath {d}Body {str(routes[d,z])} ⟨"{d}","{z}"⟩)',d,z));end=j
 if not repl:continue
 for i,j,new,d,z in reversed(repl):
  audit.append(dict(module=f.name,definition=d,site=z,old_bytes=len(s[i:j].encode()),new_bytes=len(new.encode())))
  s=s[:i]+new+s[j:]
 s='import LoomE3.Programs.ProofCompact\n'+s
 (p/f.name).write_text(s)
print('replacements',len(audit),'raw bytes',sum(x['old_bytes'] for x in audit),'new',sum(x['new_bytes'] for x in audit))
(pathlib.Path('q0528/work')/'site-replacements.json').write_text(json.dumps(audit,indent=2))
