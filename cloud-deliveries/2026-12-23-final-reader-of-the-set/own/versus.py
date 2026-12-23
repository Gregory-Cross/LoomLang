import sys,subprocess,json; sys.path.insert(0,'/tmp/claude-0/mine'); import page_eval as p
from pathlib import Path
for f in sorted(Path(sys.argv[1]).glob('*.json')):
    raw=f.read_bytes()[:-1]
    try: d=json.loads(raw); key=d['batch']+'/'+d['start']
    except Exception: key='x/x'
    for o in ('ordinary','linked-exact'):
        c,t,m=p.answer(raw,o); r=subprocess.run(['/tmp/claude-0/build/ref',key,o,'program-stdin',str(len(raw))],input=raw,capture_output=True)
        if r.returncode==2: 
            if o=='ordinary': print('ok ' if c==2 else 'BAD',f.stem,'|',m,'|',r.stderr.decode().strip()[:150])
        else: print('ok ' if (c,t.encode())==(0,r.stdout) else 'BAD',f.stem,o,t.count('\n') if c==0 else m, r.stdout[-260:].decode() if o!='ordinary' else '')
