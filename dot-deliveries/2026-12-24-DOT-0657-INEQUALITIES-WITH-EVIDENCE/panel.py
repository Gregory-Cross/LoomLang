import json,sys,pathlib,hashlib
from generate657 import D,start
from finder import check,find_small
W=pathlib.Path(sys.argv[2]);(W/'starts').mkdir(parents=True,exist_ok=True)
hand=json.loads((D/'HAND.json').read_text());wrong=json.loads((D/'WRONG.json').read_text());by={r['id']:r for r in hand};rows=[]
def add(name,s,tag,w,d,expected,group):
 n,B,Dn,rels=s['n'],s['B'],s['D'],s['relations'];assert check(n,B,Dn,rels,tag,w,d)==expected,(name,s,tag,w,d,expected)
 doc=start(name,n,B,Dn,rels,tag,w,d);raw=(json.dumps(doc,separators=(',',':'),ensure_ascii=False)+'\n').encode();(W/'starts'/f'{name}.json').write_bytes(raw)
 rows.append(dict(name=name,n=n,m=len(B),B=B,D=Dn,relations=rels,tag=tag,w=w,d=d,group=group,expected=str(expected),start_sha=hashlib.sha256(raw).hexdigest(),observers=['ordinary']))
# frozen hand evidence and independent finite educational finder results
for s in hand:add('hand-'+s['id'],s,s['tag'],s['w'],s['d'],s['tag'],'hand')
for r in wrong:add('wrong-'+r['id'],by[r['ref']],r['tag'],r['w'],r['d'],0,'wrong')
for n in (3,6,12):
 A=[[n+3+i if i==j else (-1 if (i+j)%2 else 1)for j in range(n)]for i in range(n)]
 w=list(range(1,n+1));rels=[i%3 for i in range(n)];B=[a+[sum(x*y for x,y in zip(a,w))+(1 if r==1 else 0)]for a,r in zip(A,rels)]
 s=dict(n=n,B=B,D=1,relations=rels);add('price-'+str(n),s,1,w,1,1,'price')
# selected optimum: max 2x+y, x+y<=4,x<=3,x>=0,y>=0, optimum 7
s=dict(n=2,B=[[1,1,4],[1,0,3],[-1,0,0],[0,-1,0]],D=1,relations=[0,0,0,0]);add('best-point',s,1,[3,1],1,1,'best');s2={**s,'B':s['B']+[[-2,-1,-7]],'relations':s['relations']+[1]};add('best-no-improvement',s2,2,[1,1,0,0,1],1,2,'best');add('best-wrong-weights',s2,2,[1,0,0,0,1],1,0,'best')
for group in ('hand','wrong','price','best'):
 (D/f'PLAN-{group}.json').write_text(json.dumps([x for x in rows if x['group']==group],indent=2)+'\n')
(W/'PLAN.json').write_text(json.dumps(rows));print(len(rows),'starts')
for s in hand:
 f=find_small(s['n'],s['B'],s['D'],s['relations']);assert f and f[0]==s['tag'];print(s['id'],f)
