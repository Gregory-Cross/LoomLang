"""Takes each guard of gallery.py away once and asks who notices.
usage: LOOM_EVAL=... python3 -B guards.py GALLERY_FOLDER SCRATCH [FROM TO]
 GALLERY_FOLDER: a copy whose EV_SHA fits LOOM_EVAL. A require(c,m) becomes (c); further guards by text.
 Author's tests: controls.py, test_gallery.py, test_supplement.py: noticed = a row with match false, a missing row, or a crash.
 (They need records of a healthy run in SCRATCH/work/runs; made once, first.) Own: own_tests.py."""
import sys,os,ast,pathlib,shutil,subprocess,json
G=pathlib.Path(sys.argv[1]).resolve();W=pathlib.Path(sys.argv[2]).resolve();EV=os.environ['LOOM_EVAL'];here=pathlib.Path(__file__).resolve().parent
src=(G/'gallery.py').read_text();tr=ast.parse(src);L=src.encode().splitlines(keepends=True);off=[0]
for l in L:off.append(off[-1]+len(l))
at=lambda n,c:off[n-1]+c
M=[]
b=src.encode()
for n in sorted((n for n in ast.walk(tr) if isinstance(n,ast.Call) and getattr(n.func,'id','')=='require'),key=lambda n:(n.lineno,n.col_offset)):
    a=n.args[0];M.append((f'line {n.lineno}: '+ast.unparse(a)[:110],b[:at(n.lineno,n.col_offset)]+b'('+b[at(a.lineno,a.col_offset):at(a.end_lineno,a.end_col_offset)]+b')'+b[at(n.end_lineno,n.end_col_offset):]))
def rep(what,a,c):
    assert src.count(a)==1,(what,src.count(a));M.append((what,src.replace(a,c).encode()))
rep('leaf must be true, not 1'," and type(p['leaf'])is bool",'')
rep('stop or failure is UNKNOWN',"if 'stop' in p or 'failure' in p:return",'if False:return')
rep('exit code and error stream','if rc!=0 or error:','if False:')
rep('NaN refused',",parse_constant=lambda x:(_ for _ in ()).throw(ValueError('bad number'))",'')
rep('missing evidence',"if d.get('evidence') is None:return",'if False:return')
rep('caps of memory and file size',',preexec_fn=cap','')
rep('time limit',',timeout=5','')
rep('result must equal the asked one','if val==expected:','if True:')
rep('any other value is UNKNOWN',"return ('UNKNOWN',paid_pair,prefix,'unexpected","return ('SHOWN',paid_pair,prefix,'unexpected")
rep('lock','fcntl.flock(lk,fcntl.LOCK_EX)','pass')
rep('exit code of the tool',"sys.exit(0 if r['status']=='SHOWN' else 1)",'sys.exit(0)')
def author(d,name):
    try:p=subprocess.run([sys.executable,'-B',str(d/f'delivery/{name}.py'),str(d),EV,str(d/'lock')],capture_output=True,text=True,timeout=120)
    except subprocess.TimeoutExpired:return 'time'
    rows=[l for l in p.stdout.splitlines() if l[:1]=='{'];need=dict(controls=45,test_gallery=47,test_supplement=6)[name]
    return None if p.returncode==0 and len(rows)==need and all('"match": true' in r for r in rows) else 'crash' if p.returncode else 'match false'
def twice(d,n):
    """the five-second limit makes these tests fail on a busy machine: a failure counts only if it comes again"""
    return author(d,n) and author(d,n)
def judge(text,tag):
    d=W/tag;shutil.rmtree(d,True);shutil.copytree(G,d/'delivery');(d/'work').mkdir();(d/'delivery/gallery.py').write_bytes(text)
    shutil.copytree(W/'runs',d/'work/runs')
    a='';
    for n in ('controls','test_gallery','test_supplement'):
        r=twice(d,n)
        if r:a=f'{n} ({r})';break
    p=subprocess.run([sys.executable,'-B',str(here/'own_tests.py'),str(d/'delivery')],capture_output=True,text=True)
    o=next((l for l in p.stdout.splitlines() if l.startswith('MISS')),'crash' if p.returncode else '')
    shutil.rmtree(d);return a,o
W.mkdir(exist_ok=True)
if not (W/'runs').exists():
    d=W/'seed';shutil.copytree(G,d/'delivery');(d/'work').mkdir();assert author(d,'test_gallery') is None;(W/'runs').mkdir()
    for k in ('01-prime','01-prime-false'):
        for s in ('.jsonl','.start.json'):shutil.copy(d/'work/runs'/(k+s),W/'runs')
    shutil.rmtree(d)
lo,hi=(map(int,sys.argv[3:5]) if len(sys.argv)>4 else (0,len(M)))
if lo==0:print('nothing removed | author:',*judge(src.encode(),'base%d'%lo),'(blank: all pass)',flush=True)
for i in range(lo,min(hi,len(M))):
    a,o=judge(M[i][1],'m%d'%i);print(i,'|',M[i][0],'| author:',a or 'NOT NOTICED','| own:',o[:90] or 'NOT NOTICED',flush=True)
print('guards in all',len(M))
