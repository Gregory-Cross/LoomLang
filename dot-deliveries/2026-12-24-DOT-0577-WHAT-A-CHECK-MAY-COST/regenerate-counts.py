"""Replay frozen static-count derivation, as used before measurement."""
from syntax_bound import load,count
import json,sys
b=load(sys.argv[1]); r={k:count(e) for k,e in b.items()}
for name,key,site,ord in [('check0','check','s27','0'),('check1','check','s27','1'),('check2','check','s27','2'),('prime0','prime','s18','0'),('prime1','prime','s18','1'),('rows_end','rows','s0','1'),('prod_end','prod','s0','1'),('powbin_end','powbin','n0','1')]:
    r[name]=count(b[key],{site:ord})
print(json.dumps(r,indent=2))
