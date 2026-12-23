"""Shared helper for reviewers: run one start document on the reference evaluator.
run(doc_or_bytes, observer='ordinary') -> dict(exit, lines, stderr, status, paid, count, result, projection, bytes)
Transport: selector program-stdin. Key is batch/start."""
import json,subprocess,os
EXE=os.environ.get('LOOM_EVAL',os.path.join(os.path.dirname(os.path.abspath(__file__)),'evaluator'))
def run(doc,observer='ordinary',key=None,timeout=60):
    if isinstance(doc,(bytes,bytearray)):
        raw=bytes(doc); 
        if key is None: j=json.loads(raw); key=j['batch']+'/'+j['start']
    else:
        raw=json.dumps(doc,ensure_ascii=False,separators=(',',':')).encode()
        if key is None: key=doc['batch']+'/'+doc['start']
    p=subprocess.run([EXE,key,observer,'program-stdin',str(len(raw))],input=raw,capture_output=True,timeout=timeout)
    lines=[json.loads(l) for l in p.stdout.splitlines()]
    out={'exit':p.returncode,'lines':lines,'stderr':p.stderr.decode('utf8','replace')[:600],'bytes':len(p.stdout),'raw':p.stdout}
    ev=[l for l in lines if l.get('kind')=='private-event']
    out['paid']=ev[-1]['committed_pair'] if ev else [0,0]
    out['commits']=ev[-1]['committed_prefix_after'] if ev else 0
    last=lines[-1] if lines else None; out['last']=last
    out['status']='tool-error' if p.returncode else 'none' if not last else last['kind']
    if last and last['kind']=='public-projection':
        pr=last['projection']; out['projection']=pr
        out['status']='return' if 'result' in pr else 'failure' if 'failure' in pr else 'stop' if 'stop' in pr else '?'
        out['result']=pr.get('result')
    return out
