"""Read-only analysis of the preserved ordinary benchmark result logs.
No program generation, native execution, build, mutation or sanitizer.
Use python -B analyze_normal.py PATH_TO_WORK --out DIR for a final snapshot.
"""
import argparse, base64, collections, gzip, hashlib, json, pathlib
from collections import Counter, defaultdict
NORMAL=('normal-results','normal-batch-results')
LARGE='large-results'
POSITIVE={'agree-return','agree-stop','agree-failure'}
def counts(x):return dict(sorted(x.items(),key=lambda z:str(z[0])))
def sha(b):return hashlib.sha256(b).hexdigest()
def read_lines(p):
    if not p.exists():return b'',[]
    raw=p.read_bytes(); k=raw.rfind(b'\n')+1
    raw=raw[:k]
    return raw,[json.loads(x) for x in raw.splitlines()]
def key(r):return (r['n'],r['v'],r['o'])
def signature(r):
    return (r['classification'],r.get('same_bytes'),r.get('ref_hash'),r.get('native_hash'),tuple(r.get('bytes',[])),tuple(r.get('ending',[])),r.get('paper_discrepancy'),r.get('start_sha256'),r['ref'].get('code'),r['native'].get('code'))
def positive(r):
    return (r['classification'] in POSITIVE and r.get('same_bytes') is True and r.get('ref_hash')==r.get('native_hash') and r.get('bytes',[None,None])[0]==r.get('bytes',[None,None])[1] and not r.get('paper_discrepancy') and r['ref'].get('code')==r['native'].get('code')==0 and not r['ref'].get('timeout') and not r['native'].get('timeout') and r['ref'].get('ready') and r['native'].get('ready') and len(set(r['ending']))==1)
def b14(r):
    return r['classification']=='tool-failure' and r['ref'].get('code')==r['native'].get('code')==2 and 'analysis as a live primitive operand' in r['ref'].get('stderr','') and 'analysis as a live primitive operand' in r['native'].get('stderr','')
def aggregate(builds,runs):
    # Latest duplicate only if the earlier immutable observation signature agrees; retain duplicate ledger.
    dup=[]; clashes=[]; records={}
    for r in runs:
        k=key(r)
        if k in records:
            dup.append(k)
            if signature(records[k])!=signature(r):clashes.append(k)
        records[k]=r
    bmap={x['n']:x for x in builds}
    rr=list(records.values())
    bynum=defaultdict(list)
    for x in rr:bynum[x['n']].append(x)
    meaningful=[x for x in rr if positive(x)]
    funded={n for n,rs in bynum.items() if all(any(x['v']=='funded' and x['o']==o and positive(x) for x in rs) for o in ('ordinary','linked-exact'))}
    full={n for n,rs in bynum.items() if len(rs)==(4 if n<6000 else 2)}
    all_exact={n for n in full if all(positive(x) for x in bynum[n])}
    forms=Counter();form_distinct=Counter();pairs=Counter();pair_total=Counter();funded_pairs=Counter();target=Counter();funded_target=Counter();families=Counter()
    written_sites=Counter()
    for n,b in bmap.items():
        if b['stage']!='built':continue
        forms.update(b['forms']);form_distinct.update(b['forms'].keys())
        pairs.update(b['pairs'].keys());pair_total.update(b['pairs']);families[b.get('family','?')]+=1
        written_sites[sum(b['forms'].values())]+=1
        if b.get('target'):target['>'.join(b['target'])]+=1
        if n in funded:
            funded_pairs.update(b['pairs'].keys())
            if b.get('target'):funded_target['>'.join(b['target'])]+=1
    expected_b14=[r for r in rr if b14(r)]
    unexpected_tool=[r for r in rr if r['classification']=='tool-failure' and not b14(r)]
    wrong=[r for r in rr if r['classification'] in POSITIVE and not positive(r)]
    unresolved=[r for r in rr if not positive(r) and not b14(r) and r['classification'] not in ('stream-cap','stated-depth-limit')]
    notable=[r for r in rr if r['n']>=6000]
    def brief(r): return {'n':r['n'],'variant':r['v'],'observer':r['o'],'classification':r['classification'],'ending':r.get('ending'),'bytes':r.get('bytes'),'ref_code':r['ref'].get('code'),'native_code':r['native'].get('code'),'same_bytes':r.get('same_bytes'),'paper_status':r.get('paper_status'),'paper_paid':r.get('paper_paid'),'start_sha256':r.get('start_sha256'),'ref_hash':r.get('ref_hash'),'native_hash':r.get('native_hash')}
    result={
      'raw_build_rows':len(builds),'distinct_build_numbers':len(bmap),'build_stages':counts(Counter(x['stage'] for x in bmap.values())),
      'raw_run_rows':len(runs),'unique_observations':len(rr),'duplicate_observations':len(dup),'duplicate_signature_conflicts':clashes,
      'programs_with_any_run':len(bynum),'programs_full_expected_observations':len(full),'programs_all_expected_observations_exact':len(all_exact),
      'ordinary_panel_numbers_seen':len([n for n in bmap if n<6000]),'ordinary_panel_max_number':max((n for n in bmap if n<6000),default=-1),
      'run_classes':counts(Counter(r['classification'] for r in rr)),'exact_positive_by_class':counts(Counter(r['classification'] for r in meaningful)),
      'both_ending_raw':counts(Counter('/'.join(map(str,r.get('ending',[]))) for r in rr)),
      'exit_pairs':counts(Counter(f"{r['ref'].get('code')}/{r['native'].get('code')}" for r in rr)),
      'exact_by_variant':counts(Counter(r['v'] for r in meaningful)),'all_by_variant':counts(Counter(r['v'] for r in rr)),
      'exact_by_observer':counts(Counter(r['o'] for r in meaningful)),'paper_discrepancies':sum(bool(r.get('paper_discrepancy')) for r in rr),
      'positive_byte_check_not_satisfied':[brief(r) for r in wrong],
      'expected_B14_observations':len(expected_b14),'expected_B14_programs':len({r['n'] for r in expected_b14}),
      'expected_B14_targets':counts(Counter('>'.join(bmap[r['n']].get('target') or ['not-target']) for r in expected_b14)),
      'unexpected_tool_failure_count':len(unexpected_tool),'unresolved_count':len(unresolved),'unresolved':[brief(r) for r in unresolved],
      'forms_written_occurrences':counts(forms),'forms_distinct_built_programs':counts(form_distinct),'written_site_histogram':counts(written_sites),'family_built':counts(families),
      'pairs_written_unique_programs':counts(pairs),'pairs_written_total_edges':counts(pair_total),'pairs_funded_comparable_unique_programs':counts(funded_pairs),
      'target_unique_programs':counts(target),'target_funded_comparable_unique_programs':counts(funded_target),
      'target_types_at_least_50':sum(v>=50 for v in target.values()),'target_funded_types_at_least_50':sum(v>=50 for v in funded_target.values()),
      'written_pairs_at_least_50':sum(v>=50 for v in pairs.values()),'funded_comparable_pairs_at_least_50':sum(v>=50 for v in funded_pairs.values()),
      'funded_both_observers_exact_programs':len(funded),
      'reported_total_build_row_seconds':round(sum(x.get('seconds',0) for x in builds),6),
      'reported_total_ref_native_seconds':round(sum(x['ref'].get('seconds',0)+x['native'].get('seconds',0) for x in rr),6),
      'reported_total_wait_seconds':round(sum(x.get('wait_seconds',0) for x in builds+rr),6),
      'max_reported_child_RSS_KiB_cumulative':max((max(x['ref'].get('max_rss_KiB_cumulative',0),x['native'].get('max_rss_KiB_cumulative',0)) for x in rr),default=0),
      'max_stream_bytes':max((max(x.get('bytes',[0])) for x in rr),default=0),
      'large_loop_and_depth_rows':[brief(r) for r in notable],
    }
    return result
