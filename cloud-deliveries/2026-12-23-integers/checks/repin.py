"""Move the byte offsets of the two site tables from the old sources to the new ones, and renew run.py's digests of the sources.
   repin.py OLDTREE NEWTREE"""
import sys,json,re,hashlib,bisect,runpy,tempfile,pathlib,difflib,collections
old,new=(pathlib.Path(x)/'reference/ocaml' for x in sys.argv[1:3])
sha=lambda b:hashlib.sha256(b).hexdigest()
def mapper(name,pair=None):
    a,b=pair or ((old/'src'/name).read_bytes(),(new/'src'/name).read_bytes())
    A=a.splitlines(True); B=b.splitlines(True); oa=[0]; ob=[0]
    for x in A: oa.append(oa[-1]+len(x))
    for x in B: ob.append(ob[-1]+len(x))
    line={}
    for tag,i1,i2,j1,j2 in difflib.SequenceMatcher(None,A,B,autojunk=False).get_opcodes():
        if tag=='equal':
            for k in range(i2-i1): line[i1+k]=(ob[j1+k],0,None)
        elif tag=='replace':
            for i in range(i1,i2):        # a changed line: match inside it
                j=max(range(j1,j2),key=lambda j:difflib.SequenceMatcher(None,A[i],B[j]).ratio())
                blocks=difflib.SequenceMatcher(None,A[i],B[j],autojunk=False).get_matching_blocks()
                line[i]=(ob[j],0,blocks)
    def at(p,end=False):
        q=p-1 if end else p
        i=bisect.bisect_right(oa,q)-1
        if i not in line: return None
        base,_,blocks=line[i]; off=q-oa[i]
        if blocks is None: r=base+off
        else:
            r=next((base+m.b+off-m.a for m in blocks if m.a<=off<m.a+m.size),None)
        return None if r is None else r+(1 if end else 0)
    return a,b,at
lost=[]
for table in ('program',):
    p=new/'src'/(table+'-sites.json'); t=json.loads((old/'src'/(table+'-sites.json')).read_bytes()); a,b,at=mapper(table+'.ml')
    assert sha(a)==t['source_sha256']; keep=[]; ends=set()
    for s in t['sites']:
        x,y=at(s['start']),at(s['end'],True)
        # a span may have grown inside; it must still begin and end at the same text
        if x is None or y is None or not x<y or a[s['start']:s['start']+1]!=b[x:x+1] or a[s['end']-1:s['end']]!=b[y-1:y]: lost.append((table,s['id'],a[s['start']:s['end']][:60])); continue
        if a[s['start']:s['end']]!=b[x:y]: lost.append(('grown',s['id'],a[s['start']:s['end']][:50],b[x:y][:50]))
        keep.append({**s,'start':x,'end':y})
    t['source_sha256']=sha(b); t['sites']=keep
    gone=[l[1] for l in lost if l[0]==table]
    if gone: t['retired_ids']=sorted(t.get('retired_ids',[])+gone)
    text=json.dumps(t,indent=2,ensure_ascii=False)+'\n'
    old_raw=(old/'src'/(table+'-sites.json')).read_text()
    assert json.dumps(json.loads(old_raw),indent=2,ensure_ascii=False)+'\n'==old_raw or print('style of the table differs')
    p.write_text(text)
g=json.loads((old/'src/guard-sites.json').read_bytes())
def with_sites(tree,name):      # guard ranges count in the text that already has the read sites
    d=(tree/'src'/name).read_bytes(); t=tree/'src'/(name[:-3]+'-sites.json')
    return R['instrument_sites'](d,json.loads(t.read_bytes()),name[:-3]) if t.exists() else d
R=runpy.run_path(str(old/'run.py'))
for name,m in g['modules'].items():
    a,b,at=mapper(name,(with_sites(old,name),with_sites(new,name)))
    assert sha(a)==m['source_sha256'],name
    for r in m['sites']:
        s,o,e,z=r['range']; n=[at(s),at(o),at(e,True),at(z,True)]
        if None in n or b[n[1]:n[2]]!=a[o:e] or b[n[0]:n[3]]!=a[s:z]: lost.append(('guard',r['site'])); continue
        r['range']=n
    m['source_sha256']=sha(b)
raw=(old/'src/guard-sites.json').read_text(); assert json.dumps(json.loads(raw),indent=2,ensure_ascii=False)+'\n'==raw or print('style of guards differs')
(new/'src/guard-sites.json').write_text(json.dumps(g,indent=2,ensure_ascii=False)+'\n')
print('spans to look at:',len(lost)); [print('  ',l) for l in lost]
# digests in run.py: replace each literal by the new one, in rounds, since the stages check one another
run=new/'run.py'; s=(old/'run.py').read_text(); R=runpy.run_path(str(old/'run.py'))
def put(x,y):
    global s
    assert s.count(x)==1,(s.count(x),x); s=s.replace(x,y)
for f in sorted((old/'src').iterdir()):
    a,b=f.read_bytes(),(new/'src'/f.name).read_bytes()
    if a!=b and f.suffix in('.ml','.mli'): put(f'{sha(a)} {len(a)} {f.name}',f'{sha(b)} {len(b)} {f.name}')
n=(new/'src/program.ml').read_bytes(); o=(old/'src/program.ml').read_bytes()
for t in ('program',):
    a,b=((x/'src'/(t+'-sites.json')).read_bytes() for x in (old,new)); put(f"({len(a)}, '{sha(a)}')",f"({len(b)}, '{sha(b)}')")
a,b=((x/'src/guard-sites.json').read_bytes() for x in (old,new)); put(f"({len(a)}, '{sha(a)}')",f"({len(b)}, '{sha(b)}')")
c0,c1=(len(re.findall(rb'\(\* probe only \*\)',x)) for x in (o,n)); print('probe regions',c0,c1,'bound',R['READ_REGIONS']['program.ml'])
put(f"'program.ml': {R['READ_REGIONS']['program.ml']},",f"'program.ml': {R['READ_REGIONS']['program.ml']+c1-c0},")
run.write_text(s)
def loose(path):
    m=runpy.run_path(str(path)); G=m['stage_sources'].__globals__
    class Any(dict): pass
    return m,G
for probe,table in ((False,'REGULAR_SOURCES'),(True,'PROBE_SOURCES')):
    m=runpy.run_path(str(run)); locks=m['lock_entries'](m['SOURCE_LOCK']+m['SWITCH_LOCKS']['probe' if probe else 'regular'],18)
    G=m['stage_sources'].__globals__; wanted=dict(G[table]); seen={}
    # learn the staged bytes: let each check record what it sees
    with tempfile.TemporaryDirectory() as d:
        d=pathlib.Path(d); src=re.sub(r'','',''); 
        real=G['program_profile']; import inspect
        text=inspect.getsource(real) if False else None
        def staged():
            try: m['stage_sources'](d,probe,locks); return True
            except ValueError as e: print('stage:',e); return False
        ok=staged()
        for name,(size,dig) in wanted.items():
            if (d/name).exists():
                b=(d/name).read_bytes(); seen[name]=(len(b),sha(b))
    print(table,'staged' if ok else 'NOT staged',[k for k in wanted if seen.get(k)!=wanted[k]])
    for k,v in seen.items():
        if v!=wanted[k]: put(f"'{k}': ({wanted[k][0]}, '{wanted[k][1]}')",f"'{k}': ({v[0]}, '{v[1]}')")
    run.write_text(s)
