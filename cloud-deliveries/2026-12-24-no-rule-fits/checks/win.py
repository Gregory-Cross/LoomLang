import os,sys,subprocess,pathlib,json
sys.path[:0]=[os.environ['LOOM_SHIM'],os.environ['S']+'/my']
import both,draw,a1_bundle,a1_emit
T=pathlib.Path(os.environ['LOOM_TREE']); f=T/'compiler/m2'
docs={'a4-pair':draw.program(4)}
for name,p in (('a3b-pair',f/'editions/E3/mixed/MixA.json'),('a2-pair',f/'editions/E2/mixed/MIX1.json')): docs[name]=json.loads(p.read_bytes())
for name,d in docs.items():
    for mode in both.MODES:
        units,meta=a1_bundle.bundle(a1_emit.written(d),mode,None,int(mode=='development')); at=pathlib.Path(os.environ['LOOM_WORK'])/f'win-{name}-{mode}'; at.mkdir(parents=True,exist_ok=True)
        for n,b in units.items(): (at/n).write_bytes(b)
        bad=[]
        for c in sorted(at.glob('*.c')):
            r=subprocess.run(['x86_64-w64-mingw32-gcc','-std=c11','-O2','-Wall','-Wextra','-Werror','-fstack-usage','-I',str(at),'-c',str(c),'-o',str(c.with_suffix('.o'))],capture_output=True,text=True)
            if r.returncode: bad.append(r.stderr[:300])
        print(name,mode,'units',len(units),'bad',bad, {l.split('\t')[0].split(':')[-1]:l.split('\t')[1] for s in at.glob('*.su') for l in s.read_text().splitlines() if l.split('\t')[0].split(':')[-1] in ('a1_match','a1_project','walk_value','search_line','a1_matched')})
