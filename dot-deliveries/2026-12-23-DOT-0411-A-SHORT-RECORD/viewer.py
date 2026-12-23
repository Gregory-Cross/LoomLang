"""Read a complete short head and standalone short line; print the old object, not a verdict."""
import sys,json
from decode import readhead,decode
h=readhead(open(sys.argv[1],'rb').read())
r=decode(open(sys.argv[2],'rb').read(),h)
v=json.loads(r)
print(json.dumps(v,ensure_ascii=False,indent=2))
