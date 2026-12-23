import pathlib,sys,json,resource,copy,base64,lzma,hashlib,io
P=pathlib.Path(__file__).resolve().parent/'work';sys.path.insert(0,str(P))
from model import *
from controls import make_doc,defn
from native import records,normcall
resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30))
D=P.parents[1];orig=P.parent/'originals'
# Verify old native ledger against model signatures, no native execution.
pred={r['key']:r for r in map(json.loads,(orig/'PREDICTIONS.jsonl').open())};a=list(map(json.loads,(orig/'NATIVE.jsonl').open()));r0=list(map(json.loads,(D/'NATIVE-R0.jsonl').open()));final={}
for r in r0+a:final[r['key'],r['policy']]=r
for (k,p),r in final.items():
 z=pred[k][p]['base'];assert r['status']=='MATCH' and all(r[a]==z[a] for a in ('W','C','E','peak'))
 print('old-native-summary',k,p,r['status']) if False else None
print('archived-native-final',len(final),'old-match',sum(r['status']=='MATCH'for r in final.values()),'old-r0-attempts',len(r0),'old-r0-diff',sum(r['status']!='MATCH'for r in r0),'WCE',[sum(r[k]for r in final.values())for k in ('W','C','E')])
# Recheck exact raw archive bytes and parsed controls against regenerated model.
raw=lzma.decompress(base64.b64decode((D/'RAW-CONTROLS.xz.b64').read_bytes()));entries=json.loads(raw);manifest={r['path']:r for r in json.loads((D/'RAW-CONTROLS.json').read_text())['raw_manifest']};data={}
for r in entries:
 b=base64.b64decode(r['data']);m=manifest[r['path']];assert len(b)==m['bytes']==r['bytes'] and sha(b)==m['sha256']==r['sha256'];data[r['path']]=b
assert len(data)==len(manifest);print('raw-controls-hashes',len(data))
controls=json.loads((P/'CONTROLS-MODEL.json').read_text())
for q in controls:
 s=f"control-{q['key']}-{q['policy']}.stdout";r=records(io.BytesIO(data[s]));m=q['base'];assert all(r[k]==m[k]for k in ('W','C','E','peak','trace'))
print('ordinary-controls-trace',len(controls))
# New model cases
def call(n,t):return defn(['p'],'c',{'c':['call',t,['x']],'x':['local',n+'.p']})
def summary(d,n):
 rows={}
 for p in ('scope','last'):
  for arm in ('none','all','scc'):
   r=Model(d,p,arm).run();rows[p,arm]=r
 print(n,room_and_reads(d)[0],[(p,a,{k:r[k]for k in ('terminal','W','C','E','maxR','peak','need','jumps')})for(p,a),r in rows.items()])
 return rows
d=make_doc('infinite',2,{'main':call('main','f'),'f':call('f','g'),'g':call('g','f')})
for w in (20,200):
 d['grant'].update(W=w,C=1000,L=12);r=summary(d,'infinite-'+str(w))
 for p in ('scope','last'):
  assert r[p,'none']['terminal']['stop']=='live' and r[p,'none']['W']==8
  for arm in ('all','scc'):assert r[p,arm]['terminal']['stop']=='work' and r[p,arm]['W']==w
single=make_doc('single',2,{'main':defn(['p'],'x',{'x':['local','main.p']})});r=summary(single,'equal-peak')
for p in ('scope','last'):assert len({r[p,a]['peak']for a in ('none','all','scc')})==1
# cycle with one non-tail edge: g adds zero after f returns.
f=defn(['p'],'choose',{'choose':['case_of','test','order',[[1,'base'],[2,'c']],None],'test':['prim','compare',['x','zero']],'x':['local','f.p'],'zero':['literal','zero'],'base':['literal','zero'],'c':['call','g',['sub']],'sub':['prim','sub',['v','one']],'v':['local','f.p'],'one':['literal','one']})
g=defn(['p'],'sum',{'sum':['prim','add',['c','zero']],'c':['call','f',['x']],'x':['local','g.p'],'zero':['literal','zero']})
for n in (2,6,12):
 d=make_doc('mixed'+str(n),n,{'main':call('main','f'),'f':f,'g':g},{'one':1,'zero':0});r=summary(d,'mixed-'+str(n))
 for p in ('scope','last'):
  assert r[p,'none']['maxR']==r[p,'scc']['maxR'] and r[p,'all']['maxR']<r[p,'none']['maxR']
  assert all(r[p,a]['terminal']=={'result':0}for a in ('none','all','scc'))
# T flags static source: one call under repeated shared add child is not last.
sites={'leaf':['local','main.p']}
for i in range(40):sites['p'+str(i)]=['prim','add',['leaf'if i==0 else 'p'+str(i-1)]*2]
d=make_doc('shared',2,{'main':defn(['p'],'p39',sites)})
rooms,readsets,_=room_and_reads(d);assert len(readsets['main'])==41
print('shared-40',len(sites),'written sites',2**41-1,'unfolded occurrences, cached rooms',rooms,'T calls',Model(d).components())
# Repair shared identity proof algebra, finite controls including boundary g' > g.
for c in range(1,8):
 V=c;v=0;R=10;r=3;g=0;gp=c
 assert gp>g and v+r+gp<=V+R+g
print('shared-identity hand inequality',7,'cases; not actual shared-identity evaluator')
