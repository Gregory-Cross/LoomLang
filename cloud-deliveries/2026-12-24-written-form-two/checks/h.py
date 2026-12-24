import sys, subprocess, json
sys.dont_write_bytecode=True
import os
sys.path.insert(0,os.environ['TOOL']); EV=os.environ['EVALUATOR']   # folder of loomtext.py; the reference evaluator
import loomtext as L
def run(doc):
    b=(doc if isinstance(doc,str) else L.raw(doc)).encode(); d=json.loads(b)
    p=subprocess.run([EV,d['batch']+'/'+d['start'],'ordinary','program-stdin',str(len(b))],input=b,capture_output=True)
    if p.returncode: return 'EVALUATOR REFUSES '+p.stderr.decode()[:150]
    x=[json.loads(l) for l in p.stdout.splitlines()]
    if b'"pre-entry"' in p.stdout.splitlines()[-1]: return 'EVALUATOR REFUSES '+p.stdout.decode()[-200:]
    q=[y['committed_pair'] for y in x if 'committed_pair' in y]; z=x[-1].get('projection',x[-1])
    return (json.dumps(z.get('result',z),ensure_ascii=False)[:160], q[-1] if q else None)
def t(text, inp='5', tail=True):
    if tail and '\ninput' not in text: text+=f'\ninput {inp}\ngrant 90000 9000\n'
    try: P=L.Program(text)
    except L.Refused as e: return 'refused: '+str(e)
    except Exception as e: return f'BROKE {type(e).__name__} {e}'
    return run(P.doc) if 'batch' in P.doc else 'taken'
