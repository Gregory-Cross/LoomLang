"""Exact byte/arm-state ledger and timed family table; preserve limits."""
import json,collections,statistics,hashlib,gzip,base64,sys
from pathlib import Path as P
work,dst=map(P,sys.argv[1:])
def rows(p):
    if not p.exists():return []
    return [json.loads(l) for l in p.open(encoding='utf8')]
bench=rows(work/'BENCH.jsonl');groups=collections.defaultdict(list)
for r in bench:
    if r['arm']!='size-only':groups[r['id'],r['recipe'],r['arm']].append(r)
t=['# SOURCE — timings on guarded production images','',
   'Elapsed native child wall time incl startup/pipe capture; no build/reference comparison time. Each cell shows exact-comparison repeats, median/range milliseconds, max child RSS (includes launch context). All arms interleaved within seven rounds. Both recipes have -O0; project additionally forbids inline/LTO with exact source flags.','',
   '| Recipe | Family | Arm | Exact/n | Median ms | min–max ms | Max RSS KiB | Median user ms |','|---|---|---|---:|---:|---:|---:|---:|']
for k,g in groups.items():
    good=[r for r in g if r.get('match')]
    if good:
        ts=[r['seconds']*1000 for r in good]
        t.append(f'| {k[1]} | {k[0]} | {k[2]} | {len(good)}/{len(g)} | {statistics.median(ts):.3f} | {min(ts):.3f}–{max(ts):.3f} | {max(r["rss_KiB"] for r in good)} | {1000*statistics.median(r["user"] for r in good):.3f} |')
    else:t.append(f'| {k[1]} | {k[0]} | {k[2]} | 0/{len(g)} | NOT MEASURED | — | — | — |')
t.extend(['','Size-only prior 128 cases (not run):'])
for r in bench:
    if r['arm']=='size-only':t.append(f"- {r['recipe']} {r['id']}: {r['guard'].get('frames')} — {r['guard'].get('reason','accepted')}")
t.extend(['','## Paired baseline vs preferred combined macro (percentage reduction, positive faster)','',
          '| Recipe | Family | Median paired % | Min–max paired % | Ratio of median reduction % |','|---|---|---:|---:|---:|'])
for recipe in ('plain-O0','project'):
 for fam in ('chain-512','wide-2048','live-64','equal-64','deep-32'):
    b={r['repeat']:r['seconds'] for r in groups[fam,recipe,'baseline'] if r.get('match')}
    m={r['repeat']:r['seconds'] for r in groups[fam,recipe,'clean-macro'] if r.get('match')}
    common=b.keys()&m.keys()
    if common:
        changes=[100*(1-m[i]/b[i]) for i in common]
        t.append(f'| {recipe} | {fam} | {statistics.median(changes):.1f} | {min(changes):.1f}–{max(changes):.1f} | {100*(1-statistics.median(m.values())/statistics.median(b.values())):.1f} |')
(dst/'TIMES.md').write_text('\n'.join(t)+'\n')
s={};cross={};bad=[];identity_bad=[];identity_counts=collections.Counter()
images={(r['unit'],r['recipe'],r['arm']):r for r in rows(work/'IMAGES.jsonl')}
for phase,n in [('PEER',264),('E3',400),('E2',44),('E1',10),('DRAW',4000)]:
    rr=rows(work/(phase+'.jsonl'));cc=collections.Counter();xt=collections.Counter()
    seen={(r['id'],r['observer']) for r in rr};assert len(seen)==len(rr)
    for r in rr:
        b=r['native']['baseline'];ref=r['reference']['terminal']
        cc['reference:'+ref]+=1
        if b.get('reference_exact'):cc['baseline_reference_exact']+=1
        elif 'refusal'in b:cc['baseline_refusal:'+b['refusal'].get('phase','?')]+=1;cc['refusal_reason:'+b['refusal'].get('reason','?')]+=1
        else:cc['baseline_noncanonical_reference_match_or_mismatch:'+b.get('terminal','?')]+=1
        xt[(ref,b.get('terminal','refusal:'+b.get('refusal',{}).get('phase','?')))]+=1
        if r['reference'].get('cap'):cc['reference_process_cap']+=1
        for arm,v in r['native'].items():
            if v.get('reference_exact'):cc[arm+':reference_exact']+=1
            if v.get('cap'):cc[arm+':process_cap']+=1
            if arm=='baseline':continue
            if v.get('baseline_state_equal'):
                cc[arm+':exact_native_same_state']+=1
                if b.get('exit')==0 and not b.get('cap') and b.get('ready')=='R' and not b.get('stderr'):cc[arm+':canonical_native_same']+=1
                # image object and generated unit equality except writer
                unit=json.loads((work/'cases'/r['document']/'case.json').read_bytes())['unit']
                x,y=images[unit,'project','baseline'],images[unit,'project',arm]
                assert x['sha256']==b['image'] and y['sha256']==v['image']
                eq=x['unit']==y['unit'] and x['program_object']==y['program_object'] and all(x['units'][n]==y['units'][n] for n in x['units'] if n!='m1_records.c') and set(x['units'])==set(y['units'])
                identity_counts[phase]+=1
                if not eq:identity_bad.append([phase,r['tag'],r['observer'],arm])
            elif v.get('same_refusal'):cc[arm+':same_refusal']+=1
            else:bad.append([phase,r['tag'],r['observer'],arm,v.get('refusal'),v.get('terminal'),v.get('baseline_state_equal')])
    s[phase]={'planned_rows':n,'completed_rows':len(rr),'distinct_ids':len(seen),'counts':dict(cc),'reference_native_kind_pairs':[[a,b,c] for (a,b),c in sorted(xt.items())]}
(dst/'COMPARISON.json').write_text(json.dumps(dict(phases=s,patch_divergences=bad,generated_identity_checked_pairs=dict(identity_counts),generated_identity_divergences=identity_bad),indent=2)+'\n')
print('completed',[(p,v['completed_rows']) for p,v in s.items()],'patch divergences',len(bad),'generated identity failures',len(identity_bad))
# Copy or compress logs only after completed checkpoints. Sanitize scratch path
# prefixes while preserving document path suffix, source hashes and actual rows.
for p in sorted(work.glob('*.jsonl')):
 data=p.read_bytes().replace(str(work.resolve().parents[1]).encode()+b'/',b'<scratch>/')
 if len(data)<=100000:(dst/p.name).write_bytes(data);continue
 z=gzip.compress(data,mtime=0);e=base64.b64encode(z)
 for i in range(0,len(e),120000):(dst/(p.name+'.gz.b64.'+str(i//120000).zfill(3))).write_bytes(e[i:i+120000]+b'\n')
 (dst/(p.name+'.REPLAY.txt')).write_text('Concatenate base64 parts in lexical order, strip newlines, base64-decode, gzip-decompress.\nUncompressed SHA256 '+hashlib.sha256(data).hexdigest()+'\nCompressed SHA256 '+hashlib.sha256(z).hexdigest()+'\nUncompressed bytes '+str(len(data))+'\n')
