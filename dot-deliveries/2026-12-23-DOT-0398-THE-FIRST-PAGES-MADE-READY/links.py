from pathlib import Path
import re,posixpath,json
P=Path(__file__).parent;S=P/'pages';base=set((P/'base-tree-paths.txt').read_text().splitlines());new={str(f.relative_to(S)) for f in S.rglob('*') if f.is_file()}
def slug(s):return re.sub('[^a-z0-9_ -]','',s.lower()).replace(' ','-')
rows=[]
for p in sorted(S.rglob('*.md')):
 path=str(p.relative_to(S));s=p.read_text()
 for i,line in enumerate(s.splitlines(),1):
  for m in re.finditer(r'\[([^\]]+)\]\(([^)]+)\)',line):
   text,dest=m.groups()
   if re.match(r'https?://',dest):state='external NOT RUN';resolved=dest
   else:
    f,_,anchor=dest.partition('#');resolved=posixpath.normpath(posixpath.join(posixpath.dirname(path),f)) if f else path
    if resolved in new:
     fp=S/resolved
     if anchor and not (anchor in {slug(x) for x in re.findall(r'^#+ (.+)$',fp.read_text(),re.M)} or anchor in fp.read_text()):state='local anchor missing'
     else:state='joined exact path/anchor'
    elif resolved in base or any(x.startswith(resolved+'/') for x in base):
     state='base path exists; anchor NOT RUN' if anchor else 'base path exists (body unbound)'
    else:state='missing'
   rows.append(dict(page=path,line=i,label=text,target=dest,resolved=resolved,state=state))
  # explicit repository paths in backticks apart from syntactic JSON and command placeholders
  for m in re.finditer(r'`([^\n`]+/[\w.\-/]+)`',line):
   x=m[1]
   if any(c in x for c in ' []{}') or x.startswith(('https:','mine/')):continue
   if x.startswith('/'):state='document locus example'
   elif x.startswith('../loom-linux/'):state='generated output path'
   else:
    resolved=x if x in base or x in new else posixpath.normpath(posixpath.join(posixpath.dirname(path),x))
    state='base/joined path exists' if resolved in base or resolved in new or any(y.startswith(resolved+'/') for y in base|new) else 'context path/placeholder or missing'
   rows.append(dict(page=path,line=i,label='inline-code path',target=x,state=state))
(P/'LINK-AUDIT.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n')
from collections import Counter
print(Counter(r['state'] for r in rows))
for r in rows:
 if 'missing' in r['state']:print(r)
