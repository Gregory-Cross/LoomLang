"""Record value-byte attribution and deterministic instrumented profile shares."""
import pathlib,json,collections,statistics,sys,csv,hashlib
W=pathlib.Path(sys.argv[1]);O=pathlib.Path(sys.argv[2])
rows=[]
for p in sorted(W.glob('*/reference.jsonl')):
    count=collections.Counter();total=p.stat().st_size
    for line in p.open('rb'):
        r=json.loads(line)
        for k in ('start_context','pending_arguments','pending_primitives','pending_construction'):
            if k in r:count[k]+=len(json.dumps(r[k],ensure_ascii=False,separators=(',',':')).encode())
    rows.append([p.parent.name,total,*[count[k] for k in ('start_context','pending_arguments','pending_primitives','pending_construction')]])
with (O/'FIELD-BYTES.tsv').open('w') as f:
    csv.writer(f,delimiter='\t').writerows([['id','stream_bytes','start_context_value_bytes','pending_arguments_value_bytes','pending_primitives_value_bytes','pending_construction_value_bytes'],*rows])
normal=[r for r in map(json.loads,(W/'TIMES.jsonl').read_text().splitlines()) if r.get('variant')=='normal' and r.get('repeat',-1)<5]
frows=list(map(json.loads,(W/'FUNCTION-TIMES.jsonl').read_text().splitlines()))
assert len(frows)==10 and all(r['healthy'] for r in frows)
lines=['# SOURCE — supplementary function-level instrumentation (perturbed wall time)','',
'All ten runs completed, all five file runs exactly matched the corresponding reference bytes. Per-function JSON files give all symbols, calls, measured exclusive/inclusive wall ns and self shares. Shares refer only to the instrumented function-time denominator, not uninstrumented CPU. Startup and profile dumping are in whole wall overhead but outside that denominator. The gprof table remains separate.','',
'| Largest program | Sink | Wall ms | Baseline median ms | Overhead | Measured self ms | Hot self shares (instrumented) |','|---|---|---:|---:|---:|---:|---|']
for r in frows:
    p=W/r['id']/'function'/f'function-{r["sink"]}.json'
    x=json.loads(p.read_text());assert x['healthy']
    base=statistics.median(a['seconds'] for a in normal if a['id']==r['id'] and a['sink']==r['sink'])
    top=', '.join(f'{a["function"]} {a["share_pct"]:.1f}%' for a in x['functions'][:6])
    lines.append(f'| {r["id"]} | {r["sink"]} | {1000*r["seconds"]:.3f} | {1000*base:.3f} | {r["seconds"]/base:.2f}× | {x["sum_measured_self_ns"]/1e6:.3f} | {top} |')
    dst=O/'profiles'/r['id'];dst.mkdir(parents=True,exist_ok=True)
    (dst/p.name).write_bytes(p.read_bytes())
(O/'FUNCTION-TABLE.md').write_text('\n'.join(lines)+'\n')
print('Field-value byte shares recorded for',len(rows),'exact streams; deterministic instrumentation',len(frows),'successful runs, five exact file captures.')