def main():
    p=argparse.ArgumentParser();p.add_argument('work',type=pathlib.Path);p.add_argument('--out',type=pathlib.Path);a=p.parse_args()
    raw={};builds={};runs={}
    for name in (*NORMAL,LARGE):
        b,builds[name]=read_lines(a.work/name/'builds.jsonl');raw[name+'/builds.jsonl']=b
        r,runs[name]=read_lines(a.work/name/'runs.jsonl');raw[name+'/runs.jsonl']=r
        if (a.work/name/'batches.jsonl').exists(): raw[name+'/batches.jsonl']=read_lines(a.work/name/'batches.jsonl')[0]
    for n in ('main.log','normal-batch.log','large.log'):
        p=a.work/n
        if p.exists():
            b=p.read_bytes();raw[n]=b[:b.rfind(b'\n')+1]
    summary={'normal_32MiB':aggregate(sum((builds[n] for n in NORMAL),[]),sum((runs[n] for n in NORMAL),[])),'large_128MiB_separate':aggregate(builds[LARGE],runs[LARGE])}
    if a.out:
        out=a.out;out.mkdir(exist_ok=True)
        (out/'SUMMARY.json').write_text(json.dumps(summary,indent=2)+'\n')
        logdir=out/'normal-log-archive';logdir.mkdir(exist_ok=True)
        index=[]
        for n,b in sorted(raw.items()):
            # Do not publish computer-specific paths in ordinary logs.
            indicators=(b'C:\\Users\\',b'C:/Users/',b'/workspace/',b'/home/agent/',b'/tmp/')
            if any(x in b for x in indicators):
                index.append({'path':n,'bytes':len(b),'sha256':sha(b),'archive':'WITHHELD PATH-BEARING RAW LOG'})
                continue
            data=base64.b64encode(gzip.compress(b,mtime=0))
            parts=[]
            for i,start in enumerate(range(0,len(data),200000)):
                chunk=data[start:start+200000]+b'\n'
                name=n.replace('/','--')+'--%04d.b64'%i
                (logdir/name).write_bytes(chunk)
                parts.append({'file':name,'bytes':len(chunk),'sha256':sha(chunk)})
            assert gzip.decompress(base64.b64decode(data))==b
            index.append({'path':n,'bytes':len(b),'sha256':sha(b),'format':'gzip then base64, concatenate chunks after stripping LF','parts':parts})
        (logdir/'INDEX.json').write_text(json.dumps(index,indent=2)+'\n')
    small={k:{x:v for x,v in s.items() if x in {'raw_run_rows','unique_observations','ordinary_panel_max_number','ordinary_panel_numbers_seen','run_classes','exact_positive_by_class','expected_B14_observations','expected_B14_programs','programs_full_expected_observations','programs_all_expected_observations_exact','unexpected_tool_failure_count','unresolved_count','paper_discrepancies','written_pairs_at_least_50','funded_comparable_pairs_at_least_50','duplicate_signature_conflicts','max_reported_child_RSS_KiB_cumulative','max_stream_bytes'}} for k,s in summary.items()}
    print(json.dumps(small,indent=2))
if __name__=='__main__':main()
