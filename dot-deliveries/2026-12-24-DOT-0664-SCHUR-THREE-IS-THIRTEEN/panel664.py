import pathlib,json,hashlib,copy,sys
from generate664 import D,start
W=pathlib.Path(sys.argv[2]);(W/'starts').mkdir(parents=True,exist_ok=True)
small=json.loads((D/'CERT-5-2.json').read_text());big=json.loads((D/'CERT-14-3.json').read_text());ds=[]
for p in big['parts']:
 f=D/p['path'];assert hashlib.sha256(f.read_bytes()).hexdigest()==p['sha256'];r=json.loads(f.read_text());assert len(r)==p['count'];ds+=r
big['derived']=ds
rows=[]
def add(name,p,arm,expected,group):
 doc=start(name,p['n'],p['c'],p['initial'],p['derived'],arm);raw=(json.dumps(doc,separators=(',',':'))+'\n').encode();(W/'starts'/f'{name}.json').write_bytes(raw);rows.append(dict(name=name,n=p['n'],c=p['c'],initial=len(p['initial']),steps=len(p['derived']),hints=sum(len(d[1])for d in p['derived']),arm=arm,group=group,expected=str(expected),start_sha=hashlib.sha256(raw).hexdigest(),start_bytes=len(raw),observers=['ordinary']))
for p in [small,big]:
 for arm in ['generated','ext']:add(f'schur-{p["n"]}-{p["c"]}-{arm}',p,arm,1,'small'if p['n']==5 else'big')
wrong=[]
def bad(name,change):
 p=copy.deepcopy(small);change(p);wrong.append(dict(name=name,n=p['n'],c=p['c'],derived=p['derived']));add(name,p,'generated',0,'wrong')
bad('wrong-no-empty',lambda p:p['derived'].pop())
bad('wrong-first-hint',lambda p:p['derived'][0].__setitem__(1,[len(p['initial'])]))
bad('wrong-first-sign',lambda p:p['derived'][0][0].__setitem__(0,-p['derived'][0][0][0]))
bad('wrong-empty-hints',lambda p:p['derived'][0].__setitem__(1,[]))
bad('wrong-last-hint',lambda p:p['derived'][-1][1].pop())
(D/'WRONG.json').write_text(json.dumps(wrong,separators=(',',':'))+'\n')
for g in ['small','big','wrong']:(D/f'PLAN-{g}.json').write_text(json.dumps([r for r in rows if r['group']==g],indent=2)+'\n')
(W/'PLAN.json').write_text(json.dumps(rows));print([(r['name'],r['start_bytes'],r['steps'])for r in rows])
