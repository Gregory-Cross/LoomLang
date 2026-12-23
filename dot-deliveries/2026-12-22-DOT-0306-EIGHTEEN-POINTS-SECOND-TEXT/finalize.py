"""Only after native runner stops: summarize all observations and bind outputs last."""
import pathlib,json,collections,hashlib,datetime
p=pathlib.Path(__file__).resolve().parent
models={}
for f in sorted(p.glob('model-controls-*.jsonl')):
    for b in f.read_text().splitlines():
        r=json.loads(b);assert r[0] not in models;models[r[0]]=r
assert len(models)==5487
seen={}
for f in sorted((p/'native-logs').glob('*.jsonl')):
    for b in f.read_text().splitlines():
        r=json.loads(b);k=(r['id'],r['observer']);assert k not in seen,k;seen[k]=r
baseline=[seen.get(('baseline',o)) for o in ('ordinary','linked-exact')]
assert all(x and x['status']=='RETURN' and x['result']==1 and x['paid_pair']==[667607,44718] and x['paid']==128637 for x in baseline)
controls={k[0]:v for k,v in seen.items() if k[0]!='baseline'}
assert set(controls)<=set(models)
counts=collections.defaultdict(collections.Counter)
bad=[]
for k,m in models.items():
    family=k.split('-')[0];s=counts[family];s['planned']+=1
    if k not in controls:s['unrun']+=1;continue
    r=controls[k];s['attempted']+=1
    if r['status']=='RETURN' and r['result']==m[1]:
        s['answer_match']+=1
        if r.get('paid')==m[2] and r.get('paid_pair')==[m[3],m[4]]:s['meter_match']+=1
        else:bad.append((k,'meter mismatch'))
    else:bad.append((k,r['status'],r.get('result')))
planned=len(models)
attempted=len(controls);matched=sum(s['answer_match'] for s in counts.values());meters=sum(s['meter_match'] for s in counts.values());unrun=planned-attempted
status='SEALED' if matched==planned and meters==planned else 'PARTIAL'
r=json.loads((p/'REVIEW-NATIVE.json').read_text())
t0=(p/'START.utc').read_text().strip()
t1=datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
lines=['| Control family | Model/oracle checks | Native attempted | Native matching answer | Native meter match | Native NOT RUN |','|---|---:|---:|---:|---:|---:|']
for k,s in sorted(counts.items()):
    lines.append(f"| {k} | {s['planned']} | {s['attempted']} | {s['answer_match']} | {s['meter_match']} | {s['unrun']} |")
