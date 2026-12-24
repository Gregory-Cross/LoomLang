import json,copy,hashlib,pathlib
q=pathlib.Path(__file__).resolve().parents[1]; out=q/'work/threshold';out.mkdir(exist_ok=True)
p=q/'delivery/contrib/second-set/documents/counter-500.json';base=json.loads(p.read_bytes())
rows=[]
def put(name,d,why):
 d['start']=name; d['grant']={'W':1000000000,'C':1000000000}; b=(json.dumps(d,separators=(',',':'))+'\n').encode()
 (out/(name+'.json')).write_bytes(b);rows.append(dict(name=name,sha256=hashlib.sha256(b).hexdigest(),bytes=len(b),why=why))
def mult(n,k,name):
 d=copy.deepcopy(base); d['pool']['a']=n;sites=d['program']['definitions']['d']['sites'];sites['again']=['call','d',['dec']]
 empties=['e'+str(i) for i in range(k)]
 for e in empties:sites[e]=['tuple',[]]
 sites['pack']=['tuple',empties]; sites['then']=['let','pack','again']; sites['root'][-1]='then'
 put(name,d,f'{n} positive countdown steps; {k} distinct fresh empty-tuple sites, one parent tuple, compare and sub; expected {n*(k+3)+1} formations if complete')
mult(2,8,'wide-control-2x8')
mult(10001,8,'wide-counter-10001x8')
mult(3000,32,'wide-counter-3000x32')
# Wide direct tuple target: enough child formations without recursion.
# A large pending list and admission may stop before it; no shortcut claim.
d=copy.deepcopy(base);d['pool']={'a':2};sites={f'e{i}':['tuple',[]] for i in range(100001)};sites['r']=['tuple',list(sites)];d['program']['definitions']['d']['sites']=sites;d['program']['definitions']['d']['root']='r';d['selection']=['d','entry',1]
put('wide-direct-100001',d,'100001 distinct empty tuple children plus final tuple; likely high admission/record overhead')
(q/'delivery/THRESHOLD-FREEZE.json').write_text(json.dumps(rows,indent=2)+'\n')
print(rows)
