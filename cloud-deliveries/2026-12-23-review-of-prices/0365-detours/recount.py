"""Recount of 0365 from its data files alone. usage: recount.py DELIVERY [--plant]"""
import csv,json,sys,gzip,base64,collections as C,pathlib
D=pathlib.Path(sys.argv[1]);plant='--plant' in sys.argv;bad=[]
def ck(n,a,b):
    ok=a==b;print('ok  ' if ok else 'FAIL',n,'' if ok else 'differs');ok or bad.append(n)
raw=gzip.decompress(base64.b64decode((D/'SITE-COUNTS-00.gz.b64').read_text())).decode().splitlines()
R=[dict(zip(raw[0].split('\t'),l.split('\t'))) for l in raw[1:]]
for r in R: r['v']=[int(r[k]) for k in 'WCE']
if plant: R[1000]['v'][0]+=1
T=lambda f:[l.split('\t') for l in (D/f).read_text().splitlines()][1:]
def agg(f,rs=None):
    o=C.defaultdict(lambda:[0,0,0])
    for r in rs or R:
        for i in range(3):o[f(r)][i]+=r['v'][i]
    return dict(o)
P=[json.loads(l) for l in (D/'PROGRAMS.jsonl').open()]
s=agg(lambda r:(r['card'],r['key']))
ck('40 starts: site sums = price = historic',[s[p['card'],p['key']]for p in P],[p['price']for p in P])
ck('native = price',[p['prior_native']for p in P],[p['price']for p in P])
ck('grand total',agg(lambda r:0)[0],[731802,56667,136141])
ck('ROWS.tsv',agg(lambda r:r['row']),{r[0]:list(map(int,r[1:]))for r in T('ROWS.tsv')})
calls=C.Counter()
for p in P: calls.update(p['calls'])
ck('call events + 40 entries = activations',agg(lambda r:r['row'])['call.ordinary'][2]+40,sum(calls.values()))
# category of a definition, or of a residual site: taken from DEFINITION-COST, then recomposed
dc={};[dc.__setitem__(tuple(r[:3]),list(map(int,r[3:]))) for r in T('DEFINITION-COST.tsv')]
t=C.defaultdict(lambda:[0,0,0])
for (c,d,k),v in dc.items():
    for i in range(3):t[c,d][i]+=v[i]
ck('DEFINITION-COST per definition',dict(t),agg(lambda r:(r['card'],r['definition'])))
b=C.defaultdict(lambda:[0,0,0]);b2=C.defaultdict(lambda:[0,0,0])
for (c,d,k),v in dc.items():
    for i in range(3):b[k][i]+=v[i]
for r in T('START-BUCKETS.tsv'):
    for i in range(3):b2[r[2]][i]+=int(r[3+i])
B={r[0]:list(map(int,r[1:]))for r in T('BUCKETS.tsv')}
ck('BUCKETS from definitions',dict(b),B);ck('BUCKETS from starts',dict(b2),B)
st=json.loads((D/'STATIC.json').read_text()).values()
ck('graphs, defs, sites, lines',[len(st)]+[sum(x[k]for x in st)for k in('definitions','sites','logical_lines')],[11,301,11954,12255])
ck('ops and categories each sum to sites',[(sum(x['ops'].values()),sum(x['categories'].values()))for x in st],[(x['sites'],)*2 for x in st])
# E3-b: every site row must have a price the table can give (per event, for rows whose W does not depend on width)
w={'local.read':1,'literal.read':1,'call.ordinary':1,'top.entry':1}
ck('unit rows cost E',[r for r in R if r['row'] in w and r['v']!=[r['v'][2],0,r['v'][2]]],[])
ck('compare builds 2',[r for r in R if r['row'].startswith('compare') and r['v'][1]!=2*r['v'][2]],[])
ck('tuple W-C = sum of field heights >= 0',[r for r in R if r['row']=='tuple.form' and r['v'][0]<r['v'][1]],[])
ck('length W-C = E',[r for r in R if r['row']=='length.tuple' and r['v'][0]-r['v'][1]!=r['v'][2]],[])
W=[json.loads(l)for l in (D/'REWRITE-CASES.jsonl').open()]
S=lambda k:[sum(x[k][i]for x in W)for i in range(3)]
ck('462 products: removed, added, hypothetical',[sum(x['multiplications']for x in W),S('removed'),S('added'),S('hypothetical')],[462,[244234,23085,29135],[35976,2251,462],[523544,35833,107468]])
ck('462 = activations of 0353 mul + all nmul',sum(x['multiplications']for x in W),sum(p['calls'].get('mul',0)for p in P if p['card']=='0353')+calls['nmul'])
bit=lambda n:max(1,n.bit_length())
def new(x,y):
    a,b=bit(x),bit(y);p=bit(2*(a+b+2));return [4*(a+b)+8*p+2*a*b,bit(x*y),1]
for x in W:
    if x['multiply']:
        ck('mul price '+x['key'],[new(m['x'],m['y'])for m in x['multiply']],[m['new']for m in x['multiply']])
        for k,f in(('old','removed'),('new','added')):ck(f+' '+x['key'],[sum(m[k][i]for m in x['multiply'])for i in range(3)],x[f])
print('FAILED' if bad else 'ALL OK',bad)
print('--- robustness, W')
cb=C.Counter()
for (c,d,k),v in dc.items():cb[c,k]+=v[0]
cards=sorted({c for c,_ in cb});kinds=sorted(B,key=lambda k:-B[k][0])
def line(n,keep):print(f'{n:22}',{k.split('/')[0].split()[0]:sum(cb[c,k]for c in keep)for k in kinds})
line('all',cards)
for c in cards:line('without '+c,[x for x in cards if x!=c])
for c in cards:line('only '+c,[c])
sv={c:[sum(x['removed'][0]-x['added'][0]for x in W if x['card']==c),sum(x['price'][0]for x in W if x['card']==c)]for c in cards}
print('saving W, price W, %',{c:v+[round(100*v[0]/v[1],1)]for c,v in sv.items()})
q=lambda cs:round(100*sum(sv[c][0]for c in cs)/sum(sv[c][1]for c in cs),1)
print('saving % all',q(cards),'without 0353',q([c for c in cards if c!='0353']))
ps=[(x['card'],x['key'],x['multiplications'],round(100*(x['removed'][0]-x['added'][0])/x['price'][0],1),x['removed'][0]-x['added'][0])for x in W]
pc=sorted(p[3]for p in ps);print('per start saving %: median',(pc[19]+pc[20])/2,'starts without any product',sum(p[2]==0 for p in ps));print(ps)
cmpdefs={d for (c,d,k)in dc if k.startswith('comparison')}
x=agg(lambda r:r['row'].split('.')[0],[r for r in R if r['definition'] in cmpdefs]);print('inside the comparison bucket',x)
print('calls to these definitions',sum(calls[d]for d in cmpdefs))
print('activations of recursive etc.: self calls are residual only; bridge activations',calls['bridge'],calls['f_bridge'],calls['identity'])
