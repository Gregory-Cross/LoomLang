import pathlib, tempfile, sys, hashlib, json, time
P=pathlib.Path
sys.path.insert(0,str(P(__file__).resolve().parents[1]/'delivery'))
import run_sheet as r
assert hashlib.sha256(P(r.__file__).read_bytes()).hexdigest()=='76d848af5e7daf15773ada6bb4cdd023481f03acef558b0f7faaf0420ff9ab99'
r.LEAD=[sys.executable]
with tempfile.TemporaryDirectory(prefix='q0555-race-',dir=P(__file__).parent) as tmp:
 p=P(tmp);st=p/'start.json'
 st.write_text(json.dumps({'batch':'B','start':'s','context':{'schedule':'no-external-interruption'},'grant':{'W':1,'C':0}}))
 end=b'{"batch":"B","start":"s","observer":"ordinary","kind":"public-projection","projection":{"result":7}}\n'
 f=p/'changed-self.py';f.write_text(f'import os,sys,pathlib\nsys.stdin.buffer.read()\nos.write(1,{end!r})\npathlib.Path(__file__).open("ab").write(b"# own file changed")\n')
 dest=p/'changed'
 try:r.run(st,dest,f);print('changed own program ACCEPTED')
 except (ValueError,OSError) as e:print('changed own program rejected',e,'destination exists',dest.exists())
 # child remains in ordinary POSIX session; it would append output after parent exit
 child=p/'child.py';child.write_text('import time,os\ntime.sleep(0.5)\nos.write(1,b"late child output")\n')
 f=p/'parent.py';f.write_text(f'import os,sys,subprocess\nsys.stdin.buffer.read()\nsubprocess.Popen([sys.executable,{str(child)!r}])\nos.write(1,{end!r})\n')
 t=time.monotonic();s,why,sha=r.run(st,p/'descendant',f);elapsed=time.monotonic()-t
 print('finite descendant parent',s['ended'],'record bytes exact',(p/'descendant'/'record.jsonl').read_bytes()==end,'elapsed < 0.5s',elapsed<.5)
 # start path modified independently after initial capture: held bytes kept in folder
 f=p/'change-start.py';f.write_text(f'import os,sys,pathlib\nsys.stdin.buffer.read()\npathlib.Path({str(st)!r}).write_text("different scratch text")\nos.write(1,{end!r})\n')
 orig=st.read_bytes();s,_,_=r.run(st,p/'start-copy',f)
 print('original start captured',s['ended'],(p/'start-copy'/'start.json').read_bytes()==orig,'source changed',st.read_bytes()!=orig)
