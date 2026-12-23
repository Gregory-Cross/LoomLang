"""Generate final evidence summary from observed completed records; never invent missing rows.
Do not run until all intended executable jobs have ended (or explicitly stopped)."""
import pathlib,json,hashlib,datetime,collections,subprocess,sys
P=pathlib.Path(__file__).resolve().parent;R=P.parent
sha=lambda b:hashlib.sha256(b).hexdigest()
def load(p):return list(map(json.loads,p.open()))if p.exists()else []
rows=load(P/'RUNS.jsonl');big=load(P/'LARGER-RUNS.jsonl')
by={x['key']:x for x in rows}
I=R/'inputs/dot-deliveries';A=next(I.glob('*0423*'));B=next(I.glob('*0419*'))
keysA=[f'0423-{n}-{k}'for n in ('petersen','square','sylvester','hoffman')for k in ['full']+[f'wrong{i}'for i in range(10)]]+['0423-petersen-switch-full','0423-hoffman-switch-full']
keysB=['0419-'+x['key']for x in json.loads((B/'CERTIFICATES.json').read_bytes())]+['0419-'+x['key']for x in load(B/'HAND-CONTROLS.jsonl')+load(B/'UPPER-MODEL.jsonl')]
keys=keysA+keysB
assert len(keys)==len(set(keys))==104
missing=[k for k in keys if k not in by]
other=[x for x in rows if x['status']!='MATCH']
largekeys=['larger-sylvester64','larger-square41','larger-S6-481','larger-W4col5-354']
missing_large=[k for k in largekeys if k not in {x['key']for x in big}]
frozen_larger={x['key']for x in load(P/'LARGER-FREEZE.jsonl')}
prefixes={x['key']:x for x in load(P/'PREFIX-CHECKPOINTS.jsonl')}
larger_stops={x['key']:x for x in load(P/'LARGER-MODEL-STOP.jsonl')}
missing_not_launched=[k for k in missing_large if k not in frozen_larger]
missing_started=[k for k in missing_large if k in frozen_larger]
status='PARTIAL' # global largest/hour extremum not determined, Moore larger unavailable
def srow(x):
 return f"|{x['key']}|{x['status']}|{x.get('result','—')}|{x.get('W','—')}/{x.get('C','—')}/{x.get('E','—')}|{x['record_bytes']:,}|{x['elapsed_s']:.3f}|{x['peak_rss_kib']}|"
