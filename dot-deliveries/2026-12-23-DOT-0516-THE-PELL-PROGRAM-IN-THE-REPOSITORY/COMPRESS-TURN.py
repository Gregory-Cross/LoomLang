"""Shorten repeated expanded loop syntax using the prior reducible names, without changing proof obligations."""
from pathlib import Path
import re,sys,hashlib
folder=Path(__file__).resolve().parent/'repo/reference/lean/E3/LoomE3/Programs/Pell10'
sites={}
for name,body in re.findall(r'^@\[reducible\] def (at_loop_s\d+) : Expr := (.*)$',(folder/'RejectSites.lean').read_text(),re.M):
 sites[name]=re.sub(r'\bat_loop_s\d+\b',lambda m:sites[m.group()],body)
assert len(sites)==657
# In prior generator constructor tags use identical whitespace to the site definitions. 
target=folder/'Turn.lean';original=target.read_text()
lookup={v:k for k,v in sites.items()}
# Replace longest exact literal subtree first. Including parentheses ensures syntactic context unchanged.
changes=[]
short=original
for v,k in sorted(lookup.items(),key=lambda x:-len(x[0])):
 count=short.count(v)
 if count:
  short=short.replace(v,'('+k+')')
  changes.append((k,count,len(v)))
short=short.replace('import LoomE3.Programs.Pell10.Entry\n','import LoomE3.Programs.Pell10.RejectSites\n').replace('open LoomE3 Shelf10 Proof506 Entry506','open LoomE3 Shelf10 Proof506 Entry506 RejectSites511')
# check exact inverse recovers original except import/open changes
restored=re.sub(r'\((at_loop_s\d+)\)',lambda m:sites[m.group(1)],short).replace('import LoomE3.Programs.Pell10.RejectSites\n','import LoomE3.Programs.Pell10.Entry\n').replace('open LoomE3 Shelf10 Proof506 Entry506 RejectSites511','open LoomE3 Shelf10 Proof506 Entry506')
assert restored==original
print('changes',len(changes),'occurrences',sum(c[1] for c in changes),'bytes',len(original.encode()),'->',len(short.encode()),'largest',max(changes,key=lambda c:c[2]))
(folder.parents[5]/'Turn-uncompressed.lean').write_text(original) # keep fallback outside module folder
target.write_text(short)
