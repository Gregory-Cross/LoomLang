"""Assemble finite observations and identify absent/unfinished primary arms."""
import pathlib,csv,json
from summary import rows,pairs,finish,price
D=pathlib.Path(__file__).resolve().parent
names=['prime33-tail','prime50-tail','prime100-tail','prime200-tail','factor150-tail']
def fmt(n):
 return f"{n:,}"if isinstance(n,int)else str(n)
def t(row):
 if row is None:return 'NOT RUN'
 q=row.get('result',{});status,v=finish(row)
 return f"{q.get('elapsed',0):.3f}s, {status}" if q else status
def exact(p):
 return 'compiled'in p and 'ref'in p and finish(p['compiled'])[1] is not None and finish(p['compiled'])[1]==finish(p['ref'])[1] and all(p['compiled']['result'].get(k)==p['ref']['result'].get(k) for k in ('sha256','bytes','lines')) and p['compiled']['result'].get('live_closed')
def good(r):return finish(r)[1]==r['expected'] and not r.get('result',{}).get('timed_out')
qgood=sum(bool(exact(pairs.get(n,{})) and all(good(x)for x in pairs[n].values()))for n in names)
unrun=[n+': '+', '.join(a for a in ('compiled','ref') if a not in pairs.get(n,{})) for n in names if not all(a in pairs.get(n,{}) for a in ('compiled','ref'))]
stops=[f"{n} {a}: {finish(r)[0]}"for n in names for a,r in pairs.get(n,{}).items() if not good(r)]
mismatches=[n for n in names if len(pairs.get(n,{}))==2 and not exact(pairs[n])]
expected_plan=[
 'power2-1-3-old','power2-1-3-tail','prime33-tail','prime50-tail','prime100-tail','prime200-tail','factor150-tail',
 'prime3-old','prime3-tail','prime5-tail','prime9-tail','prime17-old','prime17-tail','factor34-old','factor34-tail','factor50-tail','prime33-old','prime-small-wrong-tail','prime50-wrong-tail','power0-0-2-old','power0-0-2-tail','tree0-old','tree0-tail','tree1-old','tree1-tail','tree2-old','tree2-tail','tree5-old','tree5-tail','tree7-old','tree7-tail','prime1-one-row-old','prime1-one-row-tail','power-depth-4611686018427387903-old','power-depth-4611686018427387903-tail','power-depth-4611686018427387904-old','power-depth-4611686018427387904-tail']
front=['prime300-old','prime300-tail','factor299-old','factor299-tail','prime50-old','prime100-old','prime200-old','factor150-old']
missing=[f"{n}/{a}"for n in expected_plan for a in ('compiled','ref') if a not in pairs.get(n,{})]+[f"{n}/compiled"for n in front if 'compiled'not in pairs.get(n,{})]
complete_actual=[n for n,p in pairs.items()if exact(p)]
unexpected=[f"{r['name']}/{r['arm']}: {finish(r)[0]}" for r in rows if not good(r) and not (r['arm']=='compiled' and r['name'] in ('prime33-old','prime50-old','prime100-old','prime200-old','prime300-old','factor150-old','factor299-old','power-depth-4611686018427387904-old') and 'stack guard'in finish(r)[0])]
other_mismatch=[n for n,p in pairs.items() if len(p)==2 and not exact(p)]
perfect=not(missing or unrun or stops or mismatches or unexpected)
status='SEALED' if perfect else 'PARTIAL'
doc=[f"# {status} — tail-recursive modular certificate validation in the actual compiled and reference lanes",
     '',f"SOURCE: run on Linux by Dot at the exact public card base 970346088427806ed61e5c1767948a78384a4286, with all eight bound peer patches and the bound Linux harness. Named five required starts: **{qgood}/5 complete equal stream pairs returning the expected 1**. Actual compiler stack guard is no longer reached on completed tail prime/factor cases in the panel; no universal limit-removal or compiler qualification. Price and record shape change versus the old program. No installation or owner acceptance.",
     '',f"Missing or capped required results: {('; '.join(unrun+stops+mismatches) if unrun+stops+mismatches else 'none on the five required starts')}. Missing planned auxiliary arms: {('; '.join(missing) if missing else 'none')}. All other nonreturn or wrong-result rows: {('; '.join(unexpected)if unexpected else 'none except intended old stack controls')}. Paired nonmatches (including controls): {('; '.join(other_mismatch)if other_mismatch else 'none')}. 300-digit prime and 299-digit factor product are compiled-only new frontier controls. No claim of an exact global one-minute or ten-minute frontier; finite tested sizes only. No actual stack-depth instrumentation (syntactic counter plus finite model bookkeeping only). Timings reflect this shared Linux computer, including possible separate light-card activity, not an isolated comparative speed benchmark. No external installed run.",
     '',"## Actual required panel (ordinary observer)",'',
     "| start | compiled run, seconds | reference run, seconds | exact complete SHA+length+line match | actual new W,C | bytes, lines (compiled) |",
     "|---|---|---|---|---|---|"]
