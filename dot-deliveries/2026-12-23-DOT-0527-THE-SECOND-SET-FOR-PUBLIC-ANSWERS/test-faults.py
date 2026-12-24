import pathlib,subprocess,sys,fcntl,resource,json
q=pathlib.Path(__file__).resolve().parents[1];p=q/'delivery/contrib/second-set-public';docs=next((q/'inputs/dot-deliveries').glob('*0520*'))/'contrib/second-set/documents'
resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30))
lock=open(q.parent/'loom-workshop-r5/build.lock','a')
for kind in ['healthy','other-case','wrong-price','crash','two-lines','no-line','leading-zero']:
 for observer in ['ordinary','linked-exact']:
    exe=[sys.executable,'-B',str(p/('standin.py' if kind=='healthy' else 'faults.py'))]+([] if kind=='healthy' else [kind]+([str(docs/'get-15-14-hold.json')] if kind=='other-case' else []))
    fcntl.flock(lock,fcntl.LOCK_EX)
    try:r=subprocess.run([sys.executable,'-B',str(p/'run.py'),'--documents',str(docs),'--case','get-33-16','--observer',observer,'--',*exe],capture_output=True,timeout=30)
    finally:fcntl.flock(lock,fcntl.LOCK_UN)
    vals=[json.loads(l) for l in r.stdout.splitlines()]
    assert len(vals)==2, (kind,r.returncode)
    row={'fault':kind,'observer':observer,'exit':r.returncode,**vals[0]}
    print(json.dumps(row),flush=True)
    assert (r.returncode==0)==(kind=='healthy')
