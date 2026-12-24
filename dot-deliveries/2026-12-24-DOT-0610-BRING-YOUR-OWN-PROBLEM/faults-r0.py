"""Benign mutations of converter output content, before independent way-back."""
import copy,json
from pathlib import Path
from convert import parse,start
from wayback import back,expected
p=Path(__file__).resolve().parent/'cases'
def mutate(k,n,fn):
 a,b=p/(n+'.txt'),p/(n+'.json');v=parse(k,a,b);v=copy.deepcopy(v);fn(v)
 got=back(k,start(k,v));want=expected(k,a,b)
 assert got!=want
cases=[
 ('lost isolated dimension','matching','match-2-False',lambda v:v.__setitem__(1,v[1]+1)),
 ('wrong low bit','matching','match-2-False',lambda v:v[2].__setitem__(0,2)),
 ('wrong mate numbering','matching','match-2-False',lambda v:v[3].__setitem__(0,1)),
 ('lost cover bit','matching','match-2-False',lambda v:v.__setitem__(4,1)),
 ('reversed directed arc','flow','flow-3-False',lambda v:v[3][0].__setitem__(0,1)),
 ('wrong integer weight','flow','flow-3-False',lambda v:v[3][0].__setitem__(2,3)),
 ('wrong flow occurrence order','flow','flow-3-False',lambda v:v[3].reverse()),
 ('wrong comparator order','sorting','sort-3-False',lambda v:v[1].reverse())]
for name,k,n,f in cases:mutate(k,n,f);print(name+': MISMATCH detected')
