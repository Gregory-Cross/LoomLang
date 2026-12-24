import sys,pathlib,json,importlib.util,hashlib,copy
q=pathlib.Path(sys.argv[1]);sys.path[:0]=[str(q/'delivery/independent'),str(q/'tree/compiler/m2/machine')]
from rule_reader import parse
from canonical_writer import write
import a1_emit
spec=importlib.util.spec_from_file_location('plan_interface',q/'delivery/plan-interface.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
p=next((q/'inputs/dot-deliveries').glob('*0582*/STARTS.json'))
for d in json.loads(p.read_text()):
 def emit(x):return a1_emit.emit(json.dumps(x,ensure_ascii=False,separators=(',',':')).encode(),'production')[0]
 c=emit(d);plan,_=m.verified_plan(d,parse(c));expected=write(plan);assert c==expected
 for axis in ('W','C'):
  z=copy.deepcopy(d);z['grant'][axis]*=2;actual=emit(z);p2,_=m.verified_plan(z,parse(actual))
  print(json.dumps(dict(name=d['start'],control=axis,exact=expected==actual==write(p2),sha=hashlib.sha256(actual).hexdigest(),bytes=len(actual))))
