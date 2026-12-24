"""Only public compare summaries; departure fields retained privately."""
import sys,json,collections,pathlib
p=pathlib.Path(sys.argv[1]);out=pathlib.Path(sys.argv[2]);counts=collections.Counter();fields=collections.Counter();part=0;b=bytearray()
for l in p.open():
 d=json.loads(l);counts[d['verdict']]+=1
 z=d.pop('departure',None)
 if z:
  for k in z['fields']:fields[k]+=1
 raw=(json.dumps(d,separators=(',',':'))+'\n').encode()
 if len(b)+len(raw)>85000:
  part+=1;(out.parent/(out.name+f'-{part:03}.jsonl')).write_bytes(b);b=bytearray()
 b.extend(raw)
if b:
 part+=1;(out.parent/(out.name+f'-{part:03}.jsonl')).write_bytes(b)
(out.parent/(out.name+'-SUMMARY.json')).write_text(json.dumps({'counts':counts,'aggregate_departure_fields':fields,'parts':part},indent=2)+'\n')