full=[x for x in rows if x['key'] in ['0423-petersen-full','0423-square-full','0423-sylvester-full','0423-hoffman-full','0419-S1-valid','0419-S2-valid','0419-S3-valid','0419-S4-valid','0419-S5-valid','0419-W3-valid','0419-W4-valid','0419-W5-valid','0419-S3-upper','0419-W3-upper']]
lines=[f'# {status} — whole historical cap rescues on current Linux evaluator',
 f'SOURCE: {sum(x["status"]=="MATCH"for x in rows)}/{len(keys)} named prior whole runs complete and agree with the exact bound paid-price model; {len(other)} attempted nonmatches/incomplete, {len(missing)} not launched. Larger: {sum(x["status"]=="MATCH"for x in big)}/{len(largekeys)} predeclared candidates complete. The absolute largest within an hour is NOT ESTABLISHED; fixed Moore degree/diameter parameters cannot grow, and no new solver research. No Windows or accepted installation, no general evaluator correctness, no novelty. No output-size cap on these runs. Ten wrong whole certificates per 0423 family and all 0419 wrong whole lower/upper cases are included in the exact expected list; limits below.',
 '\n## Inputs and build',
 'SOURCE: coordinator staged 438 exact public immutable files from base f2d9b0480f0deb57398248f51657434c8d57fa4d and exact 0302/0423/0419/0413 OUTPUT_BINDINGS commits. Before use independently rehashed all 438 bytes and lengths; no other Loom sources. stage.py imported the exact reviewed bound reference/ocaml/run.py regular staging function, verified original source locks and all 18 staged regular source hashes (STAGED.json). Built native Linux OCaml 4.14.1/GCC 14.2.0 under shared lock, 4GiB address cap, using bound 0413 two-function compatibility shim (compat.ml). Current regular native SHA d5311621ce357ab00906952e09e0c74a45af2f622b37c701302774ba687881f9, identical to 0413 current build; Windows image not built. No source changes for primary build; profile separate. RECOVERY.md records first infrastructure disconnect during S5 before any result; prior 29 exact matches preserved, resumed missing and never repeated a completed case.',
 'SOURCE: freeze files before corresponding runs; 4GiB parent/child RLIMIT_AS, per-run wall deadline3600s, one native run/build shared slot. Output drained line by line, SHA-256/bytes/LF lines and event-line count accumulated without storing full stream; only first/last100 lines retained compressed in sample archive. Expected results from bound 0423 MODEL and 0419 LOWER/UPPER models; generated starts checked against prior generous-grant document SHA before run, 0423 run uses exact predicted W/C as previous actual runs, 0419 same old grants. Match checks terminal projection identity, final paid W/C/E and event-line count; no all-record semantic decoder or cryptographic authentication. Tools record child CPU user/sys and per-child peak RSS; physical elapsed excludes waiting lock; consumer CPU measurement includes some setup and hashing. No output cap or disk-proportional raw record.',
 '\n## Whole positive prior objects (actual)',
 '|Key|Status|Answer|W/C/E|Record bytes|Seconds|Peak RSS KiB|','|---|---|---|---|---:|---:|---:|',*map(srow,full),
 f'\nSOURCE: total observed record bytes for {len(rows)} prior attempts: {sum(x["record_bytes"]for x in rows):,}. Table.md and CORRECTED-0423/CORRECTED-0419 give every observed run and exact per-run prices. All large streams hashed; samples retain exact first/last100. The prior 64MiB cap no longer used; no chunk composition is substituted for a whole run.',
 '\n## Exact missing/incomplete',
 'Missing prior cases: '+(', '.join(missing)if missing else 'none.'),
 'Attempted prior nonmatch/incomplete: '+('; '.join(f'{x["key"]}: {x["status"]}, exit {x["exit"]}, reason {x.get("reason")}, stderr {x.get("stderr_head")}'for x in other)if other else 'none.'),
 '\n## Larger candidates',
 'SOURCE: LARGER-PROOFS.md gives construction and scope; LARGER-COMPACT-FREEZE.md shows two original flat lower graphs exceed SOURCE E3 §d 100,000 literal/offer walk limit by counting at least 173,520 and 108,414 literal roots. Flat native NOT RUN (static source analysis, not actual refusal); both compact alternatives remain single whole programs. Exact candidate predictions/data frozen in LARGER-FREEZE.jsonl before evaluator launch. Large independent M42 model validates 4 old price triples before use; 0419 exact model bound. If a huge flat graph exceeds input/admission bound, that is a finding, not licence to substitute smaller chunks.',
 '|Key|Status|Answer|W/C/E|Record bytes|Seconds|Peak RSS KiB|','|---|---|---|---|---:|---:|---:|',*map(srow,big),
 'Larger native not launched: '+(', '.join(missing_not_launched)if missing_not_launched else 'none.'),
 'Frozen/started without terminal record: '+('; '.join(k+': last retained prefix checkpoint '+str(prefixes.get(k,'none'))for k in missing_started)if missing_started else 'none.'),
 'Model/generation stop: '+('; '.join(k+': '+str(v)for k,v in larger_stops.items())if larger_stops else 'none.'),
 f'SOURCE: larger attempted stream total {sum(x["record_bytes"]for x in big):,} bytes; full completed larger set max RSS {max((x["peak_rss_kib"] or 0 for x in big),default=0):,} KiB. Full old mandatory streams plus these larger attempts total {sum(x["record_bytes"]for x in rows+big):,} bytes hashed without storing their entirety.',
 'INFERENCE: largest attempted completed candidate in each family is a finite operational lower bound, not globally largest size that can finish within one hour. Fixed Moore graphs cannot increase n at fixed degree and diameter. No new degree57 construction attempted. An hour limit that did not bind is not a proof of scaling. For future growth the fixed flat source root-walk bound defeats unrolled colour graphs before runtime, while compact traversal removes that particular obstruction at the cost of more reached paid events and bytes. The prior flat S5/W5 runs took much longer per emitted byte than some matrix runs; admission and huge resolved source are plausible additional costs, not isolated timing evidence.']
