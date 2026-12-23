"""Exact source/measurement/admission/run scope summary; no missing-as-pass."""
from pathlib import Path as P
import sys,json,collections,gzip,base64,hashlib
work,dst=map(P,sys.argv[1:])
def rows(p):
    if not p.exists():return []
    return [json.loads(l) for l in p.read_text().splitlines()]
emit={v:{r['design']:r for r in rows(work/('emitted-'+v)/'EMIT.jsonl')} for v in ('old','new')}
measured={(r['version'],r['design']):r for r in rows(work/'MEASURE.jsonl')}
finish={(r['version'],r['design']):r for v in ('old','new') for r in rows(work/('FINISH-'+v+'.jsonl'))}
build={(r['version'],r['design']):r for r in rows(work/'BUILD-RESULTS.jsonl')}
runs=rows(work/'RUN.jsonl')
assert len(runs)==len({(r['doc'],r['observer']) for r in runs})
per=collections.defaultdict(collections.Counter)
summary=collections.defaultdict(collections.Counter);mismatch=[]
for v in ('old','new'):
    for name,r in emit[v].items():
        s=summary[v];s['designs']+=1
        if r.get('emitted'):s['emitted']+=1;s['layout_model_matches']+=int(bool(r.get('layout_model_match')))
        else:s['emitter_refused']+=1
        m=measured.get((v,name),{})
        if m.get('measured'):
            s['measured_designs']+=1
            for f,x in m['frames'].items():
                s['measured_functions']+=1
                a=m['assembly_prologue'].get(f,{})
                if 'prologue_bytes'in a:
                    s['asm_prologue_available']+=1
                    if a['prologue_bytes']>x['bytes']:s['asm_exceeds_su']+=1;mismatch.append([v,name,f,a,x])
                    if a['prologue_bytes']==x['bytes']:s['asm_equals_su']+=1
                if a.get('unusual'):s['asm_additional_adjustment']+=1
        f=finish.get((v,name),{})
        if f.get('accepted'):
            s['finish_accepted']+=1;s['B_independent_equal']+=bool(f.get('B_match'));s['graph_independent_equal']+=bool(f.get('graph_match'))
        elif f:s['finish_or_measurement_refused']+=1
        if build.get((v,name),{}).get('built'):s['built']+=1
for r in runs:
    for v in ('old','new'):
        p=per[(v,r['design'])];s=summary[v];p['rows']+=1;s['observer_rows']+=1
        n=r['native'].get(v,{})
        if 'not_run'in n:p['not_run']+=1;s['native_not_run']+=1
        elif n.get('exact_reference'):
            p['exact']+=1;s['exact_reference']+=1
            term=n.get('terminal')
            kind=term.get('kind') if isinstance(term,dict) else term
            s['exact:'+str(kind)]+=1
            if r.get('selection_supplement'):s['exact_linked_supplement']+=1
            if kind=='return':s['executed_return_exact']+=1
        elif n.get('cap'):p['cap']+=1;s['native_cap']+=1
        else:p['mismatch']+=1;s['native_other']+=1;mismatch.append([v,r['design'],r['doc'],r['observer'],n.get('terminal'),n.get('first_difference')])
        if 'old_new_equal'in r:
            s['both_native_comparable']+=1;s['both_native_equal']+=bool(r['old_new_equal'])
table=['# SOURCE — measured stack and guard disposition','',
'All bytes from GCC -fstack-usage (static reports; x86-64 Linux only). Model cells and approximate bytes frozen; measured root and largest generated function shown separately. Accepted = source a1_bundle.finish with reported measured frames under 4000 and independent static check. Run columns count canonical exact reference matches / observer rows (not-run rows are not passes).','',
'| Design | old modeled cells / bytes | old measured root / max | old finish | old exact / rows | new modeled cells / bytes | new measured root / max | new finish | new exact / rows |','|---|---:|---:|---|---:|---:|---:|---|---:|']
for name in emit['old']:
    fields=[name]
    for v in ('old','new'):
        r=emit[v][name];m=measured.get((v,name),{});f=finish.get((v,name),{});p=per[(v,name)]
        fields.append(str(r['model']['d']['cells'])+' / '+str(r['model']['d']['approx_frame']))
        fields.append(str(m['frames']['root']['bytes'])+' / '+str(max(x['bytes'] for x in m['frames'].values())) if m.get('measured') else 'NOT MEASURED')
        if f.get('accepted'):fields.append('accept (B='+str(f['B'])+')')
        else:fields.append('refuse: '+str(f.get('reason',r.get('error','NOT RUN'))).replace('|','\\|'))
        fields.append(f"{p['exact']} / {p['rows']}" if p['rows'] else 'NOT RUN')
    table.append('| '+' | '.join(fields)+' |')
(dst/'TABLE.md').write_text('\n'.join(table)+'\n')
(dst/'SUMMARY.json').write_text(json.dumps(dict(versions={v:dict(s) for v,s in summary.items()},recorded_mismatch_or_assembly_underestimate=mismatch),indent=2)+'\n')
print(json.dumps({v:dict(s) for v,s in summary.items()},sort_keys=True))
# Compress raw logs into text parts with published exact decoded hash. Redact only
# scratch path prefixes in command/exception logs (source filenames/digests kept).
sources=list(work.glob('*.jsonl'))+[work/('emitted-'+v)/'EMIT.jsonl' for v in ('old','new')]
for p in sources:
    if not p.exists():continue
    label=('EMIT-'+p.parent.name.removeprefix('emitted-')+'.jsonl') if p.name=='EMIT.jsonl' else p.name
    data=p.read_bytes().replace(str(work.resolve().parents[1]).encode()+b'/',b'<scratch>/')
    if len(data)<100000:(dst/label).write_bytes(data);continue
    z=gzip.compress(data,mtime=0);e=base64.b64encode(z)
    for i in range(0,len(e),120000):(dst/(label+'.gz.b64.'+str(i//120000).zfill(3))).write_bytes(e[i:i+120000]+b'\n')
    (dst/(label+'.REPLAY.txt')).write_text('Concatenate base64 parts in lexical order, base64-decode, gzip-decompress.\nUncompressed SHA256 '+hashlib.sha256(data).hexdigest()+'\nCompressed SHA256 '+hashlib.sha256(z).hexdigest()+'\nUncompressed bytes '+str(len(data))+'\n')
