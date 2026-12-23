"""Summarize complete rows only; no conversion of missing or failed runs to passes."""
from pathlib import Path as P
import sys,json,collections,statistics,hashlib,gzip,base64
w,d=map(P,sys.argv[1:])
def rows(p):
    if not p.exists():return []
    out=[]
    for l in p.read_text().splitlines():
        try:out.append(json.loads(l))
        except json.JSONDecodeError:continue # incomplete last line only, report raw file size
    return out
def ok(m):return m.get('match') is True
tab=['# SOURCE — timed measurements; successful exact reference matches only\n','| Family | Arm | exact match/repeats logged | median wall ms | min/max ms | max child RSS KiB | median user ms |','|---|---|---:|---:|---:|---:|---:|']
groups=collections.defaultdict(list)
for r in rows(w/'BENCH.jsonl'):groups[(r['id'],r['arm'])].append(r)
for (fam,arm),rr in groups.items():
    good=[r for r in rr if ok(r) and r.get('reference_good')]
    if good:
        ts=[1000*r['seconds'] for r in good]
        tab.append(f"| {fam} | {arm} | {len(good)}/{len(rr)} | {statistics.median(ts):.3f} | {min(ts):.3f}/{max(ts):.3f} | {max(r['rss_KiB'] for r in good)} | {1000*statistics.median(r['user'] for r in good):.3f} |")
    else:tab.append(f"| {fam} | {arm} | 0/{len(rr)} | NOT MEASURED | — | — | — |")
(d/'TIMES.md').write_text('\n'.join(tab)+'\n')
summary={}
for phase in ('E3','DRAW','UBSAN'):
    rr=rows(w/(phase+'.jsonl'))
    c=collections.Counter()
    for r in rr:
        c['rows']+=1
        ref=r.get('reference',{})
        c['reference:'+str(ref.get('terminal','missing'))]+=1
        for arm,m in r.get('native',{}).items():
            c[arm+':rows']+=1
            if ok(m) and ref.get('exit')==0 and not ref.get('stderr') and not ref.get('cap'):c[arm+':matches']+=1
            elif 'emitter_or_build_refusal'in m:c[arm+':emitter_or_build_refusal']+=1
            elif m.get('cap'):c[arm+':cap']+=1
            elif 'error'in m:c[arm+':error']+=1
            elif m.get('exit')!=0:c[arm+':native_nonzero']+=1
            elif not ok(m):c[arm+':nonmatch']+=1
            else:c[arm+':reference_nonzero']+=1
            c[arm+':end:'+str(m.get('terminal','missing'))]+=1
        if r.get('baseline_combined_agree'):c['baseline_combined_agree']+=1
    summary[phase]=dict(c)
(d/'GATE-SUMMARY.json').write_text(json.dumps(summary,indent=2,sort_keys=True)+'\n')
# Digest-bound compressed JSONL logs, split into independently decodable pieces.
# Only public document names, normal outputs, sanitized tool-generated file paths.
for p in sorted(w.glob('*.jsonl')):
    # Overwrite only our delivery copy; replace private cloud workspace prefixes.
    data=p.read_bytes()
    prefixes=[str(w.resolve().parents[2]).encode()+b'/',str(w.resolve().parents[1]).encode()+b'/']
    for pref in prefixes:
        data=data.replace(pref,b'<scratch>/')
    if len(data)<140000:
        (d/p.name).write_bytes(data)
    else:
        gz=gzip.compress(data,mtime=0)
        enc=base64.b64encode(gz)
        for i in range(0,len(enc),120000):
            (d/(p.name+'.gz.b64.'+str(i//120000).zfill(3))).write_bytes(enc[i:i+120000]+b'\n')
        (d/(p.name+'.REPLAY.txt')).write_text('Concatenate base64 parts in lexical order, strip their newlines, base64-decode, gzip-decompress.\n'+f'Uncompressed bytes: {len(data)}\nUncompressed SHA256: {hashlib.sha256(data).hexdigest()}\nCompressed SHA256: {hashlib.sha256(gz).hexdigest()}\n')
print(json.dumps(summary,sort_keys=True))
