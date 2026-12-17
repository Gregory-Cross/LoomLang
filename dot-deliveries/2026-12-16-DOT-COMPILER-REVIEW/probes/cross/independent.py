"""Independent audit controls: provide the pinned checkout, and OCaml 5.5.2 on PATH.
Linux; run in isolated scratch with python3 -B. No production launcher or native Loom build."""
import sys, tempfile, resource, hashlib, importlib.util, json, subprocess
from pathlib import Path
from collections import Counter, defaultdict

resource.setrlimit(resource.RLIMIT_AS, (1<<30, 1<<30))
tree=Path(sys.argv[1]).resolve()
sha=lambda b: hashlib.sha256(b).hexdigest()
read=lambda f: json.loads(f.read_bytes())
comp=tree/'compiler'
sys.path.insert(0,str(comp))
import conformance_data as cd
doc=(comp/'CONFORMANCE.md').read_bytes()
assert sha(doc)!=cd.CONTRACT_SHA256 and sha(b''.join(doc.splitlines(True)[:206]))==cd.CONTRACT_SHA256
try:
    cd.load_suite(None)
except ValueError as exc:
    assert str(exc).startswith('stale binding') and str(exc).endswith('CONFORMANCE.md')
    print('B contract: 206-line prefix matches; full document rejected before paper lookup')
else:
    raise AssertionError('unexpectedly accepted')
fr=comp/'m2/frozen/A1'
for batch in ['A','B']:
    base=fr/('batch-'+batch)
    rows=read(base/'CONTROLS.json')['rows']
    streams=sorted({r['stream']['path'] for r in rows if r.get('stream') and r['stream'].get('path')})
    costs=defaultdict(set)
    for fn in streams:
        for line in (base/fn).read_bytes().splitlines():
            x=json.loads(line)
            if x.get('event') in ('add','sub') and x.get('phase')=='WorkCheck':
                p,=[z for z in x['fragments'] if 'width_evidence' in z]
                costs[x['event'],p['width_evidence']['classification']].add(x['start'])
    print(batch,len(rows),'controls;',len(streams),'stream paths;', sorted((e, sorted(s)) for e,s in costs.items()))
    if batch=='A':
        exact=[r for r in rows if r['comparison']=='exact agreement']
        print('exact agreement',len(exact),sorted(Counter(x['terminal_class'] for x in exact).items()))
        for r in exact:
            if r['terminal_class']=='pre-entry refusal':
                assert read(base/r['stream']['path'])['kind']=='pre-entry'
    else:
        rec=read(base/'RECEIPTS.json')
        obs=read(base/'OBSERVATIONS.json')
        group=defaultdict(list)
        assert len(rows)==len(rec)==len(obs)==len({x['receipt'] for x in rows})==168
        for row in rows:
            k=row['receipt']
            assert k in obs and rec[k]['image_binding']==row['image_binding'] and rec[k]['compiled_receipt'].startswith('NOT RUN')
            if row['build_mode']=='development':
                projection=(row['observer'],row['subject']['sha256'],row['reference_exit'],tuple(rec[k]['formal']))
                group[projection+tuple((base/row[f]['path']).read_bytes() for f in ('emitted_offer','reference_input','stream','stderr'))].append(row)
        pairs=[g for g in group.values() if len(g)==2 and len({r['cleanup'] for r in g})==2]
        print('distinct formal pairs',len({tuple(x['formal']) for x in rec.values()}),
              'distinct offer/stream pairs',len({(r['emitted_offer']['sha256'],r['stream']['sha256']) for r in rows}),
              'opposite-cleanup development pairs',len(pairs))
        for g in pairs:
            if any(r['receipt']=='A431/CB4/ordinary/development' for r in g):
                for r in g:
                    a=r['account']
                    print(r['receipt'],r['cleanup'],a['held_before_close'],a['backstop_releases'],a['raw_S2'],len(obs[r['receipt']]['hooks']))
