"""Derive evidence sizes from the fixed enumeration without a new run."""
import json,sys
r=json.load(open(sys.argv[1]))['all']
def bits(a):return max(1,a.bit_length())
def payload(v):return bits(v['s'])+sum(bits(a) for row in v['rows'] for a in row)
def js(v):return len(json.dumps(dict(a0=v['s'],period=v['rows']),separators=(',',':')).encode())
res={}
for name,f in [('binary_natural_payload_bits',payload),('compact_json_evidence_bytes',js)]:
 m=max(map(f,r));res[name]=dict(maximum=m,d=[v['d'] for v in r if f(v)==m],tied_longest_rows=[{'d':v['d'],'size':f(v)} for v in r if v['d'] in (919,991)])
print(json.dumps(res,indent=2))
