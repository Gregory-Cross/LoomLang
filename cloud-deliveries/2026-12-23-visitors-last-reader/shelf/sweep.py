"""Every work allowance from 0 to the price of the run, for small programs of the shelf: run.py must name the stop that the evaluator wrote.
usage: python3 sweep.py CLONE EVALUATOR [RECORDS_OUT]"""
import importlib.util,json,pathlib,subprocess,sys,collections
from concurrent.futures import ThreadPoolExecutor
sys.dont_write_bytecode=True;C=pathlib.Path(sys.argv[1]);s=importlib.util.spec_from_file_location('r',C/'examples/run.py');r=importlib.util.module_from_spec(s);s.loader.exec_module(r)
kinds={x['name']:x['kind'] for x in json.loads((C/'examples/catalogue.json').read_text())};jobs=[]
for n,data in (('02-larger-number',2),('03-recursive-sum',3),('04-tuple-sum',[2,5,2]),('05-first-rule',{'case':'option','number':1,'payload':7}),('06-check-a-double',[6,3]),('07-exact-difference',[5,3]),('07-exact-difference',[3,5])):
    t=json.loads((C/'examples'/n/'program.json').read_text());jobs+=[(n,t,data,W) for W in range(0,331 if n[:2]=='04' else 281 if n[:2]=='03' else 90)]
def go(j):
    n,t,data,W=j;doc,b,_=r.make_start(t,kinds[n],{'data':data,'grant':{'W':W,'C':200}})
    o=subprocess.run([sys.argv[2],doc['batch']+'/'+doc['start'],'ordinary','program-stdin',str(len(b))],input=b,capture_output=True).stdout
    if len(sys.argv)>3:(pathlib.Path(sys.argv[3])/f'{n[:2]}-{W}-{str(data)[1]if len(str(data))>1 else 0}.jsonl').write_bytes(o)
    truth=json.loads(o.splitlines()[-1])['projection']
    try:end,paid,_=r.observe(o,doc)
    except ValueError as e:return n,'NOT: '+str(e)
    return n,'as recorded' if all(truth[k]==v for k,v in end.items()) and sum(paid[:1])<=W else 'NOT the same ending'
with ThreadPoolExecutor(3) as x:H=collections.Counter(x.map(go,jobs))
for k in sorted(H):print(*k,H[k])
sys.exit(any('NOT' in k[1] for k in H))
