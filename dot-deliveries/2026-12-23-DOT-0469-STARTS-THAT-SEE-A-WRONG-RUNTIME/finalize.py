import json,pathlib,hashlib,gzip,base64,datetime,shutil,subprocess
D=pathlib.Path(__file__).resolve().parent;Q=D.parent;I=Q/'inputs'
sha=lambda b:hashlib.sha256(b).hexdigest()
subprocess.run(['python','-B',str(D/'summarize.py')],check=True)
c=json.loads((D/'COUNTS.json').read_text());f=json.loads((D/'FAULTS.json').read_text());p=json.loads((D/'STORED.json').read_text())
b=[json.loads(x) for x in (D/'BASELINE.jsonl').read_text().splitlines()] if (D/'BASELINE.jsonl').exists() else []
m=[json.loads(x) for pre in ('','TARGET-') for p in [D/(pre+'MATRIX.jsonl')] if p.exists() for x in p.read_text().splitlines()]
by={(r['fault'],r['start'],r.get('observer')):r.get('test_result','NOT RUN') for r in m}
pred=[('R012','S14','YES'),('R012','S05','NO'),('R039','S15','YES conditional'),('R029','S22','YES'),('R029','S23','NO'),('R043','S19','YES'),('R043','S23','NO'),('R049','S16','YES')]
with (D/'READER-COMPARISON.tsv').open('w') as out:
 print('fault\tstart\tprediction\tordinary\tlinked-exact',file=out)
 for a,z,t in pred:print(a,z,t,by.get((a,z,'ordinary'),'NOT RUN'),by.get((a,z,'linked-exact'),'NOT RUN'),sep='\t',file=out)