for n in names:
 p=pairs.get(n,{});c,r=p.get('compiled'),p.get('ref');q=c.get('result',{})if c else {}
 doc.append(f"| {n} | {t(c)} | {t(r)} | {'YES'if exact(p) else 'NO / NOT RUN'} | {', '.join(map(fmt,price(c)))if c else ''} | {fmt(q.get('bytes',''))}, {fmt(q.get('lines',''))} |")
doc.extend(['',f"Actual attempts: {len(rows)} arms; all exact complete pairs, including old/tiny/supplementary: {len(complete_actual)}. The generated archive also has unused finite fixtures; no execution claim from generation alone. A complete mismatch (e.g. controlled old stack guard) remains distinct from timed-out reference. Raw per-arm logs retain exact exit, projection, SHA256, bytes, line count, CPU, RSS, image digest and closed live check. PAIRS.tsv is generated from those logs. A timeout or killed process is never a passed mathematical check; actual return must match independently constructed natural oracle. Prices in ACTUAL.tsv derive from last completed settled balance, not from a timeout. Compiled build durations separately recorded, excluded from run-only threshold.",
 '',"## Frontier on the tested grid (not a maximum)",'',
 "| kind | arm | <=1s | <=60s | <=600s |", "|---|---|---:|---:|---:|"])
for kind in ('prime','factor'):
 for style in ('old','tail'):
  for a in ('compiled','ref'):
   v=[]
   for row in rows:
    n=row['name']
    if not(n.startswith(kind) and n.endswith('-'+style)) or 'wrong'in n or 'one-row'in n or row['arm']!=a or not good(row):continue
    digits=n[len(kind):].split('-')[0]
    if not digits.isdecimal():continue
    v.append((int(digits),row['result']['elapsed']))
   doc.append(f"| {kind}, {style} | {a} | "+" | ".join(str(max((d for d,s in v if s<=cap),default='—'))for cap in (1,60,600))+" |")
doc.extend(['','Digits are actual natural decimal widths (the 100×200-digit factor pair is 299 digits; earlier 0458 called its generated label factor300). The reference 200-digit positive consumed 570.644 seconds on this host, narrowly within the actual 600s budget; a larger reference point was not attempted, so its eventual limiting time remains unestablished. All tested new compiled positives returned, with no observed stack guard or new limiting cap; 300-digit prime and 299-digit factor were larger compiled-only tests. A dash is no completed tested point in that arm/budget, not a lower bound failure. The 300-digit positive control is constructed with verified Pocklington witness from the same chain, not arbitrary prime discovery. Neither a largest certificate nor hardware runtime maximum follows. Reference large frontier beyond the five required starts was not attempted; old actual full prices available only where it returned; earlier old models in PRICE-NOTE.md.','',
 '## Old and new, smallest cases and structural open work','',
 '| program | old actual W,C | new actual W,C | old/new actual terms |', '|---|---|---|---|'])
