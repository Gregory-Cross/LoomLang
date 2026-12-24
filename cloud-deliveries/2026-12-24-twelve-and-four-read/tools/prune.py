import subprocess,re,sys,pathlib
def tidy(t):
    t=re.sub(r'^(include|omit) [^\n]* in\n(?=\n|end )','',t,flags=re.M)
    while True:     # namespaces left without a declaration
        u=re.sub(r'(?:^-- From [^\n]*\n)?^namespace (\S+)\n(?:(?:open|set_option)[^\n]*\n|\n)*end \1\n+','',t,flags=re.M)
        if u==t: return re.sub(r'\n{3,}','\n\n',t)
        t=u
un=sys.argv[1]; built=sys.argv[2:]
for it in range(6):
    r=subprocess.run(['lake','build',*built],capture_output=True,text=True)
    if r.returncode: print(r.stdout[-3000:]); sys.exit('build failed')
    o=subprocess.run(['lake','env','lean',un],capture_output=True,text=True).stdout
    cut={}
    for l in o.splitlines():
        f=l.split('\t')
        if len(f)!=3: continue
        m,n,r=f
        if m.endswith(('Meaning','Reading')): continue
        a,b=map(int,r.split('-'))
        cut.setdefault(m,set()).add((a,b,n))
    total=0
    for m,rs in cut.items():
        p=pathlib.Path(m.replace('.','/')+'.lean'); L=p.read_text().split('\n')
        kill=set()
        for a,b,n in rs:
            head=' '.join(L[a-1:a+3])
            short=n.split('.')[-1]
            # only a declaration's own text, not what Lean makes of it
            if not re.search(r'\b(theorem|def|abbrev|instance|inductive|structure)\s+(?:\S*\.)?«?'+re.escape(short)+r'»?(?![\w.])',head): continue
            kill|=set(range(a-1,b)); total+=1
        t=re.sub(r'\n{3,}','\n\n','\n'.join(x for i,x in enumerate(L) if i not in kill))
        p.write_text(tidy(t))
    print('round',it,'removed',total,flush=True)
    if not total: break