ref=tree/'reference/ocaml'
spec=importlib.util.spec_from_file_location('stage',ref/'run.py')
stage=importlib.util.module_from_spec(spec)
spec.loader.exec_module(stage)
with tempfile.TemporaryDirectory(dir='.') as scratch:
    out=Path(scratch).resolve()
    locks=stage.lock_entries(stage.SOURCE_LOCK+stage.SWITCH_LOCKS['regular'],18)
    names=stage.stage_sources(out, False, locks.copy())
    for nm,b in stage.REGULAR_SOURCES.items():
        locks[Path(nm)]=stage.expected_binding(nm,b)
    assert len(names)==18 and all(stage.binding(out/n,n)==locks[Path(n)] for n in names)
    units=[]
    for mod in stage.MODULES:
        if mod in stage.INTERFACES:
            units.append(mod+'.mli')
        units.append(mod+'.ml')
    print('regular post-stage locks',len(names),'OCaml bytecode', subprocess.check_output(['ocamlc','-version']).decode().strip())
    subprocess.run(['ocamlc','-o','evaluator',*units],cwd=out,check=True)
    s=next(x for x in read(ref/'b8-program-starts.json') if x['start']=='G15')
    s['start']='Vcheck'
    s['fixture_key']='B8/Vcheck@'+s['fixture_key'].split('@')[-1]
    for obs in ('ordinary','linked-exact'):
        for offered in (False,True):
            s['admissions']['h0']='u1' if offered else 'v3'
            for count in (2,1,0):
                s['pool']['u1'][2]=count
                wire=json.dumps(s,separators=(',',':')).encode().hex()
                r=subprocess.run(['ocamlrun',str(out/'evaluator'),s['fixture_key'],obs,'program',wire],capture_output=True,cwd=out)
                print(obs,'also offered' if offered else 'reserved only',count,'exit',r.returncode,'bytes',len(r.stdout),'digest',sha(r.stdout)[:16],r.stderr.decode().strip().split(" at /rule_mode")[0])
                if count==2: gold=r.stdout
                assert r.returncode==(2 if offered and count!=2 else 0)
                if not offered: assert r.stdout==gold
    # Independent additional reference-only idea: AW02-shaped input with C=32.
    a=read(fr/'batch-A/reference-inputs/AW02.json')
    a['start']='Vaw'
    a['fixture_key']='B13/Vaw@'+a['fixture_key'].split('@')[-1]
    for observer in ('ordinary','linked-exact'):
        for allowance in (33,32):
            a['grant']['C']=allowance
            wire=json.dumps(a,separators=(',',':')).encode().hex()
            r=subprocess.run(['ocamlrun',str(out/'evaluator'),a['fixture_key']+'/metered',observer,'program',wire],capture_output=True,cwd=out,check=True)
            event,=[x for x in map(json.loads,r.stdout.splitlines()) if x.get('event')=='add']
            assert event['phase']=='WorkCheck' and event['balances_before']==[159,allowance]
            quote,cut=event['fragments']
            assert cut['size_pass']=='unreached' and event['event_debit']==[0,0]
            meta=cut['width_evidence']
            assert meta['possible_widths']['members']==[32,33]
            print('AW02 shape, W=162',observer,'C=',allowance,'image',meta['deficit_image']['members'],'classification',meta['classification'],'exact',meta['exact_deficit'])
def private(batch,key):
    return [v for v in map(json.loads,(fr/f'batch-{batch}'/'streams'/f'{key}.jsonl').read_bytes().splitlines()) if v.get('kind')=='private-event']

for batch,name in [('A','INVOICES'),('B','CHECKS')]:
    events=read(fr/f'batch-{batch}/{name}.json')
    events={k:v for k,v in events.items() if isinstance(v,list)}
    count=0
    for key,items in events.items():
        lines=private(batch,key)
        for e,v in zip(lines,items,strict=True):
            count+=1
            if batch=='A':
                assert all(e[k]==v[k] for k in ('phase','site','visit','settled'))
                if e.get('requested') is not None:
                    assert e['requested'][0]==v['work']
            else:
                assert [e[k] for k in ('site','visit','phase','committed_prefix_after','committed_pair')]==v
    print(name,len(events),count,'matched selected event fields')

aw=read(fr/'batch-A/AW.json')
phase_count=Counter()
bits=lambda x:max(1,x.bit_length())
for obligation in aw:
    start=obligation['obligation']
    x,y=obligation['operands']
    a,b=bits(x),bits(y)
    m=max(a,b)
    op='sub' if 5<=int(start[2:])<=12 else 'add'
    w=a+b+(a if op=='sub' else m+1)+4*bits(2*(a+b+2))+2*(m+1)
    c=bits(max(0,x-y) if op=='sub' else x+y)
    for obs in ('ordinary','linked-exact'):
        k=start+'-'+obs
        line,=[e for e in private('A',k) if e.get('event')==op]
        bW,bC=line['balances_before']
        phase='WorkCheck' if bW<w else 'ConstructionCheck' if bC<c else 'Commit'
        assert w==line['requested'][0]
        assert read(fr/'batch-A/INVOICES.json')[k][-1]['offline_width']==c
        assert phase==line['phase'] and line['settled']==([bW-w,bC-c] if phase=='Commit' else [bW,bC])
        phase_count[phase]+=1
print('wide arithmetic', sorted(phase_count.items()))
