"""Take out what no main theorem reaches; put back what a proof still names (rfl lemmas leave no trace in a finished proof)."""
import subprocess,re,sys,pathlib
S=pathlib.Path(sys.argv[1]); pre=S/'b4pre'; W=pathlib.Path('Shelf4'); keep=set(sys.argv[2:])
rows=[l.split('\t') for l in (S/'t/un4.txt').read_text().splitlines() if l.count('\t')==2]
src=(S/'t/prune.py').read_text(); ns={}; exec(src[src.index('import'):src.index('un=sys')],ns)
for it in range(9):
    cut={}; names=set()
    for m,n,r in rows:
        if m.endswith(('Meaning','Reading','Prime.Proved')): continue
        a,b=map(int,r.split('-')); short=n.split('.')[-1]; f=pre/(m.split('.',1)[1].replace('.','/')+'.lean'); L=f.read_text().split('\n')
        if short in keep or not re.search(r'\b(theorem|def|abbrev|instance|inductive|structure)\s+(?:\S*\.)?«?'+re.escape(short)+r'»?(?![\w.])',' '.join(L[a-1:a+3])): continue
        cut.setdefault(f,set()).update(range(a-1,b)); names.add(short)
    for f in pre.rglob('*.lean'):
        t=ns['tidy']('\n'.join(x for i,x in enumerate(f.read_text().split('\n')) if i not in cut.get(f,())))
        g=W/f.relative_to(pre)
        if g.read_text()!=t: g.write_text(t)
    o=subprocess.run(['lake','build'],capture_output=True,text=True).stdout
    miss={x.split('.')[-1] for x in re.findall(r'Unknown (?:identifier|constant) `([^`]+)`',o)}&names
    print('round',it,'cut',len(names),'back',sorted(miss),flush=True)
    if not miss: print([l[:200] for l in o.splitlines() if l.startswith(('error','warning'))][:8]); break
    keep|=miss
