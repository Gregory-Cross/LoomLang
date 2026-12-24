'''Repeated check of largest measured body (no build time counted in check samples).'''
import pathlib,sys,json,re,subprocess,tempfile,statistics,hashlib
q=pathlib.Path(__file__).resolve().parents[1];import importlib.util
sp=importlib.util.spec_from_file_location('panel',pathlib.Path(__file__).with_name('assembly-panel.py'));m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m)
raw=next(x+b'\n' for x in (q/'stage/compiler/m2/editions/E4/tests/starts.jsonl').read_bytes().split(b'\n')[:-1] if json.loads(x)['start']=='all-funded');made,_=m.a1_bundle.bundle(raw,'production',None,0);plan=m.a1_bundle.call_sites(raw)['root']
with tempfile.TemporaryDirectory(dir=q) as tmp:
 p=pathlib.Path(tmp)
 for n,b in made.items():
  if n=='program.c' or n.endswith('.h'):(p/n).write_bytes(b)
 subprocess.run(['gcc','-std=c11','-O0','-fno-inline','-fno-lto','-mabi=ms','-S','-isystem',str(q/'stage/compiler/m2/editions/E3/tests/linux'),'program.c','-o','program.s'],cwd=p,check=True,timeout=30)
 asm=(p/'program.s').read_text()
a=re.search(r'^root:\s*$',asm,re.M);tail=asm[a.end():];b=re.search(r'^\s*\.size\s+root\s*,',tail,re.M);lines=[re.sub(r'@PLT$','',x.strip()) for x in tail[:b.start()].splitlines() if x.strip()];n=len(m.old['Body'](lines,{}).code);out={}
for label,ns in [('old',m.old),('new',m.new)]:
 times=[]
 for i in range(20):v,t=m.check(ns,'root',lines,plan);assert v=='ACCEPT',v;times.append(t)
 out[label]={'n':len(times),'median_seconds':statistics.median(times),'min_seconds':min(times),'max_seconds':max(times),'p95_seconds':sorted(times)[18]}
print(json.dumps({'name':'all-funded/root','instructions':n,'checks':out,'asm_sha256':hashlib.sha256(('\n'.join(lines)+'\n').encode()).hexdigest()},indent=2))
