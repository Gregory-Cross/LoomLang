"""Transport and public semantic faults; derived from stand-in, no oracle lookup."""
import sys,json
from standin import evaluate
args=sys.argv[1:];kind=args.pop(0);other=args.pop(0) if kind=='other-case' else None;linked='--linked-exact' in args;path=[x for x in args if x!='--linked-exact'][0]
x=evaluate(json.load(open(path,encoding='utf8')),linked)
if kind=='other-case':
    x=evaluate(json.load(open(other,encoding='utf8')),linked)
if kind=='wrong-price':x['paid']['work']+=1
s=json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'))
if kind=='no-line':sys.exit(0)
if kind=='leading-zero':s=s.replace('"result":116','"result":0116')
print(s)
if kind=='two-lines':print(s)
if kind=='crash':sys.exit(9)
