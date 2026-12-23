import pathlib,json,hashlib,glob,base64,gzip,collections,datetime,tarfile,io
q=pathlib.Path('q0436');p=q/'delivery';d=pathlib.Path(glob.glob(str(q/'inputs/dot-deliveries/*0435*'))[0])
rows=[json.loads(l) for l in (p/'CERTS.jsonl').open()]
m={x['name']:x for x in rows}
expect={x['name']:x for f in ('RESULTS.jsonl','SUPPLEMENT.jsonl') for x in map(json.loads,(d/f).open()) if x['profile']=='a4-pair'}
assert len(expect)==24
ok=sum(x['match'] for x in rows); bad=[x for x in rows if not x['match']];missing=set(expect)-set(m)
stable=[x for x in rows if x['match']]; mx=max(stable,key=lambda x:x['bytes'])
raws=sum(x['bytes'] for x in stable)
sumtime=sum(x['seconds'] for x in stable)
cpu=sum(x['user_cpu']+x['sys_cpu'] for x in stable)
table=['# Native E4 evaluator certificate trial','All rows SOURCE actual observation, except NOT RUN. W/C/E exact paid total; time is seconds including output; RSS KiB per child; raw bytes include complete or incomplete prefix.','| Name | Status | Result | W | C | E | Bytes | Wall s | Peak RSS KiB |','|---|---|---:|---:|---:|---:|---:|---:|---:|']
for name in expect:
 if name not in m:table.append(f'|{name}|NOT RUN|—|—|—|—|—|—|—|');continue
 x=m[name];s='MATCH' if x['match'] else ('TIME LIMIT, incomplete' if x['timeout'] else 'DIFFERENCE/INCOMPLETE')
 table.append(f"|{name}|{s}|{x['result']}|{x['W']}|{x['C']}|{x['E']}|{x['bytes']}|{x['seconds']:.3f}|{x['peak_rss_kib']}|")
 if not x['match']:table.append(f"|  Model | expectation |{x['model_result']}|{x['model_W']}|{x['model_C']}|{x['model_E']}|—|—|—|")
(p/'CERTIFICATE-TABLE.md').write_text('\n'.join(table)+'\n')
# Preserve exact samples: UTF-8 records and digest, compact tar chunks.
files=sorted((p/'samples').glob('*.jsonl'))
buf=io.BytesIO(); members=[]
with tarfile.open(fileobj=buf,mode='w') as tf:
 for f in files:
  b=f.read_bytes();rel=f.name
  if b: assert b.endswith(b'\n')
  info=tarfile.TarInfo(rel);info.size=len(b);info.mtime=0;tf.addfile(info,io.BytesIO(b))
  members.append(dict(path=rel,sha256=hashlib.sha256(b).hexdigest(),bytes=len(b),lines=len(b.splitlines())))
b=buf.getvalue(); z=gzip.compress(b,mtime=0); c=base64.b64encode(z);parts=[]
for i in range(0,len(c),90000):
 f=p/f'SAMPLES-{i//90000:03}.tar.gz.b64';f.write_bytes(c[i:i+90000]);parts.append(dict(path=f.name,sha256=hashlib.sha256(f.read_bytes()).hexdigest(),bytes=f.stat().st_size))
