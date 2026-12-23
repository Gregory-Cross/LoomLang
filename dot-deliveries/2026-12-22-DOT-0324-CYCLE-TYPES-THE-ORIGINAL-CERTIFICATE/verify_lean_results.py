"""Count complete Lean module runs only; failed prefixes never count as proofs."""
import re,pathlib,json
P=pathlib.Path(__file__).resolve().parent
banks=[('LEAN-FINITE.log','lean-finite'),('LEAN-REFL.log','lean-refl'),('LEAN-CHUNK-R2.log','lean-chunk-r2'),('LEAN-CHUNK-R3.log','lean-chunk-r3'),('LEAN-CHUNK-R4.log','lean-chunk-r4')]
allowed={'propext','Quot.sound','Classical.choice'}
whole=[];failed=[];proofs={}
for log,folder in banks:
 text=(P/log).read_text();parts=re.split(r'^--- (.+\.lean)\n',text,flags=re.M)
 for name,body in zip(parts[1::2],parts[2::2]):
  code=re.search(r'^EXIT=(\d+)$',body,re.M);assert code,name
  path=P/folder/name;src=path.read_text();decls=set(re.findall(r'^theorem (\w+)',src,re.M));printed={}
  for s in body.splitlines():
   m=re.match(r"'[^']*\.(\w+)' (does not depend on any axioms|depends on axioms: \[(.*)\])$",s)
   if m:printed[m[1]]=set() if not m[3] else set(m[3].split(', '))
  if code[1]=='0':
   assert not re.search(r'(?m)^.*(error:|INTERNAL PANIC)',body),name
   assert set(printed)==decls,(name,decls-printed.keys())
   assert all(a<=allowed for a in printed.values())
   whole.append((folder,name,len(decls)));proofs.update(printed)
  else:failed.append((folder,name,int(code[1]),len(decls),len(printed)))
# Original core inclusions: 14 distinct names; four chunked with exact destination partition proof.
orig=[json.loads(l) for l in (P/'ORIGINAL-CORES-01.jsonl').open()]
core_edges=[json.loads(l) for l in (P/'ORIGINAL-CORE-EDGES-01.jsonl').open()]
completed=[]
for i,(p,op,ps) in enumerate(core_edges):
 n=f'core_{p}_{op}'
 if n in proofs:completed.append(i);continue
 size=len(orig[(p+(4 if op in ('G','22') else 6 if op=='33' else int(op)))%2]);nchunks=(size+3)//4
 if f'e{i:02}_partition' in proofs and all(f'e{i:02}_p{k:02}' in proofs for k in range(nchunks)):completed.append(i)
trim_edges={x for x in proofs if re.fullmatch(r'edge_\d+_(22|3|33|4|5|6|7|G)',x)};trim_roots={x for x in proofs if re.fullmatch(r'root_(2|22|3|33|4|5|6|7)',x)};trim_rows={x for x in proofs if re.fullmatch(r'row_\d+',x)}
print('complete module attempts',len(whole),'failed module attempts',len(failed));print('failed retained',failed)
print('original core inclusions',len(completed),'/14; unfinished',sorted(set(range(14))-set(completed)))
print('trim edge obligations',len(trim_edges),'/197; root covers',len(trim_roots),'/8; grammar rows',len(trim_rows),'/37')
print('global structural checks',{x:x in proofs for x in ('exactRows','everyRowGoal','exactPhases','rootCount','rootPhases')})
assert len(trim_edges)==197 and len(trim_roots)==8 and len(trim_rows)==37
assert all(x in proofs for x in ('exactRows','everyRowGoal','exactPhases','rootCount','rootPhases'))
assert len(completed)==14
