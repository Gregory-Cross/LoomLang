"""Audit only bound source quotations; absent exact source pages are unavailable, not fetched."""
from pathlib import Path
import collections,re,json,sys
root=Path(sys.argv[1]);e=root/'reference/lean/E3';q=re.compile(r'SOURCE ([\w./-]+\.\w+): "(.*?)"[ \t]*(?=$|-/)',re.S|re.M);m=re.compile(r'SOURCE [\w./-]+\.\w+: ?"');result=[]
for f in sorted([*e.glob('*.lean'),*e.glob('*.md'),*e.glob('LoomE3/**/*.lean')]):
 t=re.sub(r'\n\s*-- ','\n',f.read_text());found=q.findall(t);assert len(found)==len(m.findall(t)),f
 for path,s in found:
  page=root/path
  result.append({'file':f.relative_to(e).as_posix(),'page':path,'quote':s,'verdict':'not-bound' if not page.is_file() else 'match' if ' '.join(s.split()) in ' '.join(page.read_text().split()) and s.strip() else 'mismatch'})
print(json.dumps(result,ensure_ascii=False,indent=2));print('counts '+str(collections.Counter(r['verdict'] for r in result)),file=sys.stderr)
