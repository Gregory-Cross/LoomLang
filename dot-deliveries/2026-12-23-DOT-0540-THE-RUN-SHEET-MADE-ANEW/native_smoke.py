"""Run on Linux by Dot using newly built bound E3 evaluator; digest summaries only."""
import json,pathlib,subprocess,sys,hashlib,contextlib,io
import run_sheet as r
P=pathlib.Path;root=P.cwd();work=root/'work';build=root/'native-build';q=work/'reference/ocaml/linux-quickstart.py'
first=work/'docs/start/first.json';d=json.loads(first.read_bytes());derived=root/'derived';derived.mkdir(exist_ok=True)
for label,edit in [('cut',lambda x:x['grant'].update(W=1)),('preentry',lambda x:x['grant'].pop('W')),('bad-doc',lambda x:x.update(extra=0))]:
    x=json.loads(first.read_bytes());edit(x);(derived/(label+'.json')).write_bytes(r.wire(x))
for label,where,want in [('first',work/'docs/start/first.json','result'),('interrupted',work/'docs/start/interrupted.json','stop'),('unmatched',work/'docs/start/unmatched.json','unmatched'),('no-solution',work/'docs/start/no-solution.json','result'),('times',work/'docs/start/times.json','result'),('cut',derived/'cut.json','cut'),('preentry',derived/'preentry.json','pre-entry'),('bad-doc',derived/'bad-doc.json','document-refusal')]:
    for obs in r.OBS:
        before=set(build.glob('run-*'))
        p=subprocess.run([sys.executable,'-B',str(q),str(build),'run',str(where),obs],stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=90)
        after=set(build.glob('run-*'))-before
        if len(after)!=1:
            print(json.dumps(dict(case=label,observer=obs,exit=p.returncode,folders=len(after),verdict='NO_CAPTURE')));continue
        f=after.pop()
        if not (f/'run.json').exists():
            print(json.dumps(dict(case=label,observer=obs,exit=p.returncode,verdict='NO_SHEET')));continue
        s=r.load_sheet(f)
        buf=io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc=r.check(f,[str(build/'evaluator'),'{key}','{observer}','program-stdin','{bytes}'])
        good=s['ending']==want and rc==r.code(s) and ('output, diagnostic and exit match' in buf.getvalue()) and (f/'start.json').read_bytes()==where.read_bytes()
        print(json.dumps(dict(case=label,observer=obs,quickstart=p.returncode,ending=s['ending'],expected=want,check=rc,record=s['record'],start=s['start'],build=s['build']['file'],matched=good)))
