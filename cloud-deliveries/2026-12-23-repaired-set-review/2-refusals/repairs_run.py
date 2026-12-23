import json,subprocess
def run(ref,doc,obs,key=None):
    """(exit, kind of the last line, ending or words)"""
    try:
        if key is None: d=json.loads(doc); key=d['batch']+'/'+d['start']
    except Exception: key='x/x'
    p=subprocess.run([ref.encode(),key,obs,'program-stdin',str(len(doc))],input=doc,capture_output=True,timeout=20)
    if p.returncode: return p.returncode,None,p.stderr.decode(errors='replace').strip()[:300]
    last=json.loads(p.stdout.splitlines()[-1].decode(errors='replace'),strict=False)
    return 0,last.get('kind'),(last['report']['cause'] if last.get('kind')=='pre-entry' else next((k for k in('result','failure','stop') if k in last.get('projection',{})),'?'))