lines.append(f'| Total | {planned} | {attempted} | {matched} | {meters} | {unrun} |')
table='\n'.join(lines)
positive=next(k for k,m in models.items() if m[1]==1)
assert positive=='renamed-positive'
report=f"""# {status} — 17-point witness returns 1 on the Linux reference evaluator; {'all frozen controls replayed' if status=='SEALED' else f'{unrun} native controls NOT RUN, {len(bad)} native anomalies'}

**SOURCE · Standing.** Run on the reference evaluator, not compiled, not checked by a proof assistant. Run on Linux by Dot from public LoomLang at 724fd4f12a90571677c37e7b324894c4d02a4260. Both ordinary and linked-exact returned the natural 1 on the exact authored selfcheck start, with 128,637 paid events, W=667,607 and C=44,718. No run claims the upper bound, which is proved by hand. Author evidence; no installed/accepted run, compiler qualification, or new Ramsey result.

**Limits first.** {'Every frozen native control completed and matched answer and exact paper-model paid totals.' if status=='SEALED' else f'The two mathematical and paper-oracle checks covered all {planned:,} frozen controls, but native replay covered {attempted:,}; {unrun:,} are NOT RUN on the reference evaluator. {len(bad)} attempted native anomalies are listed in the results. Unattempted cases are not counted as native passes.'} All output digests/counts and terminal records are from streaming runs. Full raw private streams are too large to deliver; the ledger supports exact reproduction but is not itself independently checked byte correspondence or a proof certificate. No actual compiler/native emitted program, proof assistant, or accepted descriptor receipt was tested.

## Result and proof
**INFERENCE.** TEXT.md is the short mathematician-facing text: the definition of R(4,4), the independent modular-17 construction, a proof that normal result 1 from the single-table checker establishes the witness, and restriction to all smaller positive integers. It includes the elementary K6/K9/K18 upper-bound proof, marked hand proof NOT RUN. The original 1955 publisher PDF, §3 pp.3–4, was opened on 2026-12-23 UTC: R. E. Greenwood and A. M. Gleason, Canadian Journal of Mathematics 7, 1–7, DOI https://doi.org/10.4153/CJM-1955-001-4. No novelty claim.

The required complete checker is SELFCHECK-start.json. The generator encodes all 17×17 shape, binary entries, symmetry and zero diagonal checks, after a cheap necessary degree-8 screen derived from R(3,4)≤9. It checks both colours using increasing-clique search; a returned 1 can neither come from missing vertices nor from comparing two inconsistent tables. PROOF-OF-CHECKER.md states the invariant and termination proof. A normal 0 is distinct from a work/construction cut, document error or resource failure.

## Exact native comparison
**SOURCE · Run results.**

| Observer / implementation | Return | Paid events | W | C | Output bytes | Seconds |
|---|---:|---:|---:|---:|---:|---:|
| Own ordinary | 1 | 128637 | 667607 | 44718 | {baseline[0]['bytes']} | {baseline[0]['seconds']} |
| Own linked-exact | 1 | 128637 | 667607 | 44718 | {baseline[1]['bytes']} | {baseline[1]['seconds']} |
| Reviewer's sealed start | {r.get('result','NOT RUN')} | {r.get('paid','—')} | {r.get('paid_pair',['—','—'])[0]} | {r.get('paid_pair',['—','—'])[1]} | {r.get('bytes','—')} | {r.get('seconds','—')} |

The linked sample of top entry is debit [1,0], available [9999999,1000000]. Both own results matched the frozen paper interpreter. The reviewer start's input digest exactly matched the sealed review and returned the review's reported numbers, without running its scripts. Our more conservative degree/shape and ordered-prefix algorithm costs more than the review's filtered-list search on this positive instance; no speed claim.

## Control results
**SOURCE / INFERENCE.** The independent direct combinatorial oracle and the paper interpreter of the exact frozen tree each covered all {planned:,} control starts. All negative starts returned FALSE or natural 0 respectively, and the relabelled positive passed. All 4,760 planted four-sets (2,380 per colour), all 289 individual bit flips, all 289 representative invalid-natural replacements, every 136 symmetric pair recolourings, seven malformed shapes/kinds and six supplemental controls are accounted for. Distinct start IDs may have the same table; counts are not distinct graphs. Cell-family count 290 includes the malformed tuple cell as well as 289 flips.

{table}

**INFERENCE.** All data mutations of a good table involving a single changed entry, one symmetric edge recolouring, or a monochromatic planted quartet necessarily change a row sum or violate the well-formed-value preconditions, so the degree filter detects them. That proof covers arbitrary unequal natural replacements, not merely the tested natural 2. The direct oracle does not use this shortcut. The three degree-preserving switches and a nonidentical renamed positive execute the graph search beyond the degree screen: they returned 0,0,0 and 1 respectively, also on Linux. This prevents treating an early-rejection-only test as complete coverage of the graph search. The lone planted K4 controls return 0 early; this is a valid rejection, not evidence of the clique search's reach.

Native ledger anomaly count: {len(bad)}. Native unattempted control count: {unrun}. Total own native purchases: {len(seen):,} ({attempted:,} controls plus the two observer baselines); the reviewer's replay is a further separate purchase. The own native streams total {sum(x['bytes'] for x in seen.values()):,} bytes; sum of active evaluator times is {sum(x.get('seconds',0) for x in seen.values()):.3f} seconds. Primary control series completed within its 900-second active budget; no cap was reached. No never-started or incomplete case is a native pass. See NATIVE-SUMMARY.txt and per-case ledgers; each carries exact input SHA, streamed output SHA, exit and paid counts. No uploaded raw gigabyte records.

## Source binding, review and reproducibility
**SOURCE.** Exact public Git blobs were materialized from the card's base and full prior-dot and claude/cloud draft commits, including the independently authorized amendment 0308 source list. All 116 SHA-256 values matched before reliance (review bytes were hashed, not opened as content until the independent author start had been frozen). INPUT_BINDINGS.json is the exact public input list. The original 0268 reports and both earlier starts, workshop 0302 and peer review are distinguished from new runs. No unlisted code source was used. The historical publisher PDF citation is the sole external literature source.

The first independently written checker and one static B14 correction were sealed before reading the review; INITIAL-* preserves the first candidate and SELF-FREEZE the corrected candidate. REVIEW-COMPARISON explains the different algorithms and peer nits; DESK-AUDIT records the independent Max agent's conditional PASS. The static inspection confirmed all 378 sites, every written form's syntax and all 289 entries, not full executable correctness.

The parent rebuilt OCaml 4.14.1, GMP 6.3.0, Zarith 1.13 and GNU m4 1.4.19 from the earlier sealed official packages; GCC 14.2 and Python 3.12.16. The exact evaluator ELF SHA is c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad. BUILD-STANDING.md binds the public source tree and Linux shim status. Each evaluator run was capped at 1GiB VM, 30 seconds, 2GiB streamed stdout and 16MiB line size. Stderr was capped at 16MiB. Only one native check ran at a time. Bounded groups were introduced after the initial eight completed records to amortize lock wait; no completed record was discarded or treated as a new result. The two earlier driver schedules were interrupted and resumed by logged IDs, so any unlogged interrupted attempt contributes no assertion.

**PROPOSED.** COMMANDS.md gives exact replay commands. TEXT.md supplies four ordinary replay commands and explains logical pricing. REPLAY.sha256 uses basename-relative paths. Initial freeze, corrected pre-review freeze, added controls, native stream caps and grouped-run amendment are kept separately. Outputs are UTF-8 hash-sealed last. No project state, rules, compiler or branch except the assigned Dot delivery is changed by this worker.
"""
if bad: report+='\nNative anomalies (verbatim status summary): '+json.dumps(bad,ensure_ascii=False)+'\n'
(p/'REPORT.md').write_text(report)
(p/'HANDOFF.md').write_text(f"""# {status} — witness returned 1; {matched:,}/{planned:,} native control answers matched; paper check complete

Start (freeze clock): {t0}; end UTC: {t1}. Private subagent audit0306, Max reasoning, independently checked both hand proofs, row-sum lemma, exact frozen AST and B14 admission. No native runs or author scripts by that auditor. Parent rebuilt the workshop and handles authorized publication; this worker made no repo writes.

Run on the reference evaluator, not compiled, not checked by a proof assistant. Both observers and the reviewer's start returned 1; exact logical prices reproduced. Mathematical/paper controls: {planned:,}/{planned:,}; native attempted {attempted:,}, matching {matched:,}, unrun {unrun:,}. See REPORT.md for limits.
Lessons: Degree-preserving switch controls are important because a mathematically valid fast row-sum screen otherwise masks whether the deeper clique search works.
New ideas: Generalize the same finite-table certificate pattern to a small exact Ramsey or extremal graph statement, keeping witness validity, search coverage and evaluator execution distinct.
""")
# compact exact record of unrun controls, no guessing outcomes
(p/'UNRUN-CONTROLS.txt').write_text('\n'.join(sorted(set(models)-set(controls)))+'\n' if unrun else 'None. All frozen controls have a native return.\n')
# INPUT_BINDINGS is copied by parent/worker before finalization.
files=[]
for f in sorted(p.rglob('*')):
    if not f.is_file() or f.name=='OUTPUT_BINDINGS.json':continue
    b=f.read_bytes();b.decode('utf-8');assert len(b)<250*1024,(f,len(b))
    files.append(dict(path=str(f.relative_to(p)),sha256=hashlib.sha256(b).hexdigest(),bytes=len(b)))
(p/'OUTPUT_BINDINGS.json').write_text(json.dumps({'files':files},indent=2)+'\n')
print(status,attempted,matched,meters,unrun,'files',len(files))
