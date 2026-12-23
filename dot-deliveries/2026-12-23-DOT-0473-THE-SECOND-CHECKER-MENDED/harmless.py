from reproduce import *
m0=load(P);m1=load(D/'certify.py');rows=[]
for name in ('self','cross','deep','shared','rules'):
 d,c=read(name)
 for i in range(12):
  t=c.replace('empty read source','empty read source suffix '+str(i)+' ',1)
  rows.append(dict(base=name,index=i,subject=digest(d),sha=hashlib.sha256(t.encode()).hexdigest(),old=m0.check(d,t.encode(),digest(d)),new=m1.check(d,t.encode(),digest(d))))
(D/'HARMLESS.jsonl').write_text(''.join(json.dumps(x)+'\n' for x in rows));print(sum(x['old'][0] for x in rows),sum(x['new'][0] for x in rows))
