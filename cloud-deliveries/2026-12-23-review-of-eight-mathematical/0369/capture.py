"""capture(doc, observer) -> raw bytes of the record that the reference evaluator writes, or None (refused). LOOM_EVAL names the evaluator."""
import json, os, subprocess
EVAL=os.environ['LOOM_EVAL']
def capture(doc, observer='ordinary', timeout=60):
    data=json.dumps(doc,ensure_ascii=False).encode()
    key=doc.get('fixture_key') or doc['batch']+'/'+doc['start']
    p=subprocess.run([EVAL,key,observer,'program-stdin',str(len(data))],input=data,capture_output=True,timeout=timeout)
    return (p.stdout if p.returncode==0 else None), p.stderr.decode(errors='replace').strip()
