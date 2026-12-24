"""Select documented main theorems: exact final suffix against kernel names."""
import pathlib,re,sys
tree=pathlib.Path(sys.argv[1]); actual=set(pathlib.Path(sys.argv[2]).read_text().splitlines())
doc=set()
for p in [tree/'E3/THEOREMS.md',tree/'E3-shelf/README.md']:
 for s in re.findall(r'`([\w.]+)`',p.read_text()):
  doc.add(s)
# Every unique/suffix collision is intentionally included, not silently resolved.
root=set()
for n in actual:
 if any(n==s or n.endswith('.'+s) for s in doc):
  root.add(n)
# Also include exact 27 earlier Dump roots, when present.
for n in pathlib.Path(sys.argv[3]).read_text().split('dump LoomE3.',1)[1].split():
 if n.startswith('LoomE3.'):root.add(n)
root.add('LoomE3.ShortestShelf.shelfShortestRun')
for absent in sorted(root-actual): print('old root absent:',absent,file=sys.stderr)
root &= actual
audit='\n'.join((tree/d/'checks/Audit.lean').read_text().split('run_cmd',1)[0] for d in ['E3','E3-shelf'])
expected=set(re.findall(r'`(LoomE3\.[\w.]+)',audit))
assert expected<=actual, expected-actual
root |= expected
for n in sorted(root):print(n)
