from pathlib import Path
import json,hashlib,copy
q=Path(__file__).resolve().parent.parent;old=next((q/'inputs/dot-deliveries').glob('*0510*'))/'second-set';p=q/'delivery/contrib/documents';p.mkdir(parents=True,exist_ok=True)
rows=[]
# carry with same local twice, avoid duplicate pool contents
base=json.loads((old/'documents/compare-80.json').read_text())
def put(d,why):
 b=(json.dumps(d,separators=(',',':'))+'\n').encode();name=d['start'];(p/(name+'.json')).write_bytes(b);rows.append(dict(name=name,document_sha256=hashlib.sha256(b).hexdigest(),reason=why))
for n in (67,80):
 d=copy.deepcopy(base);d['start']=f'carry-{n}';d['pool']={'a':1<<(n-1)};d['program']['definitions']['d']['sites']={'a':['local','d.p'],'b':['local','d.p'],'r':['prim','add',['a','b']]};d['grant']={'W':1000000,'C':1000000};put(d,'Equal high-bit operands force the final carry.')
for n in (500,1001,50000):
 d=copy.deepcopy(base);d['start']=f'counter-{n}';d['pool']={'a':n,'zero':0,'one':1};d['grant']={'W':1000000000,'C':1000000000};d['program']['definitions']['d']['sites']={'a':['local','d.p'],'z':['literal','zero'],'test':['prim','compare',['a','z']],'done':['literal','zero'],'b':['local','d.p'],'one':['literal','one'],'dec':['prim','sub',['b','one']],'again':['call','d',['dec']],'root':['case_of','test','order',[[1,'done']],'again']};d['program']['definitions']['d']['root']='root';d['selection']=['d','test',1]
 put(d,'Tail-decrement countdown; two formations per positive iteration, terminal compare. Exercises name/activation counter boundaries, potentially very long streamed capture.')
# actual high index must have width guard pass: tuples near 256/65536 would be huge; use pool tuples of repeated references, distinct sentinel at zero and final.
for n in (257,65537):
 d=copy.deepcopy(base);d['start']=f'counter-index-{n}';d['pool']={'a':['tuple',['v']*(n-1)+['w']],'v':7,'w':8,'i':n-1};d['program']['definitions']['d']['sites']={'a':['local','d.p'],'i':['literal','i'],'r':['get','a','i']};d['grant']={'W':1000000,'C':1000000};put(d,'High index has matching arity width; distinguish integer rollover from width-guard skip.')
# case payload and wrong-kind length; additional survivors
for op in ('case','length','sub','compare','add-work'):
 d=copy.deepcopy(base);d['start']='wide-'+op;d['pool']={'a':1<<66,'b':0};d['grant']={'W':1000000,'C':1000000}
 if op=='case':d['program']['definitions']['d']['sites']={'a':['local','d.p'],'r':['case','truth',1,'a']}
 elif op=='length':d['program']['definitions']['d']['sites']={'a':['local','d.p'],'r':['length','a']}
 elif op in ('sub','compare'):d['program']['definitions']['d']['sites']={'a':['literal','b'],'b':['local','d.p'],'r':['prim',op,['a','b']]}
 else:d['grant']={'W':3,'C':1};d['program']['definitions']['d']['sites']={'a':['local','d.p'],'b':['literal','b'],'r':['prim','add',['a','b']]}
 put(d,'Bounded proposed survivor trigger: width 67 in operation '+op+'.')
(q/'delivery/EXTRAS.json').write_text(json.dumps(rows,indent=2)+'\n')
