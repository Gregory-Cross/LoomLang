import subprocess,sys,re
from pathlib import Path
S=Path(sys.argv[1]);R=S/'R';A=S/'A'
def g(cwd,*a): return subprocess.run(['git',*a],cwd=cwd,capture_output=True,text=True).stdout
pool={}
norm=lambda l: re.sub(r'\s+','',l)
def add(tag,name,text):
    for l in text.splitlines(): pool.setdefault(norm(l),set()).add(tag+':'+name)
for t in ('r1','r2','r3'):
    for f in g(R,'ls-tree','-r','--name-only',t,'reference/lean').split(): add(t,f,g(R,'show',f'{t}:{f}'))
for f in (S/'dot').rglob('*'):
    if f.is_file(): add('dot',f.name,f.read_text())
for p in (S/'del/two-more-proofs').rglob('0*.patch'):
    add('two-more',p.name,'\n'.join(l[1:] for l in p.read_text().splitlines() if l[:1] in '+ ' and l[:3]!='+++'))
out=[];tot=0;n=0
for f in g(A,'diff','--name-only','8ba9ad83','HEAD').split():
    new=[]
    for i,l in enumerate(g(A,'show','HEAD:'+f).splitlines(),1):
        tot+=1
        if norm(l) and norm(l) not in pool: new.append((i,l))
    if new:
        n+=len(new);out.append(f'### {f} ({len(new)})');out+= [f'{i}: {l}' for i,l in new]
print(f'{n} own lines of {tot}');print('\n'.join(out))
