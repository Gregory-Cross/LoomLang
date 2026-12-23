from pathlib import Path as P
import json,sys
w,d=map(P,sys.argv[1:])
out=['# SOURCE — instrumented combined patch function wall shares','', 'Supplementary instrumentation (prior 0309 exact hooks), timing perturbation is not normal runtime. Self percentages use summed measured exclusive function time, not elapsed wall time. Inclusive fragment/context/pending times overlap other functions and must not be added to the self shares.','', '| Case | Healthy | Top functions (self share) | Fragment/context/pending inclusive ms |', '|---|---|---|---|']
for p in sorted(w.glob('*/function/function-file.json')):
    j=json.loads(p.read_text())
    fs=j['functions']
    a=', '.join(f"{f['function']} {f['share_pct']:.1f}%" for f in fs[:5])
    b=', '.join(f"{f['function']} {f['inclusive_ns']/1e6:.3f}" for f in fs if f['function'] in ('context','fragments','pending') and f['generated_source'].startswith('m1_records.c'))
    out.append(f"| {p.parent.parent.name} | {j['healthy']} | {a} | {b} |")
    (d/(p.parent.parent.name+'-profile.json')).write_bytes(p.read_bytes())
(d/'PROFILE.md').write_text('\n'.join(out)+'\n')
