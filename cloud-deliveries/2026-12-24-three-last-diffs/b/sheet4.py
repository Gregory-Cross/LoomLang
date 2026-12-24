"""Every start of edition 4's set through run_sheet.py's own functions, both observers; the sheet's word beside what edition 4's page says of exit, output and words."""
import sys, json, collections, re, pathlib, tempfile
from concurrent.futures import ProcessPoolExecutor
S=pathlib.Path(__file__).resolve().parents[1]; sys.path.insert(0,str(S/'e4/docs/start')); sys.dont_write_bytecode=True
import run_sheet as r
EV=str(S/'loom4/evaluator')
PAGE=re.compile(rb'(?:\A|\n)(refused:|program:|document:|reader:)')
def one(a):
    raw,obs=a
    s,f=r.ask(raw,obs,EV); word,why=r.verdict(s,f)
    out,err=f['record'],f['stderr']
    if s['exit']==2 and not out and PAGE.search(err): e4='refused document'
    elif s['exit']==0 and out:
        last=json.loads(out.splitlines()[-1])
        if last['kind']=='pre-entry': e4='pre-entry report'
        else:
            p=last['projection']; e4='run: '+('result' if 'result' in p else 'failure' if 'failure' in p else 'stop '+('refused for '+p['stop']['axis'] if 'axis' in p['stop'] else 'ordered'))
    else: e4=f"incomplete exit {s['exit']} {err[:60]}"
    return word,e4
if __name__=='__main__':
    lines=(S/'e4/compiler/m2/editions/E4/tests/starts.jsonl').read_bytes().split(b'\n')
    docs=[l for l in lines if l]
    print(len(docs),'documents')
    with ProcessPoolExecutor(4) as p: c=collections.Counter(p.map(one,[(d,o) for d in docs for o in('ordinary','linked-exact')],chunksize=20))
    for k,n in sorted(c.items()): print(n,k)
