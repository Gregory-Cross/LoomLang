import pathlib,json,sys,collections
p=pathlib.Path(sys.argv[1]);a,b=[{x['id']:x for f in sorted((p/arm).glob('*.jsonl')) for x in map(json.loads,f.open())} for arm in ('old',sys.argv[2])]
assert a.keys()==b.keys();exc={'KeyError','TypeError','AttributeError','IndexError'}
c=collections.Counter();res=[]
for k,x in a.items():
 assert x['sha256']==b[k]['sha256']
 for lane in ('prepare-ordinary','prepare-linked-exact','emit-production','emit-development'):
  old=x[lane];new=b[k][lane];mode=lane.split('-')[0];c[(x['panel'],mode,old['status'],new['status'])]+=1
  if old['status'] in exc and new['status']!='DocumentRefusal':res.append((k,lane,old,new))
  if old['status']=='OK' and old!=new:res.append(('SUCCESS CHANGED',k,lane,old,new))
  if old['status'] not in exc and old['status']!='OK' and (old['status'],old['reason'])!=(new['status'],new.get('reason')):res.append(('REFUSAL CHANGED',k,lane,old,new))
for k,n in sorted(c.items()):print(n,*k,sep='\t')
print('FINDINGS',len(res))
for x in res:print(json.dumps(x,ensure_ascii=False,separators=(',',':')))
assert not res
