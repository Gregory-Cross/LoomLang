"""Finalize already-stopped ledger; run only after session exits. Write bindings last."""
import collections,datetime,hashlib,json,subprocess,sys
from pathlib import Path
p=Path(__file__).parent;card=p.parent
assert not (p/'OUTPUT_BINDINGS.json').exists(),'already sealed'
log=(card/'resume-budget.log').read_text()
assert any(x in log for x in ('PANEL COMPLETE','TOTAL BUDGET/HARD TIME CAP','TOTAL BUDGET REACHED','UNEXPECTED EXIT; hard stop'))
subprocess.run([sys.executable,'-B',str(p/'summarize.py')],check=True)
subprocess.run([sys.executable,'-B',str(p/'audit-ledger.py')],check=True)
a=json.loads((p/'AUDIT.json').read_text());rows=[json.loads(l) for l in (p/'RUNS.jsonl').open()]
counts=collections.Counter(r['kind'] for r in rows if r['comparison']=='match' and r['reference_status']==r['model_status']==r['expected'])
matched=a['matched_expected_complete'];unrecorded=a['unrecorded'];issues=len(a['issues'])
status='SEALED' if matched==a['frozen']==len(rows) and not issues else 'PARTIAL'
falseref=sum(r['kind']!='mutant' and r['expected']=='not-shown' and r['reference_status']=='prime' for r in rows)
falsemodel=sum(r['kind']!='mutant' and r['expected']=='not-shown' and r['model_status']=='prime' for r in rows)
nums={int(r['key'].split('-')[1]) for r in rows if r['kind'] in ('prime','composite') and r['comparison']=='match' and r['reference_status']==r['model_status']==r['expected']}
front=1
while front+1 in nums:front+=1
stop='45-minute total wall budget reached (including shared-lock deferrals)' if 'TOTAL BUDGET' in log else 'panel complete' if 'PANEL COMPLETE' in log else 'unexpected hard stop (see log)'
actual_ref=sum(r['reference'].get('size',0) for r in rows);actual_model=sum(r['model'].get('size',0) for r in rows)
summary=(p/'SUMMARY.md').read_text().replace('# Actual panel so far (final only once sealed)','# Actual panel — final evidence ledger')
(p/'SUMMARY.md').write_text(summary)
report=(p/'REPORT.md').read_text()
rest=report[report.index('\nSOURCE:'):]
j=rest.index('\nActual evaluator runs under');k=rest.index('\nRead SUMMARY.md',j)
rest=rest[:j]+f"""
Actual evaluator runs under 4 GiB per child, 30s ordinary/180s large, one heavy pair at a time, 90s bounded lock waits and 45-minute total wall budget from the pre-run freeze. The initial healthy 7 terminal projection smoke cannot certify exit status (pipeline did not capture evaluator exit independently) and is not counted. V1 first six complete pairs persisted then author interrupted own in-flight session to improve bounded lock retry and streaming parse; no unrecorded attempt is counted. Subsequent sessions deferred on shared lock, then resumed the frozen ORDER without repeating recorded starts. Last session retried 90s lock waits with 10s pacing. Stopping condition: {stop}. No unlogged partial stream promoted to an observation; at the time cap the first unrecorded start may be in-flight or waiting for slot, and is expressly without completed evidence. AUDIT.json rebinds each recorded start to frozen input and program bytes; NOT-RUN.tsv gives {unrecorded} remaining keys lacking a complete actual record. All actual stream SHA-256, lengths, record counts, terminal/price summaries retained; no raw stream retained or published. Actual reference hashed {actual_ref:,} bytes, second evaluator {actual_model:,} bytes. Summary and price predictions are separate evidence; compare them only against completed actual runs.
""" +rest[k:]
top=f"""# DOT-0529 — Edition 4 prime certificate — {status}
The theorem, complete E4 resolved program, Python producer, frozen 2,108-case corpus, 15 source faults and distinguishing inputs, division-price derivation, full conditional tariff model, example folder and independent reader are complete. Actual paired evidence: {matched}/{len(rows)} recorded cases have complete expected returns with matching full stream SHA-256 and byte lengths on the source-matched patched reference and 0521 second evaluator; {issues} audit issue(s). No affirmative unmutated negative assertion observed (reference {falseref}, second evaluator {falsemodel}). Priorities completed: {counts['wrong']}/60 wrong certificates, {counts['mutant']}/15 mutants and {counts['mutant-control']}/15 same-input controls, {counts['edge']}/9 edges, {counts['large']}/4 large primes, {counts['carmichael']}/7 Carmichael. Small actual coverage: {counts['prime']}/303 primes and {counts['composite']}/1695 composites; every n in 2..{front} tested with the expected full match, plus preregistered stratified width controls above that. {unrecorded} frozen starts have no completed actual evidence: NOT RUN / unrecorded (possible one interrupted in-flight on the cutoff). This limits the requested all-small-native panel; all 2108 were calculated by the unfuelled AST and tariff models, which are NOT native evidence. No production installation, compiled agreement, acceptance gate or arbitrary-grant claim.
"""
(p/'REPORT.md').write_text(top+rest)
handoff=(p/'HANDOFF.md').read_text().split('\nCheckpoint:')[0]
(p/'HANDOFF.md').write_text(handoff+f'\nFinal: {status}; {matched}/{len(rows)} recorded actual pairs matched expected and full-stream digests; {unrecorded} lack completed actual traces. All priority cases are separately visible in SUMMARY.md. Audit and NOT-RUN.tsv distinguish the remaining scope.\n')
with (p/'COMMANDS.md').open('a') as f:
 f.write('\nFinal resumed shell: bash q0529/delivery/resume-budget.sh (45-minute total cap from START.utc). Final audit: python -B q0529/delivery/audit-ledger.py; final report and binding: python -B q0529/delivery/seal-report.py after the run stops and logs are stable.\n')
(p/'logs').mkdir(exist_ok=True)
for name in ('panel.log','panel-v2.log','panel-v3.log','model-coverage.log','resume-budget.log'):
 (p/'logs'/name).write_bytes((card/name).read_bytes())
(p/'END.utc').write_text(datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ\n'))
files=[]
for x in sorted(p.rglob('*')):
 if x.is_file() and x.name!='OUTPUT_BINDINGS.json':
  assert '__pycache__' not in x.parts and x.suffix!='.pyc'
  b=x.read_bytes();files.append({'path':str(x.relative_to(p)),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()})
(p/'OUTPUT_BINDINGS.json').write_text(json.dumps({'files':files},indent=2)+'\n')
for x in files:
 b=(p/x['path']).read_bytes()
 assert len(b)==x['bytes'] and hashlib.sha256(b).hexdigest()==x['sha256']
print(status,matched,len(rows),unrecorded,'continuous_n_through',front,'bound_files',len(files))
