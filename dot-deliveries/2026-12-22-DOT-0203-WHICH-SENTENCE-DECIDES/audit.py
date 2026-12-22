"""Audit replacement inventory and seals; not an evaluator."""
from pathlib import Path
from collections import Counter
import re,hashlib,sys

folder=Path(__file__).resolve().parent
# Recheck authorized old freeze against copied exact bytes.
freeze=(folder/'DECISION-LIST-FIRST.md').read_bytes()
sha=hashlib.sha256(freeze).hexdigest()
assert sha==(folder/'DECISION-LIST-FIRST.sha256').read_text().split()[0]
assert sha=='b9d787bdf7bcd878fa6081e4ba064c0586989bb15a5147e9b48a87b8b4aa1d10'
def row_list(name):
 return [m.groups() for line in (folder/name).read_text().splitlines()
         if (m:=re.match(r'\| (D(\d\d)[a-z]?) \| ([^|]+?) \|',line))]
rows=row_list('DECISIONS.md')
assert len(rows)==101
assert len({r[0] for r in rows})==len(rows)
assert {int(r[1]) for r in rows}==set(range(1,89))
oldrows=[r for r in rows if int(r[1])<=80]
newrows=[r for r in rows if int(r[1])>80]
assert len(oldrows)==93 and len(newrows)==8
dtext=(folder/'DELTA.md').read_text()
drows=[]
for line in dtext.splitlines():
 if (m:=re.match(r'\| (D\d\d[a-z]?) \| ([^|]+?) \| ([^|]+?) \| (UNCHANGED|REFINED|RECLASSIFIED) \|',line)):
  drows.append(m.groups())
assert len(drows)==93 and len({r[0] for r in drows})==93
code={x[0]: x[2] for x in oldrows}
assert {r[0] for r in drows}==set(code)
assert all(r[2]==code[r[0]] for r in drows)
cnt=Counter(r[3] for r in drows)
assert cnt=={'UNCHANGED':46,'REFINED':45,'RECLASSIFIED':2}
assert all((before!=after)==(kind=='RECLASSIFIED') for _,before,after,kind in drows)
gaps=re.findall(r'^## (G\d\d)\.',(folder/'GAPS.md').read_text(),re.M)
assert len(gaps)==18 and len(set(gaps))==18
gd=re.findall(r'^\| (G\d\d) \| (UNCHANGED|REFINED) \|',dtext,re.M)
assert len(gd)==18 and {x[0] for x in gd}==set(gaps)
assert Counter(x[1] for x in gd)=={'REFINED':11,'UNCHANGED':7}
counts=Counter(r[2].split(' (')[0] for r in rows)
assert counts=={'DECIDED':23,'DECIDED TWICE':54,'OPEN':24}
for r in rows:
 if r[2].startswith('OPEN'):
  got=re.findall(r'G\d\d',r[2]); assert got and all(g in gaps for g in got),r
for f in folder.iterdir():
 if f.is_file() and f.name!='AUDIT.log':
  b=f.read_bytes(); b.decode('utf-8',errors='strict')
  assert not b.startswith(b'\xef\xbb\xbf') and b'\x00' not in b and b'\r' not in b
print('Python',sys.version.split()[0])
print('Prior frozen list preserved',sha)
print('Original decisions',len(oldrows),'new decisions',len(newrows),'total',len(rows))
print('Disposition',dict(sorted(counts.items())))
print('Per-original-row recheck',dict(sorted(cnt.items())))
print('Gap families',len(gaps),'gap recheck',dict(sorted(Counter(x[1] for x in gd).items())))
print('Inventory, delta coverage, linked gap IDs, text encoding: PASS (not semantic replay)')
