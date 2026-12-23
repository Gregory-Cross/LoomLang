# usage: python3 -I mkreal.py EVALUATOR OUTDIR EXAMPLES_DIR STARTS.json...
# Writes real records OUTDIR/<name>.jsonl and reports exit codes; also re-runs the five embedded examples.
import json,subprocess,sys,pathlib,re
ev,out,exd,*files=sys.argv[1:]
out=pathlib.Path(out);out.mkdir(parents=True,exist_ok=True);seen=set()
def run(doc,obs):
    b=json.dumps(doc,ensure_ascii=False).encode()
    p=subprocess.run([ev,doc['batch']+'/'+doc['start'],obs,'program-stdin',str(len(b))],input=b,capture_output=True)
    return p.returncode,p.stdout,p.stderr
def save(name,doc,obs):
    rc,o,e=run(doc,obs);n=re.sub(r'[^A-Za-z0-9.-]','_',f'{name}-{obs}')
    last=''
    if rc==0:
        (out/(n+'.jsonl')).write_bytes(o);x=json.loads(o.splitlines()[-1])
        last=x['kind']+' '+json.dumps(x.get('projection',x.get('report')))[:110]
    print(n,'rc',rc,'lines',o.count(b'\n'),last or e.decode()[:140])
for f in files:
    for d in json.load(open(f)):
        for obs in('linked-exact','ordinary'):save(d['batch']+'-'+d['start'],d,obs)
for f in sorted(pathlib.Path(exd).glob('*.json')):
    d=json.loads(f.read_bytes());rc,o,e=run(d,'linked-exact')
    print('EXAMPLE',f.stem,'rc',rc,'bytes equal',o==(f.parent/(f.stem+'-linked-exact.jsonl')).read_bytes())
    for g in({'W':100000,'C':0},{'W':100000,'C':1},{'W':0,'C':5},{'W':12,'C':100}):
        d['grant']=g;save(f"x-{f.stem}-W{g['W']}C{g['C']}",d,'linked-exact')
    d['grant']={'W':100000,'C':100000};d['context']['schedule']={'selection':['d','entry',1],'after':'commit','cause':'power'};save(f'x-{f.stem}-interrupt',d,'linked-exact')