for stem in ('power0-0-2','power2-1-3','prime1-one-row','prime3','prime33','tree0','tree1','tree2','tree5','tree7','factor34','power-depth-4611686018427387903','power-depth-4611686018427387904'):
 a=pairs.get(stem+'-old',{}).get('ref');b=pairs.get(stem+'-tail',{}).get('ref')
 doc.append(f"| {stem} | {price(a) if a else 'NOT RUN'} | {price(b) if b else 'NOT RUN'} | {finish(a)[0]if a else 'NOT RUN'} / {finish(b)[0]if b else 'NOT RUN'} |")
doc.extend(['',
 "SOURCE: BOUNDARY.md confirms the exact fixed-family stack separator e=2^62 for a=2,n=3: e=2^62−1 old compiled/evaluator return2 exact, e=2^62 old compiled controlled stack guard while evaluator returns1, tail both return1 exact. The 64-frame arithmetic is b(e)+2, not a global certificate-size frontier.\n\nINFERENCE: first nonempty accepted chain is q=2→3 with k=1,a=2; its mathematical result remains 1. The empty chain accepting target2 calls neither power. For the standalone power domain n>1, the minimal zero exponent already exercises the extra wrapper and differs in event price even if returned value agrees; this is not a refutation of the funded value-equivalence lemma. A low-grant separator is a promising next control but total consumed price alone need not be an exact sufficient initial grant: a temporary hold may require greater capacity. No low-grant trial is claimed.",
 '',
 "INFERENCE: the old and new power proof and certificate traversal, and a structural leaf-count example requiring explicit open work for one-pass traversal, appear in PROGRAMS.md. Right-to-left modular accumulator is tail-safe but can increase W,C over old model at large exponents; actual data and prior 0435 fully funded model controls in PRICE-NOTE.md. An explicit traversal list changes where pending work lives and can increase cumulative construction: tree5 model W3230/C214→W6419/C706 but definition-frame depth 7→2. Arithmetic meaning and price must not be conflated.",
 '',
 "## Static and dynamic count",'',
 "SOURCE: compiler/m2/machine/arms.py:258, calls.py:831, a1_emit.py:27, staged compiler/m2/runtime/a1_runtime.c:1628,1778 support only self tail reuse. The three-sentence READER-PAGE.md describes this narrow definition-frame convention. OPEN-CALLS.md gives fourteen model examples, including static UNKNOWN on positive cycles and finite dynamic peaks; no exact general prediction and no claim about total stack/heap bytes. The independent blind reader predicted all four static results from the page before executing counter.py; four match, including UNKNOWN. It also predicted conditional peaks, matched finite model (2,7,3,7). See reader/INDEPENDENT-READER.md. Model tail prime33 bound5/peak5 versus old UNKNOWN/peak113; factor150 tail bound5/peak5 versus old UNKNOWN/peak336. Actual compiled returns show this obstruction removed on tested positives, not measured frame count.",
 '',
 "## Reproduction and limits",'',
 "SOURCE: intake from sealed public queue object and exact pinned input manifests; stage.py verifies all 827 input entries' SHA256 and byte lengths, then copies only named base files and applies 8 exact checked patches in fixed order. Locked evaluator built from 18 matching source pins; TOOL-VERSIONS.txt and EXECUTABLE.sha256. Official workshop toolchain, noted Linux compatibility List helper and C shim/A1_FILL=0 as bound peer harness. Generated starts and archive binding (if packed) preserve exact bytes; run.py uses 4GiB address-space cap, separate 600s run cap and 90s build cap, common lock per arm, SHA/byte/line count while streaming. No raw gigabyte stream or user private input published. No existing-file repo edits. Both source-level proof and finite measurements are draft author evidence.",
 '',
 "PROPOSED: compare MSB-first tail power with a separate frozen cost panel; a preliminary leading-bit scan may preserve old squaring operand sizes while using bounded frame depth. Do not trade away exact paid-record observations for speed nor reinterpret stack guard as a mathematical rejection."])
(D/'REPORT.md').write_text('\n'.join(doc)+'\n');print(status,qgood,len(complete_actual),len(missing))
