import json,tempfile
from pathlib import Path
from convert import parse
from wayback import back,expected
from convert import start
cases=[
('matching','p bipartite 3 2 1\ne 1 1\n',{'mates':[1,0,0],'left':[1],'right':[]},True),
('matching','p bipartite 2 2 2\ne 1 1\ne 1 1\n',{'mates':[1,0],'left':[1],'right':[]},False),
('matching','p bipartite 2 2 1\ne 0 1\n',{'mates':[1,0],'left':[1],'right':[]},False),
('matching','p bipartite 2 2 2\ne 1 1\n',{'mates':[1,0],'left':[1],'right':[]},False),
('matching','p bipartite 2 2 1\ne 1 1\n',{'mates':[3,0],'left':[3],'right':[]},True),
('flow','p max 3 4\nn 1 s\nn 3 t\na 1 2 2\na 1 2 2\na 2 1 1\na 2 3 3\n',{'flows':[1,2,0,3],'cut':[1],'value':3},True),
('flow','p max 3 1\nn 1 s\nn 3 t\na 1 3 2.5\n',{'flows':[1],'cut':[1],'value':1},False),
('sorting','p comparators 3 1\nc 2 1\n',{},True)]
for i,(k,p,s,want) in enumerate(cases):
 with tempfile.TemporaryDirectory() as d:
  a,b=Path(d)/'p',Path(d)/'s';a.write_text(p);b.write_text(json.dumps(s))
  try:v=parse(k,a,b)
  except ValueError as e:assert not want;print(i,'refused',str(e));continue
  assert want and back(k,start(k,v))==expected(k,a,b);print(i,'preserved')
