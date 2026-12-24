import subprocess,sys,os,re,shutil,tempfile,concurrent.futures as cf
S=os.getcwd(); src=open('atk/player.py').read(); modes=['good']+[m for m in dict.fromkeys(re.findall(r"mode=='([\w-]+)'",src)) if m!='good']
start0=open('work/docs/start/first.json','rb').read()
def go(a):
    m,w=a; t=tempfile.mkdtemp(dir=S+'/atk'); st=t+'/s.json'; open(st,'wb').write(start0); pl=t+'/player.py'; open(pl,'w').write(src); player=pl
    if m=='link-switched': player=t+'/link.py'; os.symlink(pl,player)
    e=dict(os.environ,MODE=m,EV=S+'/loom-linux/evaluator',F=t+'/out',START=st,ME=pl,LINK=player,GOOD=S+'/r1/record.jsonl',LATER='1.5' if 'child' in m else '0')
    p=subprocess.run([sys.executable,'atk/drive.py',S+'/'+w,st,t+'/out',player,'2'],env=e,capture_output=True,text=True)
    sz=sum(os.path.getsize(t+'/out/'+f) for f in os.listdir(t+'/out')) if os.path.isdir(t+'/out') else 0
    shutil.rmtree(t,ignore_errors=True); return m,w,(p.stdout.strip() or p.stderr[-300:]),sz
with cf.ThreadPoolExecutor(4) as e: R=list(e.map(go,[(m,w) for m in modes for w in ('old','new')]))
for m,w,o,sz in R: print(f"{m:26}{w}  {o}  [{sz>>20} MB]" if sz>>20 else f"{m:26}{w}  {o}")
