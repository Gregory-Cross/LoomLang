import pathlib,re,subprocess,sys,os
w=pathlib.Path(sys.argv[1]); lean=sys.argv[2]; edition=sys.argv[3]
src=w/'src/reference/lean'/('E'+edition); out=w/('o'+edition)
done=set()
def build(mod):
 if mod in done:return
 p=src/pathlib.Path(*mod.split('.')).with_suffix('.lean')
 if not p.is_file():return
 for m in re.findall(r'^import ([A-Za-z0-9_.]+)',p.read_text(),re.M):build(m)
 o=out/pathlib.Path(*mod.split('.')).with_suffix('.olean'); o.parent.mkdir(parents=True,exist_ok=True)
 env={**os.environ,'LEAN_PATH':str(out),'LEAN_NUM_THREADS':'1'}
 print(mod,flush=True)
 subprocess.run(['flock','-w','180',sys.argv[4],'bash','-c','ulimit -v 8388608; exec timeout 150 "$@"','_',lean,'-j1','-s65536','-o',str(o),str(p)],env=env,cwd=src,check=True)
 done.add(mod)
for m in sys.argv[5:]:build(m)