s=f"""# PARTIAL — actual record-runtime fault coverage on a bounded E3 panel

**Verdict first.** SOURCE: 81 single-site logical numerical/phase evidence mutations frozen, 30 old stored starts, five separately frozen hand controls and two targeted starts, frozen after the primary results. {c['eligible']} actual complete exact healthy native/reference observer pairs eligible, {c['attempted_cells']} actual mutant cells; {len(c['completed_faults'])} faults have a completed two-observer matrix on the eligible panel. {len(c['visible'])} faults detected by a complete differing stream: {c['status']}. All derived counts refer only to executed pairs. NOT RUN: other stored starts, semantic control-flow/arithmetic runtime faults, comprehensive runtime-helper coverage, global visibility/minimality, installation. This is an evidence-writer subproblem, not a complete fault catalogue or qualification.

SOURCE: 618 SHA-bound public files at listed pins, rechecked by freeze.py and run.py. Inputs only from the card bindings. Linux OCaml and GCC native builds use bound Compat and windows/io shim; command logs, exact emitted source convention, full stdout SHA/byte/line comparisons, ready/exit/timeout status. No raw private-event/access streams saved to public delivery. The generated C source itself is unchanged; only one record printer site changes in each mutant. This does not test incorrect memory ownership or memory faults. 4GiB AS, 8s per run, 45s compile; one heavy build/mutant matrix at a time under shared lock. Primary mutation phase limited to 220s wall from first mutant (lock waits included), finishes an acquired mutation before checking budget. R0 and R1 waits interrupted before actual results, to fix a logging keyword collision and add the pre-outcome controls. Frozen input choices unchanged otherwise. Targeted supplement separately frozen, 90s mutation wall, no changes to the primary.

## Measured coverage
Old-only/old-visible count {len(c['old_visible'])}; new corpus sees {len(c['new_visible'])}; additional new-only {len(c['new_only'])}: {', '.join(c['new_only']) or 'none'}.
Targeted controls add: {c['targeted_only']}. Not yet seen: {', '.join(c['unseen'])}. Includes unrun and no-hit; not universal invisibility. Completed faults: {', '.join(c['completed_faults'])}.
Actual complete changed output observers: only ordinary {c['only_ordinary']}; only linked-exact {c['only_linked']}. These are whole-stream differences, not solely projected observations. See COVERAGE.tsv and log status. Baseline exclusions retained in BASELINE.jsonl; no attempted mutant outcome asserted where baseline was not independently exact.

## Smallest measured cover
INFERENCE: dominance-pruned exact branch and bound, completed search {c['optimal_within_measured']}, {c['search_nodes']} search nodes, over only detected faults, not all logical bugs. {len(c['cover'])} purchases: {c['cover']}. Sum of observed healthy native runtime seconds {c['good_run_seconds']:.6f} (non-isolated; build not included). Minimality relative to this finite tested purchase set if search completed, otherwise upper bound. New-start selection was a priori, so not globally smallest, and any not-run fault remains unknown. Five pre-outcome hand controls include three host-stop phases, wrong-kind and entry shortage, defined in NEW.json with exact source bytes.
 
## Independent predictions
See independent frozen reader and READER-COMPARISON.tsv; a YES prediction is tested only on a completed eligible cell. Before claiming any match, inspect both statuses; unrun observations are explicitly NOT RUN.

## Runtime boundary and remaining work
HELPERS.md enumerates exposed helpers and scope; more semantic mutants are required before one could generalize from narrow evidence coverage. Static unreachability of the check-reader-only phase in E3 is argued separately, not a tested mutant. For an integration gate, fail on missing or incomplete records, don't conflate absence of a differing output with correctness; keep the runtime source pinned separately from image checker. The next panel should extend to arithmetic value/price and rule selection while retaining logical-only constraints; test all 200 enumerated starts or explicitly state a subset.
"""
(D/'REPORT.md').write_text(s)
(D/'COMMANDS.md').write_text('python -B delivery/freeze.py; python -B delivery/run.py (under resource and shared lock in script); python -B delivery/summarize.py; python -B delivery/finalize.py. GCC -std=gnu11 -O1 -DA1_DEVELOPMENT=0 -I../shim; regular OCaml reference with 18 verified pins. Exact invocation per command in run.py. Timing is shared-machine bounded author evidence.\n')
(D/'HANDOFF.md').write_text('PARTIAL: bounded evidence-printer mutant campaign; no installation or accepted run.\nLessons: ordinary stream carries many private evidence fields even when public projection cannot distinguish them.\nNew ideas: minimize coverage separately on public projection and exact evidence; include late runtime branch controls as a distinct panel.\nAgent: private card worker and independent reader.\nStart: '+(D/'START.utc').read_text().strip()+'\nEnd: '+datetime.datetime.now(datetime.timezone.utc).isoformat()+'\n')
# Archive matrix only with exact inverse and privacy checks, preserve duplicate raw privately under own work.
p=D/'MATRIX.jsonl'
if p.exists():
 raw=p.read_bytes();z=gzip.compress(raw,mtime=0);enc=base64.b64encode(z);parts=[]
 for i in range(0,len(enc),60000):
  k=D/f'MATRIX.gz.b64.{i//60000:03}';v=enc[i:i+60000];k.write_bytes(v);parts.append(dict(path=k.name,bytes=len(v),sha256=sha(v)))
 assert gzip.decompress(base64.b64decode(b''.join((D/x['path']).read_bytes() for x in parts)))==raw
 (D/'MATRIX-ARCHIVE.json').write_text(json.dumps(dict(path='MATRIX.jsonl',bytes=len(raw),sha256=sha(raw),gzip_sha256=sha(z),parts=parts),indent=1)+'\n')
 shutil.move(p,Q/'work/MATRIX-original.jsonl')
(D/'INPUT_BINDINGS.json').write_bytes((Q/'public-inputs.json').read_bytes())
(D/'END.utc').write_text(datetime.datetime.now(datetime.timezone.utc).isoformat()+'\n')
files=[]
for x in sorted(D.rglob('*')):
 if x.is_file() and x.name!='OUTPUT_BINDINGS.json':
  v=x.read_bytes(); files.append(dict(path=x.relative_to(D).as_posix(),bytes=len(v),sha256=sha(v)))
(D/'OUTPUT_BINDINGS.json').write_text(json.dumps(dict(files=files),indent=1)+'\n')