if (P/'PROFILE-RUN.json').exists():
 x=json.loads((P/'PROFILE-RUN.json').read_bytes());lines += ['\n## Where time goes (small sample)',
 f'SOURCE: separate instrumented Linux build changed only timing wrappers in staged nat.ml and program.ml. Exact raw stream match = {x["same_raw"]}; primary uninstrumented run remains authority. Instrumentation stderr counts/CPU seconds (Sys.time):', '    '+x['stderr_head'].strip().replace('\n','\n    '),
 f'Profile elapsed {x["elapsed_s"]:.3f}s, child user {x["child_user_s"]}s/sys {x["child_sys_s"]}s; consumer CPU including streaming {x["consumer_cpu_s"]}s; uninstrumented Petersen child user {by["0423-petersen-full"]["child_user_s"]}s/sys {by["0423-petersen-full"]["child_sys_s"]}s. Nat categories compare/add/sub_trunc overlap (sub invokes compare; serialization may invoke natural routines), name rendering/counter only, serialize and deliver/output+flush, not complete arithmetic/name ownership/record assembly/GC breakdown. Sys.time measures CPU, not blocked wall, and timer calls perturb durations. No subtraction of overlapping measurements or exact exclusive allocation.']
else:lines += ['\n## Timing sample', 'SOURCE child user/system/consumer CPU in every run. Instrumented profile NOT RUN to completion; no separate arithmetic/name/writing timing claimed.']
lines += ['\n## Independent review and limitations','SOURCE REVIEW.md independently checks 77 displayed paid ordinals14,161–14,237 and 22 structural lines, total last debit663W/44C, exact ending balances0/0 and ordinary result1. It cannot authenticate earlier14,160 events, program/input binding or mathematics from suffix alone. We accept that limit and do not elevate local ledger agreement to a whole proof. See first/last exact samples in SAMPLE-ARCHIVE, audit script/log. Primary live run digests and exact known start bytes bind capture, but no exhaustive independent record semantic proof.','\nINFERENCE: long streaming captures remove the artificial output-storage bottleneck, while record serialization and runtime overhead remain expensive. A small document can produce gigabytes of private evidence. The finite full-run results overturn the prior cap-only UNKNOWN outcomes only where the current actual matches; all incompletes above retained.']
(P/'REPORT.md').write_text('\n'.join(lines)+'\n')
for number,ks in [('0423',keysA),('0419',keysB)]:
 q=P/('CORRECTED-'+number);q.mkdir(exist_ok=True)
 rr=[by[k]for k in ks if k in by]
 (q/'REPORT.md').write_text(f'# {number} corrected replay status\nSOURCE: {sum(x["status"]=="MATCH"for x in rr)}/{len(ks)} named whole current evaluator replays complete with exact prior model price/answer. No chunk substituted for whole.\n'+
 'Missing: '+(', '.join(k for k in ks if k not in by)or 'none')+'\nNonmatch: '+('; '.join(x['key']+': '+x['status']for x in rr if x['status']!='MATCH')or 'none')+'\nOriginal mathematical theorem scopes and proof obligations unchanged. Current Linux evidence only, not installed or accepted. See parent REPORT.md and table, source hashes and raw samples.\n')
