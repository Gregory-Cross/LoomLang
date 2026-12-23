from pathlib import Path
import re, json, hashlib
import sys
root=Path(sys.argv[1])
out=root/'delivery'
inputs=json.loads((root/'public-inputs.json').read_text())
for f in inputs['files']:
 p=root/'inputs'/f['path']
 assert hashlib.sha256(p.read_bytes()).hexdigest()==f['sha256'],f['path']
print(f"{len(inputs['files'])} listed inputs matched the recorded SHA-256")
# Explicit destination table by source sentence line. For long paragraphs, destinations
# give the smallest set of sections needed to recover their complete content.
dest={
1:'Opening; V–X',3:'V, P, S',5:'A1–A4',7:'Opening, A1, A3, X',
9:'A1',11:'A1, A2, S1, A4',13:'A2, S1',15:'P, A2',
17:'R1–R14, F1–F2',19:'V, R6, R8, R9, F1',
21:'R1–R14, F1',22:'table delimiter',
23:'R8, F2',24:'R8',25:'R2',26:'R4',27:'R7',28:'A2–A3',
29:'R12',30:'R9',31:'R9',32:'R9, R8',33:'R10',34:'R10',35:'R10',
36:'R11',37:'R11',38:'R3',39:'R1',40:'R1',41:'R13',42:'R14',
43:'R4, R14',44:'R8, F2',45:'R8',46:'R1',47:'R6',
49:'R2, R8, R9, M',51:'F1, R10',53:'F2',55:'F1, E2',
57:'S1, R3–R5, R12–R14',59:'S1',61:'B3',63:'B3, R2, R4, R6, R7',
65:'R2–R4, R12',67:'R12, E2',69:'R4, R13, R14',71:'R5, B8',
73:'A3–A4',75:'A3–A4',77:'A3',79:'A3',80:'table delimiter',
81:'A3',82:'A3',83:'A3',84:'A3',85:'A3',86:'A3',87:'A2–A3',
88:'A3',89:'A3',90:'A3',91:'A3',92:'A3',93:'A3',94:'A3',
95:'A3',96:'A3',97:'A3',98:'A1, A3',
100:'A1, A3',102:'A3',104:'A2, A3',106:'P, A3',108:'A3, A4',
110:'M3, A3, B7, B10',112:'A4',114:'E, M',116:'M, M2, B7',
118:'M',120:'E1, A4, M',122:'E1, M1, R4, R14',
124:'M1, E1, M, B7',126:'M',128:'M2, E2, X',130:'X',132:'X, B10',134:'X',136:'X',138:'X',140:'X'}
src=root/'inputs/compiler/m2/editions/E3/EDITION.md'
covered=set()
rows=[]
for lineno,line in enumerate(src.read_text().splitlines(),1):
 if not line.strip(): continue
 assert lineno in dest, (lineno,line)
 covered.add(lineno)
 # Sentence boundaries require a sentence end and whitespace. Abbreviations/quoted
 # punctuation have no space before continuation in this document. Preserve table
 # rows as one logical unit if not prose; headings are separate locators.
 if line.startswith(('|','#')): parts=[line]
 else: parts=re.split(r'(?<=[.!?])(?:[”"])?\s+(?=[A-Z\[\*\x60])',line)
 for j,part in enumerate(parts,1):
  snippet=' '.join(part.split()[:12]).replace('|','\\|')
  if len(part.split())>12: snippet+=' …'
  rows.append((lineno,j,snippet,dest[lineno]))
assert covered==set(dest)
lines=['# SOURCE — EDITION sentence and table-unit crosswalk','',
       'Each row gives the source line, sentence number from left to right, leading locator words, and destination in TEXT.md.',
       'Table rows and headings are separate units. Long compound sentences can require more than one listed section.',
       'Source locators themselves are reproduced as short cues, not original full sentences. See B7/B10 for external functions.','',
       '| Source line | Unit | Locator | TEXT section |','|---:|---:|---|---|']
for l,j,s,d in rows: lines.append(f'| {l} | {j} | {s} | {d} |')
(out/'SOURCE-TABLE.md').write_text('\n'.join(lines)+'\n')
print(f"{len(covered)} nonempty source lines; {len(rows)} sentence/table units; no unmapped lines")
t=(out/'TEXT.md').read_text().splitlines()
violations=[]
prose=0
for i,l in enumerate(t,1):
 if not l.strip() or l.startswith(('#','|','Source:')):continue
 # Sentences end in .?! followed by white space, or end of line; inline
 # code, decimals, abbreviations and markdown do not affect word counting.
 line=re.sub(r'^>\s*','',l)
 for s in re.split(r'(?<=[.!?])(?:\*\*)?\s+(?=[A-Z]|\*\*|\")',line):
  n=len(s.split()); prose+=1
  if n>30:violations.append((i,n,s))
print(f"{prose} prose units checked, {len(violations)} units over 30 whitespace tokens")
for v in violations: print(v)
assert not violations
d=json.loads((root/'inputs/compiler/m2/editions/E3/descriptor.json').read_text())
for profile,p in d['profiles'].items():
 union=set().union(*(d['prerequisites'][form] for form in p['forms']))
 assert union==set(p['rows'])
 print(profile,len(union),'rows: exact prerequisite union')
assert set(d['populations'])=={'A-3a','A-3b'}
for k,v in d['populations'].items(): print(k,sum(map(len,v.values())),'additional starts')
print('All checks within 1024 MiB address-space limit; no evaluator, reference or compiler execution.')
