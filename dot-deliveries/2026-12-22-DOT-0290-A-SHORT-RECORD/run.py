import json,copy
from pathlib import Path
from wire import canon,decode,digest,state_hash
import model,checker
P=Path('.')
def S(name,ops,grant=(128,32),selection=1,stop=None,observer='linked-exact'):
    return dict(name=name,input=3,ops=[['entry']]+ops,grant=list(grant),select=selection,stop=stop,observer=observer)
starts=[
 S('01-entry-return',[],selection=0,observer='ordinary'),
 S('02-add',[['literal',5],['add',1,2]],selection=2),
 S('03-sub',[['local',1],['literal',7],['sub',2,3]],selection=3),
 S('04-tuple-get-length',[['tuple',1,1],['literal',1],['get',2,3],['length',2]],selection=3),
 S('05-work-entry',[],grant=(0,0),selection=0),
 S('06-construction',[['tuple',1,1]],grant=(20,2)),
 S('07-before-quote',[['literal',6],['add',1,2]],stop=[2,'before-quote'],selection=1),
 S('08-hold',[['tuple',1,1]],stop=[1,'hold']),
 S('09-commit',[['tuple',1,1]],stop=[1,'commit']),
 S('10-unmatched',[['unmatched',1]],selection=1)]
expect_end=['return','return','return','return','cut','cut','stop','stop','stop','failure']
pack=[];table=[];total=0;pieces=0;replayed=0
for s,e in zip(starts,expect_end):
    rec,states=model.full(s);summary=[canon(x) for x in model.make_short(s,rec,states)]
    segs,end=checker.metadata(s,summary)
    assert end['projection']['end']['kind']==e
    assert checker.check_full(s,summary,rec)==len(rec)
    for j,(seg,_,_) in enumerate(segs):
        m=seg['meta'];replayed+=m['hi']-m['lo']
        assert checker.verify_piece(s,summary,j,rec[m['lo']:m['hi']])==(m['lo'],m['hi'])
    total+=len(rec);pieces+=len(segs)
    plain=b''.join(rec);summ=b''.join(summary)
    pack.append(dict(start=s,full=[decode(x) for x in rec],short=[decode(x) for x in summary]))
    table.append(dict(name=s['name'],lines=len(rec),segments=len(segs),full_bytes=len(plain),short_bytes=len(summ),projection=end['projection']))
assert total<=200 and replayed<=200
# Eight isolated toy controls; reject if the declared received evidence mismatches.
s=starts[3];records,states=model.full(s);summary=[canon(x) for x in model.make_short(s,records,states)]
segs,_=checker.metadata(s,summary);last=segs[-1][0]['meta'];lo,hi=last['lo'],last['hi']
def fails(fn):
    try:fn()
    except (AssertionError,ValueError,KeyError,TypeError,IndexError):return True
    return False
def change(line,k,v):
    a=decode(line);a[k]=v;return canon(a)
controls=[]
def reject(name,fn):
    assert fails(fn),name;controls.append(dict(name=name,result='refused'))
t=copy.deepcopy(s);t['grant'][0]+=1
reject('wrong independently expected start',lambda:checker.verify_piece(t,summary,0,records[:3]))
p=list(records[:3]);p[1]=change(p[1],'index',99)
reject('one supplied record field',lambda:checker.verify_piece(s,summary,0,p))
reject('swapped supplied record order',lambda:checker.verify_piece(s,summary,0,[records[1],records[0],records[2]]))
reject('one missing supplied record',lambda:checker.verify_piece(s,summary,0,records[:2]))
u=list(summary);cp=decode(u[3]);cp['state']['pc']+=1;u[3]=canon(cp)
reject('changed checkpoint state',lambda:checker.verify_piece(s,u,0,records[:3]))
u=list(summary);seg=decode(u[2]);seg['meta']['hi']+=1;u[2]=canon(seg)
reject('changed interval coordinate',lambda:checker.verify_piece(s,u,0,records[:3]))
u=list(summary);end=decode(u[-1]);end['projection']['paid']+=1;u[-1]=canon(end)
reject('changed final tally',lambda:checker.verify_piece(s,u,0,records[:3]))
# Selected piece checker receives only selected bytes; cannot see other data.
p=list(records);p[1]=change(p[1],'index',98)
assert checker.verify_piece(s,summary,len(segs)-1,p[lo:hi])==(lo,hi)
assert fails(lambda:checker.check_full(s,summary,p))
controls.append(dict(name='changed unprovided other piece',result='not observable in chosen-piece check; full supplied comparison refuses'))
for name,rows in [('TOY-RUNS.jsonl',pack),('RUN-RESULTS.jsonl',table),('CONTROLS.jsonl',controls)]:
    (P/name).write_bytes(b''.join(canon(x) for x in rows))
print('runs',len(starts),'full lines',total,'pieces',pieces,'selected replay rows',replayed)
for t in table:print(t['name'],t['lines'],t['segments'],t['full_bytes'],t['short_bytes'],t['projection'])
print('controls',controls)
print('full bytes',sum(x['full_bytes'] for x in table),'short bytes',sum(x['short_bytes'] for x in table))
