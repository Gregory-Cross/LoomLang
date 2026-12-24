"""Both inputs of 09, 11, 12 and 14 on edition 4 (profile a4-pair): the answer and the price of answers.json, and a stop with one unit less of each."""
import json,runpy,subprocess,sys
from pathlib import Path
root,ev=Path(sys.argv[1]),sys.argv[2]
s=runpy.run_path(str(root/'examples/run.py'));bad=0
kinds={'14':'table','12':'polynomial','09':'shortest','11':'planarity'}
def run(doc):
    b=s['raw'](doc);p=subprocess.run([ev,doc['batch']+'/'+doc['start'],'ordinary','program-stdin',str(len(b))],input=b,capture_output=True)
    paid=[0,0];last=None
    for l in p.stdout.splitlines():
        r=json.loads(l)
        if r.get('kind')=='private-event':paid=[a+b for a,b in zip(paid,r['event_debit'])]
        last=r
    return last,paid
for code,kind in kinds.items():
    p=next((root/'examples').glob(code+'-*'));graph=json.loads((p/'program.json').read_text())
    for a in json.loads((p/'answers.json').read_text()):
        w,c=a['paid']
        for W,C in ((w,c),(w-1,c),(w,c-1)):
            x=json.loads((p/a['input']).read_text());x['grant']={'W':W,'C':C}
            doc,_,_=s['make_start'](graph,kind,x);doc['context']['descriptors']['profile']='a4-pair'
            last,paid=run(doc);z=last.get('projection',last);full=(W,C)==(w,c)
            ok=(z.get('result')==a['ending']['result'] and paid==[w,c]) if full else 'stop' in z
            bad+=not ok;print('ok ' if ok else 'BAD',code,a['input'],[W,C],json.dumps(z)[:150],paid,a['ending'])
print(bad,'wrong');sys.exit(bad>0)
