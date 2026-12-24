"""Additive qualified import patches atop exact published 0554 package.
No git writes. Run in delivery/ after copying only checked modules."""
from pathlib import Path
import hashlib,json,re,difflib
root=Path(__file__).parent;out=root/'patches';out.mkdir(exist_ok=True)
index={}
for dirname,space in [('code13','Code'),('planar11','Planar')]:
 for p in (root/dirname).glob('*.lean'): 
  if p.stem in index: raise ValueError(p)
  index[p.stem]=(p,space)
prior=set('Invert Parts Guard Safe Shape Known Flags'.split())
rows=[]
def H(x):return hashlib.sha256(x).hexdigest()
def emit(path,data,old=None):
 p='reference/lean/E3-shelf/'+path
 if old is None:
  patch=f'diff --git a/{p} b/{p}\nnew file mode 100644\n--- /dev/null\n+++ b/{p}\n@@ -0,0 +1,{len(data.splitlines())} @@\n'+''.join('+'+l+'\n' for l in data.splitlines())
 else:
  patch=f'diff --git a/{p} b/{p}\n'+''.join(difflib.unified_diff(old.splitlines(keepends=True),data.splitlines(keepends=True),fromfile='a/'+p,tofile='b/'+p))
 f=out/f'{len(rows)+1:04}-{path.replace("/","-")}.patch';f.write_text(patch)
 assert f.stat().st_size<=90000,(f,f.stat().st_size)
 rows.append(dict(path=f.name,sha256=H(f.read_bytes()),bytes=f.stat().st_size,target=p,post_sha256=H(data.encode())))
 # Independently derive postimage from plus-lines (for single new-file hunk).
 if old is None: assert ''.join(l[1:]+'\n' for l in patch.splitlines()[5:] if l.startswith('+'))==data
def qualify(m):
 if m in index:return 'Shelf.'+index[m][1]+'.'+m
 if m in prior:return 'Shelf.Prime.'+m
 if m.startswith('LoomE3.') or m in ('Lean','Init'):return m
 raise ValueError('unbound import '+m)
graph={}
for n,(p,space) in sorted(index.items()):
 text=p.read_text()
 # Both independent authors proved exactly the same generic casInv. The combined
 # package imports the code version in PlanarInvert, removes only the duplicate.
 # Standalone proofs retain their original checked sources.
 if n=='PlanarInvert':
  text,count=re.subn(r'^theorem casInv .*?\n\n','',text,count=1,flags=re.M|re.S)
  assert count==1
  text='import TagAvoid\n'+text
 deps=re.findall(r'^import (\S+)',text,re.M);graph[n]=[d for d in deps if d in index]
 text=re.sub(r'^import (\S+)[ \t]*$',lambda m:'import '+qualify(m[1]),text,flags=re.M)
 emit('Shelf/'+space+'/'+p.name,text)
seen=set()
def walk(n,stack):
 if n in seen:return
 assert n not in stack
 for d in graph[n]:walk(d,stack|{n})
 seen.add(n)
for n in graph:walk(n,set())
emit('Shelf/Code.lean','import Shelf.Code.CodeDistance\nimport Shelf.Code.CodeExample\n')
# Aggregate all healthy checked Planar modules, excluding intentional mutants/tests.
pmods=[n for n,(p,s) in sorted(index.items()) if s=='Planar' and 'Fault' not in n]
emit('Shelf/Planar.lean',''.join('import Shelf.Planar.'+n+'\n' for n in pmods))
old='import Shelf.Proved\nimport Shelf.Pell.ShelfAudit\nimport Shelf.Prime\n'
emit('Shelf.lean',old+'import Shelf.Code\nimport Shelf.Planar\n',old)
(out/'PATCH-BINDINGS.json').write_text(json.dumps(dict(files=rows,base='apply exact 0554 cloud + prime patches first',integrated_build='NOT RUN',dependencies=graph),indent=2)+'\n')
(out/'SHA256SUMS').write_text(''.join(f"{r['sha256']}  {r['path']}\n" for r in rows))
print(len(rows),'patches',len(graph),'checked modules',sum(r['bytes'] for r in rows),'bytes')
