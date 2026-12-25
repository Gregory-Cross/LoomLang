"""Run from card scratch: python delivery/check_static.py. No code/command execution."""
import re, pathlib, difflib, hashlib, json
p=pathlib.Path(__file__).resolve().parent.parent
src=p/'inputs'; revision=p/'revised'; output=p/'delivery'
links=re.compile(r'\]\(([^ )]+)\)')
fences=re.compile(r'^```[^\n]*\n.*?^```',re.M|re.S)
patch=[]; total=local=unknown=missing_anchor=0
for f in sorted(revision.rglob('*.md')):
 rel=f.relative_to(revision); a=(src/rel).read_text(); b=f.read_text()
 assert links.findall(a)==links.findall(b),rel
 assert fences.findall(a)==fences.findall(b),rel
 print(f'{rel}: {len(links.findall(a))} identical link targets; {len(fences.findall(a))} identical fenced blocks')
 patch.extend(difflib.unified_diff(a.splitlines(True),b.splitlines(True),'a/'+str(rel),'b/'+str(rel),n=3))
 for link in links.findall(a):
  total+=1
  if '://' in link: print(' EXTERNAL NOT RUN',link); unknown+=1; continue
  target,_,anchor=link.partition('#')
  f2=(src/rel.parent/target).resolve() if target else (src/rel).resolve()
  if not f2.is_file(): print(' UNBOUND NOT RUN',link); unknown+=1; continue
  local+=1
  if anchor and f2.suffix=='.md':
   headings=re.findall(r'^#+\s+(.+)$',f2.read_text(),re.M)
   norm=lambda v: re.sub(r'[^\w\s-]','',v.lower()).replace(' ','-')
   if anchor not in map(norm,headings): print(' ANCHOR UNVERIFIED',link); missing_anchor+=1
print(f'Links {total}; local supplied targets {local}; external/unbound {unknown}; anchor unverified {missing_anchor}')
(output/'FRONT-PAGES.patch').write_text(''.join(patch))
