import re,subprocess,sys
from pathlib import Path
S=Path(sys.argv[1])
strip=lambda t: re.sub(r'/-.*?-/|--[^\n]*','',t,flags=re.S)
rx=re.compile(r'^\s*(?:@\[[^\]]*\]\s*)?(?:private |protected |noncomputable )*(theorem|def|inductive|structure|abbrev|lemma|macro) +"?([\w.\'₀-₉]+)',re.M)
def names(it):
    d={}
    for f,t in it:
        for k,n in rx.findall(strip(t)): d.setdefault(n.split('.')[-1],[]).append((k,f))
    return d
g=lambda *a: subprocess.run(['git',*a],cwd=S/'R',capture_output=True,text=True).stdout
def tree(t): return [(f,g('show',f'{t}:{f}')) for f in g('ls-tree','-r','--name-only',t,'reference/lean').split() if f.endswith('.lean')]
fin=names([(str(f.relative_to(S/'A')),f.read_text()) for f in (S/'A/reference/lean').rglob('*.lean')])
old=names(tree('r1')+tree('r2'))
dot=names([(f.name,f.read_text()) for f in (S/'dot').rglob('*.lean')])
print('GONE from installed forerunners:')
for n,v in sorted(old.items()):
    if n not in fin: print(' ',n,sorted({(k,f.split('E3-shelf/')[-1]) for k,f in v}))
print('GONE from dot only:')
print(' ',sorted(n for n in dot if n not in fin and n not in old))
allt='\n'.join(f.read_text() for f in (S/'A/reference/lean').rglob('*.lean'))
for p in ('E3-shelf/README.md','E3/README.md','E3/THEOREMS.md'):
    t=(S/'A/reference/lean'/p).read_text()
    miss=[w for w in set(re.findall(r'`([A-Za-z_][\w.]*)`',t)) if w.split('.')[-1] not in fin and not re.search(r'\b'+re.escape(w.split('.')[-1])+r'\b',allt)]
    print('named on',p,'but in no Lean file:',miss)
