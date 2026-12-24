import pathlib,json,hashlib,sys,copy,itertools
from generate660 import start,D
W=pathlib.Path(sys.argv[1]);(W/'starts').mkdir(parents=True,exist_ok=True)
ex=json.loads((D/'EXAMPLES.json').read_text());by={r['name']:r for r in ex};prices=json.loads((D/'PRICE-CASES.json').read_text())
# Separate mathematical truth/reference audit, signed set model rather than bitmask program.
def check(s):
 n=s['n'];ini=s['initial'];ds=s['derived'];table=list(ini)
 if not ds or ds[-1][0]!=[] or any(l==0 or abs(l)>n for c in ini+[d[0]for d in ds]for l in c):return 0
 for target,hints in ds:
  known={-l for l in target};ok=False
  for pos,h in enumerate(hints):
   if not 0<=h<len(table):return 0
   c=table[h]
   if any(l in known for l in c):return 0
   u=[l for l in c if -l not in known]
   if not u:
    if pos!=len(hints)-1:return 0
    ok=True;break
   if len(u)!=1:return 0
   known.add(u[0])
  if not ok:return 0
  table.append(target)
 return 1

def models(s):
 n=s['n'];count=0
 for vals in itertools.product([False,True],repeat=n):
  if all(any(vals[abs(l)-1]==(l>0)for l in c)for c in s['initial']):count+=1
 return count

wrong=[]
def bad(name,base,change):
 s=copy.deepcopy(by[base]);s['name']=name;change(s);assert check(s)==0,name;wrong.append(s)
bad('wrong-hint','two-literal-disjunction',lambda s:s['derived'][0].__setitem__(1,[0,2]))
bad('missing-hint','two-literal-disjunction',lambda s:s['derived'][0].__setitem__(1,[0]))
bad('wrong-sign','two-literal-disjunction',lambda s:s['derived'][0].__setitem__(0,[-2]))
bad('no-empty','two-literal-disjunction',lambda s:s['derived'].pop())
bad('self-hint','opposing-units',lambda s:s['derived'][0].__setitem__(1,[2,1]))
bad('trailing-hint','opposing-units',lambda s:s['derived'][0][1].append(0))
bad('empty-hints','opposing-units',lambda s:s['derived'][0].__setitem__(1,[]))
bad('open-hint-order','two-literal-disjunction',lambda s:s['derived'][0].__setitem__(1,[2,0,1]))
bad('literal-outside-n','two-literal-disjunction',lambda s:s['derived'][0].__setitem__(0,[3]))
bad('omitted-original-clause','two-literal-disjunction',lambda s:(s['initial'].pop(),s['derived'][1].__setitem__(1,[2])))
(D/'WRONG.json').write_text(json.dumps(wrong,separators=(',',':'))+'\n')
rows=[]
for group,ss,want in [('examples',ex,1),('wrong',wrong,0),('price',prices,1)]:
 for s in ss:
  got=check(s);assert got==want,(s['name'],got,want)
  name=s['name'];doc=start(name,s['n'],s['initial'],s['derived']);raw=(json.dumps(doc,separators=(',',':'),ensure_ascii=False)+'\n').encode();(W/'starts'/f'{name}.json').write_bytes(raw)
  numsteps=len(s['derived']);table=s['initial']+[d[0] for d in s['derived']];literal_visits=sum(len(d[0])+sum(len(table[j])for j in d[1] if 0<=j<len(table))for d in s['derived']);rows.append(dict(name=name,n=s['n'],initial=len(s['initial']),derived=numsteps,hint_literals=literal_visits,group=group,expected=str(want),start_sha=hashlib.sha256(raw).hexdigest(),observers=['ordinary']))
for group in ('examples','wrong','price'):(D/f'PLAN-{group}.json').write_text(json.dumps([r for r in rows if r['group']==group],indent=2)+'\n')
(W/'PLAN.json').write_text(json.dumps(rows));print('model',len(rows),'expected returns checked')
for s in ex:
 c=models(s);assert c==0;print(s['name'],'assignments',2**s['n'],'models',c,'RUP additions',len(s['derived']))
