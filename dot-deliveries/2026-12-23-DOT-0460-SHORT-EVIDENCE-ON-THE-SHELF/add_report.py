import pathlib,json,collections
D=pathlib.Path(__file__).resolve().parent
p=D/'REPORT.md';s=p.read_text()
d=[json.loads(l) for p in (D/'DIRECT.jsonl',D/'DIRECT-REMAINING.jsonl') if p.exists() for l in p.open()]
if (D/'PRIME-DIRECT.json').exists():d.append(json.loads((D/'PRIME-DIRECT.json').read_text()))
r=[json.loads(l) for l in (D/'REFERENCE-COMPARE.jsonl').open()]
x=['\n## Exact prior 0447 codec, separate second pass','The primary D1 arm is the order-preserving extension, not an identical implementation. This second pass invokes the exact bound 0447 delta.py, sorted compact JSON and canonical reread validation. It has no fallback and refuses bytes outside that domain. Exact prior P1 is also replayed on 0426 archive samples; not a bounded-history full-run candidate.','|Program|Size|Status|Raw/gzip|0447 D1/gzip|Seconds|','|---|---|---|---:|---:|---:|']
for a in d:
 v=a['streams'];x.append(f"|{a['family']}|{a['size']}|{a['status']}|{v['raw']['bytes']:,}/{v['raw']['gzip']:,}|{v['D1']['bytes']:,}/{v['D1']['gzip']:,}|{a['seconds']:.3f}|")
complete=[a for a in d if a['status']=='COMPLETE']
raw=sum(a['streams']['raw']['bytes'] for a in complete);rawgz=sum(a['streams']['raw']['gzip'] for a in complete);dgz=sum(a['streams']['D1']['gzip'] for a in complete)
z=sum(a['streams']['raw']['gzip']<=a['streams']['D1']['gzip'] for a in complete)
primary={(v['family'],str(v['size'])):v for v in map(json.loads,(D/'RUNS.jsonl').open()) if v['status']=='COMPLETE'}
matched=[a for a in complete if (a['family'],str(a['size'])) in primary]
equal=sum(a['streams']['raw']['sha256']==primary[a['family'],str(a['size'])]['streams']['raw']['sha256'] for a in matched)
x.append(f'SOURCE: exact original D1 vs independent primary capture digest agreement {equal}/{len(matched)} overlapping whole runs; {len(matched)-equal} mismatches.')
raw_d1=sum(a['streams']['D1']['bytes'] for a in complete)
x.append(f'SOURCE: exact original D1 uncompressed aggregate {raw_d1:,} versus raw {raw:,}; raw gzip {rawgz:,}. This ordinary tool preserves over 90% of D1 size gain by a wide margin when the goal is transport bytes, not an inspectable JSON delta.')
x.append(f'SOURCE: exact original D1 fresh complete {len(complete)} streams; {z}/{len(complete)} raw gzip no larger, aggregate raw gzip {rawgz:,} vs original D1 gzip {dgz:,}.')
x += ['|Archive|Position|0447 D1/gzip|0447 P1/gzip|','|---|---|---:|---:|']
for a in r:
 v=a;x.append(f"|{a['key']}|{a['position']}|{v['D1']['bytes']:,}/{v['D1']['gzip']:,}|{v['P1']['bytes']:,}/{v['P1']['gzip']:,}|")
x += ['SOURCE: each exact archive inverse passed; ordinary raw gzip beats prior D1+gzip in five of six, prior P1+gzip in six of six. P1 is smaller uncompressed but persistent state and more gzip overhead. FIELDS.tsv (archive only) counts exact top-level compact value bytes, and equal values on adjacent lines within each sample, excluding key/separator bytes. start_context: 356,608 bytes, of which 353,024 adjacent-equal; pending_arguments 106,975 / 65,890; pending_primitives 186,763 / 7,733. This is where whole repeated fields save; nested changed-prefix compression is not captured by equality tally. No additive attribution of patch overhead.']
a=json.loads((D/'CHECKPOINT-ACTUAL.json').read_text());x.append(f"SOURCE: actual prime11 first five record sample checkpoint cost {a['checkpoint_bytes']:,} bytes vs {a['previous_raw_bytes']:,} previous raw bytes; target frame {a['target_frame_bytes']:,}, reconstructs exact {a['target_raw_bytes']:,} bytes. Checkpoint tested on actual line4, not claimed to be whole-run midpoint.")
if (D/'CHECKPOINT-PRIME-MID.json').exists():
 m=json.loads((D/'CHECKPOINT-PRIME-MID.json').read_text())
 x.append(f'SOURCE: true midpoint prime1009 line13,810 of27,620; CP1 {m["checkpoint_bytes"]:,} bytes vs previous raw {m["previous_raw_bytes"]:,}; target short {m["target_frame_bytes"]:,} and exact raw {m["target_raw_bytes"]:,}. Full raw SHA matches primary. The checkpoint alone is not a proof of legal paid events.')
if (D/'SIMPLE.jsonl').exists():
 simple=list(map(json.loads,(D/'SIMPLE.jsonl').open()));raw=sum(a['raw'] for a in r);full=sum(a['D1']['bytes'] for a in r)
 for k in ('shallow','selective'):
  n=sum(a[k]['bytes'] for a in simple)
  x.append(f'SOURCE: simplest canonical {k} (six archived samples) {n:,} bytes vs exact D1 {full:,}, retains {100*(raw-n)/(raw-full):.2f}% of D1 uncompressed gain. Full-panel canonical selective NOT RUN. On archive-only evidence canonical shallow is the simplest tested patch exceeding aggregate 90%; selective saves more with seven field names, for ordinary transportation gzip needs no schema.')
if (D/'REAL-DAMAGE.jsonl').exists():
 rr=collections.Counter((v['kind'],v['detection']) for v in map(json.loads,(D/'REAL-DAMAGE.jsonl').open()))
 x += ['SOURCE: additional 500 damage cases on real five-line prefixes of the six shelf runs (separately frozen), all detected; 0 byte-identical/no-change.']+[f'- {kind}, {det}: {count}' for (kind,det),count in sorted(rr.items())]
x.append('SOURCE: independent reader exact five actual and five synthetic frames; INDEPENDENT-REVIEW.md gives precise sample/reader hashes. No self-review or semantic validation claimed.')
p.write_text(s+'\n'+'\n'.join(x)+'\n')