assert gzip.decompress(base64.b64decode(b''.join((p/r['path']).read_bytes()for r in parts)))==b
(p/'SAMPLE-ARCHIVE.json').write_text(json.dumps(dict(format='concatenate base64 parts, decode gzip, tar',tar_bytes=len(b),tar_sha256=hashlib.sha256(b).hexdigest(),members=members,parts=parts),indent=2)+'\n')
# Keep raw samples outside delivery; one read-only review excerpt copied.
target=q/'samples-raw'
if not target.exists():(p/'samples').rename(target)
read=target/f"{mx['name']}-last.jsonl"; (p/'READER-EXCERPT.jsonl').write_bytes(read.read_bytes())
(p/'MATHEMATICIAN.md').write_text(f'''# Exact certificates and what the trial means
Known mathematics, not a new solving algorithm. 0435 offered Pocklington primality chains of 50, 100 and 200 decimal digits, a 150-digit product-factorization proof, packed bounded matrix products and polynomial identities, and bitmask colorings. Our E4 reference evaluator was built on Linux from both published evaluator patches and locked source files. It gives all 4,000 expected record streams byte for byte on the 2,000 starts of 0429, both observers at the R+1 Boolean tariff. It answers {ok}/{len(expect)} certificate cases in exact agreement with the model's result and paid work, construction and event count. The largest completed record in bytes is {mx['name']}, {mx['bytes']:,} bytes. See CERTIFICATE-TABLE.md for precise omissions, incomplete cases and timings. An omitted or incomplete candidate is not a failed mathematical proposition.
A passing finite certificate establishes its stated property conditional on admission, checker validity and the input binding. The evaluator's agreement does not independently prove source, runtime or compiled correspondence. A wrong candidate, allowance refusal or tool failure proves no negation. The coloring is a feasibility certificate, not optimal chromatic number; known factorization is not a general factorization algorithm; packed coefficient identity does not prove arbitrary polynomial identity.
Existing computer algebra systems already check these propositions, often faster. Loom's added aim is deterministic logical work/construction accounting and explicit observable refusal/stop boundaries. Exact record storage can dwarf the certificate; streaming hashes and excerpts do not substitute for independent replay. E4 compiled execution and speedup could not be measured here because current compiler preimage hashes were not bound. No adoption of profile, Boolean tariff or other unresolved choices is asserted.
''')
(p/'REPORT.md').write_text(f'''# 0436 — PARTIAL: patched reference evaluator really run
**Verdict first.** SOURCE: the current pinned Linux reference evaluator with both public patches actually built and ran. **4,000/4,000 whole stdout streams byte-for-byte equal** to the sealed 0429 independent expected records at R+1, all 2,000 starts both observers, zero disagreements by exact exit/stdout. **{ok}/{len(expect)}** native E4 certificate cases match independent model result, W, C and count of paid events; {len(rows)}/{len(expect)} attempted, {len(bad)} nonmatches/incomplete; omitted: {', '.join(sorted(missing)) or 'none'}. **NOT RUN**: compiled E4 program generation/execution, definition-by-rules refusal counts, 200-digit and 64×64 compiled speedup, complete runtime cost attribution and absolute certificate limit. Exact current compiler preimages are unbound; no source reconstructed from diff. No Windows/installed run or accepted edition.

## 1. Exact inputs and actual build
SOURCE: all 446 listed public files and expanded earlier-delivery manifests checked against SHA-256 and length. INPUT_BINDINGS.json and its numbered shards record this. For actual evaluator source preimages, independently sealed 0413 input bindings listed 24 required paths at f2d9b048. Retrieving exact paths at this card's base 93fdc265e41a1e910689d3c11165d84f41b45463 yielded every identical SHA256 and length before use; EXTRA-SOURCE-BINDINGS.json records the exact binding at this base. No source read from the private machine. Used peer evaluator's exact 1-bitwise,1-pins,2-mul-and-divmod,2-pins, all check/apply successful in scratch; skipped non-build compiler/m2/development/stream_reference.py adjustment (no bound preimage for that helper). run.py postimage SHA 86706a1de6698a10822ae51109f914756cb98e5f3a575c6621d0a281f07d0e60 and program.ml 1f9cf43e735e227d34f0fbd2fdf459921e6ffa55570fd1f5cada78d6ab79ddae equal peer locks, guard/site tables too. Exact checked peer build.py --locked staged 18 matching source pins; its tiny compatibility List shim for Linux OCaml4.14.1 staged early.ml. GCC14.2.0. Executable SHA 0eecc881f264794738ca3839abd544d812991d2c64ffaee5455f4b093035fcbb. Tool and stage hashes and logs retained. No repository changes. Frozen before computation, 4GiB virtual address cap and finite times, shared single heavy build/run slot.

## 2. 0429 actual expected-record comparison
SOURCE: the exact bound PACKED.json.xz.b64 archive and prior compare.py were rehashed. Actual executable called with unchanged canonical input per binding, both observers, proposal R+1. 4,000 streams; 3,972 exit 0 and 28 exit 2 matching expected; 35,602,404 actual stdout bytes, 4,000 exact stdout SHA and byte length matches with exits. No timeout or error and no first differing byte. The 28 expected exit2 streams are equality only at stdout and exit; stderr diagnostic words not compared. No full language theorem. COMPARE-ARCHIVE.json seals all raw per-observer journal rows plus COMPARISON.log. 0429 authored records were generated independently of these peer patches, retained unchanged; no fixes/mismatch tuning needed. No counterexample in this finite bank, not proof none exists.

## 3. 0435 certificate observations
SOURCE: exact hash-bound start files, RESULTS and SUPPLEMENT expected model rows. CERTS.jsonl lists per attempted case, 4GiB AS, finite time 250s individually and 600s aggregate; shared lock released between runs. Ordinary observer. Read every output line, hash it, count lines and bytes, decode record objects, collect committed pair and event count from last event and terminal public result. Do not store giant raw stream; SAMPLE-ARCHIVE retains all first/last ten exact lines of completed/returned attempts. wait4 records native child maximum resident KiB and CPU usage. {ok} exact matches across {raws:,} bytes of completed streams; total child wall {sumtime:.3f}s and child CPU {cpu:.3f}s. Largest completed record {mx['name']} {mx['bytes']:,} bytes/{mx['seconds']:.3f}s; no native full-byte comparison to 0435 compact price ledger (different record schema). See CERTIFICATE-TABLE.md; wrong certificates that returned 0 are distinct from refusals. Results are finite actual Linux E4 evaluator measurements, not accepted proof of the entire implementation or compiled runs.

## 4. Compiler path and speedup
SOURCE: prior 0302 sealed compiler/source-sha256.txt binds older sources. At base current paths changed (COMPILER-PREIMAGE-AUDIT.tsv), including compiler/m2/machine/a1_emit.py, a1_bundle.py, calls.py, arms.py, runtime/a1.h, a1_runtime.c, a1_records.c. 0413 binds evaluator preimages, not current compiler bodies. Peer compiler rig.py hashes *generated* units post hoc, not independently sealed preimage SHA checks; its three patches include exact diff content and Git blob indices, not full current SHA-bound files. No arbitrary or changed source contents consumed beyond computing metadata SHA. Under sealed source requirement, actual compiler build and all compiled cases NOT RUN. No count of our own refused-by-rule starts: cannot infer actual writer behavior without running it. Peer REPORT reports 1,403 of its own draws fell away for may-not-match rules and lists build shift-price and record output-size limits; these are SOURCE reports, not our measurements. No compiled speed ratio at any size. Evaluator CPU and wall include arithmetic, control, record serialization and pipe output; cannot attribute exclusive costs to individual modules from these timers.

## 5. Limits and recommendation
INFERENCE: observed return boundary is a lower bound on what has been run; absolute largest ending certificate is not established. Individual wall/aggregate cap is an experiment limit, not a language refusal; no native installed Windows target assessed. Peer report says compiled output size 4M bytes vs evaluator 8M, and certified shift guard cases exit3; this is an untested peer statement here, not a measured threshold. Native process failure, missing terminal, or cap is not mathematical falsification. Use separate authenticated actual-execution evidence (0434 restart or 0425 proposed digest design) to address huge record cost; not included in this card's proof. See corrected MATHEMATICIAN.md and exact inputs/commands. An independent reader should verify ten actual lines as local ledger evidence, not certify full run from excerpt.
''')
(p/'HANDOFF.md').write_text(f'''PARTIAL — actual patched evaluator and 4,000/4,000 exact record comparisons complete; certificate panel {ok}/{len(expect)} exact matches, compiler path unbound. Review before integration.
Lessons: expected record generation independent of implementation exposes precise differences; exact result/price equality and byte equality are different evidence; a current reference evaluator lock is not a complete compiler source lock.
New ideas: publish exact hashes of current compiler preimages with its patch and closed dependency closure; stream large actual records without pretending compact price records are equivalent. Use targeted attribution build only after a separate exact-output control.
''')
print(ok,len(rows),len(expect),mx['name'],len(parts))
