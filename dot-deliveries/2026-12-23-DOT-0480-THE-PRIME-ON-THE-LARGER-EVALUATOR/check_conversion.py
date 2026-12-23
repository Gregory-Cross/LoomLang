import panel,make,json,pathlib,hashlib
D=pathlib.Path(__file__).resolve().parent;Q=D.parent
def pool_value(p,r):
 x=p[r]
 if isinstance(x,int):return x
 if x[0]=='tuple':return tuple(pool_value(p,i) for i in x[1])
 if x[0]=='case':return ('choice',x[1],x[2],x[3],pool_value(p,x[4]))
 raise ValueError(x)
rows=list(map(json.loads,open(D/'CONVERSION.jsonl')))
for z in rows:
 b=(Q/'starts'/f"{z['name']}-{z['form']}.json").read_bytes()
 assert hashlib.sha256(b).hexdigest()==z['input_sha256']
 d=json.loads(b)
 assert d['selection']==[d['program']['entry'],'entry',1]
 assert d['builtin_pool']==[]
 value=pool_value(d['pool'],d['admissions']['input'])
 n,rs=value
 want=panel.oracle(n,rs)
 assert json.loads(json.dumps(want))==z['expected']
 assert panel.Run(d).run()==want
 # Require every literal to resolve, not merely visited literals.
 for name,f in d['program']['definitions'].items():
  for site,s in f['sites'].items():
   if s[0]=='literal':pool_value(d['pool'],s[1])
print(len(rows),'independent normalized admitted input and literal checks PASS')
