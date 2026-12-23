import json,checker as S,sys,hashlib
seen=0;bad=[]
for row in map(json.loads,open(sys.argv[1])):
 m=S.Model({},high=row['policy']=='draft');z=m.prim(row['op'],row['x'],row['y'])
 if type(z)==tuple:z=list(z)
 got=(z,m.W,m.C,next(iter(m.rows)))
 exp=(row['result'],row['work'],row['construction'],row['row']);seen+=1
 if got!=exp:bad.append(dict(input=row,actual=got))
print(json.dumps(dict(rows=seen,differences=bad)))
assert not bad
