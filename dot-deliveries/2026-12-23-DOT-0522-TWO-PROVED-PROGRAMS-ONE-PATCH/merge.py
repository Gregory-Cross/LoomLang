from pathlib import Path
import shutil,re,difflib,json,hashlib
W=Path(__file__).parent; b=W/'base/reference/lean/E3'; p=W/'pell/reference/lean/E3'; w=W/'walk/reference/lean/E3'; t=W/'refactored/reference/lean/E3'
def read(f):return f.read_text()
def put(f,s):f.parent.mkdir(parents=True,exist_ok=True);f.write_text(s)
# Expose the six lemmas/definitions needed by Period from the 0504 refactor; same statements.
f=t/'LoomE3/Programs/Pell.lean'; s=read(f)
for nm in ('floorInvariant','floorInv','floorExact','normSign','tailInvariant','posInvariant'):
 s,n=re.subn(r'(?m)^private ((?:theorem|def) '+nm+r'\b)',r'\1',s);assert n==1,nm
put(f,s)
for src in [p,w]:
 for f in (src/'LoomE3').rglob('*.lean'):
  rel=f.relative_to(src)
  if (b/rel).exists() or rel.name=='Pell.lean':continue
  s=read(f).replace('Pell495','Pell')
  if re.search(r'^namespace (?!LoomE3\.)\w+',s,re.M):
   a=re.match(r'(?:import [^\n]*\n)+',s); assert a,rel
   s=s[:a.end()]+'\nnamespace LoomE3\n'+s[a.end():]+'\nend LoomE3\n'
  put(t/rel,s)
# shared aggregate imports, exact modules once
f=t/'LoomE3.lean';s=read(f)
for src in (p,w):
 for line in read(src/'LoomE3.lean').splitlines():
  if line.startswith('import ') and line not in s.splitlines():s+=line+'\n'
# explicit imports for every new module; all dependencies precede aggregate
for f2 in (t/'LoomE3').rglob('*.lean'):
 if not (b/f2.relative_to(t)).exists():
  line='import '+'.'.join(f2.relative_to(t).with_suffix('').parts)
  if line not in s.splitlines():s+=line+'\n'
put(f,s)
# audit baseline named Pell theorem + new theorem and complete shelf checks
f=t/'checks/Audit.lean';s=read(f)
s=s.replace('def named : List Name := [','def named : List Name := [`LoomE3.ShortestShelf.shelfShortestRun, `LoomE3.PellWhole511.smallest, `LoomE3.PellWhole516.acceptsLeast, `LoomE3.PellWhole516.acceptsAnswer, ',1)
a=read(p/'checks/Audit.lean');start=a.index('run_cmd do\n  let text ← IO.FS.readFile "../../../examples/10-')
end=a.index('run_cmd do\n  let text ← IO.FS.readFile "../../../examples/09-',start)
s+='\n'+a[start:end]
a=read(w/'checks/Audit.lean');s+='\n'+a[a.index('-- Compare the complete'):]
put(f,s)
# stock fresh/fault checks require new shelf 10 copy as well
f=t/'checks/build.py';s=read(f).replace('SHELF = "examples/09-shortest-walk/program.json"','SHELF = "examples/09-shortest-walk/program.json"\nSHELF10 = "examples/10-pell-least-solution/program.json"')
s=s.replace('shutil.copy(ROOT / SHELF, Path(tmp) / SHELF)','shutil.copy(ROOT / SHELF, Path(tmp) / SHELF)\n        (Path(tmp) / SHELF10).parent.mkdir(parents=True)\n        shutil.copy(ROOT / SHELF10, Path(tmp) / SHELF10)')
put(f,s)
f=t/'THEOREMS.md';s=read(f)
s=s.replace('Not proved: anything about the rest of program 09, and what happens on a list with an entry of another shape.','This edge-loop theorem does not itself cover the rest of program 09 or lists with other shapes.')
a=read(w/'THEOREMS.md');a=a[a.index('**Shortest walk, the whole'):a.index('**The remainder by two**',a.index('**Shortest walk, the whole'))]
s+='\n'+a+'\nInput.path alone would read index zero as one (natural truncated subtraction); successful program verification rules zero out. No return is asserted by soundness.\n'
a=read(p/'THEOREMS.md');s+='\n'+a[a.index('## Program 10 —'):].replace('PellWhole511.','LoomE3.PellWhole511.').replace('PellWhole516.','LoomE3.PellWhole516.')
put(f,s)
f=t/'README.md';s=read(f);s+='\n## Shelf proofs\n\nThe complete typed finite shortest-walk return and positive mode-zero Pell return have separately stated soundness theorems; the latter has a conditional converse with correct rows. See THEOREMS.md.\n\n'
for f2 in sorted((t/'LoomE3/Programs').rglob('*.lean')):
 if not (b/f2.relative_to(t)).exists():s+='- `'+str(f2.relative_to(t))+'`: '+f2.stem+' proof/definition module in the checked dependency chain.\n'
put(f,s)
