# Usage: python3 -I -B plants.py COMPARE.py BY-HAND.jsonl RECORDS.jsonl.gz EXPECTED.jsonl DOCUMENT-FOLDER SCRATCH
# First makes the three known corrections, so that the comparison is clean, then plants one fault at a time.
import copy,gzip,hashlib,json,re,subprocess,sys
C,H,R,X,D,W=sys.argv[1:]
base=[json.loads(l) for l in open(H,encoding='utf8')]
def run(docs,rec=R,exp=X):
    p=W+'/plant.jsonl';open(p,'w',encoding='utf8').write(''.join(json.dumps(d,ensure_ascii=False)+'\n' for d in docs))
    r=subprocess.run([sys.executable,'-I','-B',C,p,rec,exp,D],capture_output=True,text=True);return r.returncode,r.stdout.strip().splitlines(),r.stderr.strip().splitlines()
def at(o,path):
    for k in path: o=o[k]
    return o
def put(docs,i,path,new):
    d=copy.deepcopy(docs);at(d[i],path[:-1])[path[-1]]=new;return d
ok=put(put(put(base,1,['lines',15,'origins'],[5,6,9]),4,['lines',4,'origins'],[3]),5,['lines',4,'origins'],[3])
r=run(ok);print('corrected set: exit',r[0],'|',r[1][-1]);assert r[0]==0
P=[('price of an add',1,['lines',3,'request'],[25,2]),('balance after a tuple',1,['lines',15,'after'],[42,86]),('name of a formed value',1,['lines',14,'value'],'formed 2'),
('prefix of a let',1,['lines',4,'bound_at_prefix'],3),('order of the accesses',1,['projection','accesses'],'H N S1'),('waiting frames of a stop',2,['stop','frames'],None),('activation of the callee',3,['lines',3,'activation'],1),
('scheduled boundary',4,['stop','after'],'hold'),('outstanding at the hold',5,['stop','outstanding'],[28,0]),('visit of a repeated operand',5,['lines',11,'visit'],1),('coverage in the manifest',6,['context','coverage'],'f=coverage-unestablished'),
('deficit',7,['lines',2,'deficits'],[1,0]),('axis of a cut',8,['projection','content'],'construction'),('failing position of a head',9,['lines',5,'rejected',1,'failing_position'],2),('sample',9,['projection','selected_debit'],[0,0])]
bad=0
for n,i,p,v in P:
    assert at(ok[i],p)!=v;r=run(put(ok,i,p,v));bad+=r[0]==0
    print('hand:',n,'| exit',r[0],'|',r[1][-1])
d=copy.deepcopy(ok);d[9]['lines'].insert(6,d[9]['lines'][5]);r=run(d);bad+=r[0]==0;print('hand: one line too many | exit',r[0],'|',r[1][-1])
# the same on the side of the record: change one place in one stream, with and without a new digest
rec=[json.loads(l) for l in gzip.open(R,'rt',encoding='utf8')]
for n,name,a,b in(('settled balance','stop-hold-at-sub','"settled":[981,96]','"settled":[980,96]'),('reason of a head','a-failure-after-two-rejected-heads-names-three-arguments','"reason":"non-case"','"reason":"different-tag"'),
  ('witness','the-entry-is-written-second','"commit_ordinal":2','"commit_ordinal":1')):
    q=[list(x) for x in rec];k=next(j for j,x in enumerate(q) if x[0]==name and x[1]=='linked-exact');assert a in q[k][2];old=hashlib.sha256(q[k][2].encode()).hexdigest();q[k][2]=q[k][2].replace(a,b)
    rp=W+'/plant.gz';gzip.open(rp,'wt',encoding='utf8').write(''.join(json.dumps(x)+'\n' for x in q))
    r=run(ok,rp);print('record:',n,'| old digest | exit',r[0],'|',r[2][-1]);bad+=r[0]==0
    xp=W+'/plant-expected.jsonl';open(xp,'w',encoding='utf8').write(open(X,encoding='utf8').read().replace(old,hashlib.sha256(q[k][2].encode()).hexdigest()))
    r=run(ok,rp,xp);print('record:',n,'| new digest | exit',r[0],'|',r[1][-1]);bad+=r[0]==0
print('plants not seen:',bad);sys.exit(bad>0)
