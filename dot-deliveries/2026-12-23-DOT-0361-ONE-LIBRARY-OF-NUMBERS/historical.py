import pathlib,sys,json,base64,gzip,hashlib
q=pathlib.Path(sys.argv[1]);d=q/'delivery';p=next((q/'inputs').rglob('2026-12-23-DOT-0332-INTEGERS-AND-FRACTIONS-CORRECTED'));sys.path.insert(0,str(p))
import library as lib
sys.setrecursionlimit(30000)
doc=json.loads((d/'LIBRARY.json').read_text());cache={}
def run(kind,v,cmd):
 if v=='F':g=doc;entry='main' if kind=='integer' else 'frac_z_main'
 else:
  key=(kind,v);g=cache.setdefault(key,json.loads((p/f'{kind}-{v}.json').read_text())) if key not in cache else cache[key]
  entry='main'
 m=lib.Meter(g);m.cap=500000;m.pay('entry',1,0);out=m.call(entry,[cmd])
 return lib.display(out),[m.W,m.C,m.E]
a=next(x for x in json.loads((p/'ARCHIVES.json').read_text()) if x['name']=='historical-repriced.jsonl');data=b''.join(base64.b64decode((p/x['path']).read_bytes()) for x in a['parts']);assert hashlib.sha256(data).hexdigest()==a['compressed_sha256']
raw=gzip.decompress(data);assert hashlib.sha256(raw).hexdigest()==a['uncompressed_sha256']
for row in map(json.loads,raw.splitlines()):
 kind,op=row['kind'],row['op']
 if kind=='integer':
  args=row['args'];payload=args[0] if op=='fromnat' else lib.z(args[0]) if op in ('neg','size') else tuple(map(lib.z,args))
 else:payload=lib.unpack(row['payload'])
 cmd=lib.command(kind,op,payload)
 for v,price in row['prices'].items():
  out,actual=run(kind,v,cmd);print(json.dumps(dict(key=row['key'],kind=kind,variant=v,actual=actual,exact=actual==price),ensure_ascii=False))
for f in sorted((p/'reader').glob('MODEL-*.jsonl')):
 for row in map(json.loads,f.read_text().splitlines()):
  out,actual=run(row['kind'],'F',lib.unpack(row['cmd']));expected=[row['W'],row['C'],row['E']]
  print(json.dumps(dict(key=row['key'],kind=row['kind'],variant='reader',actual=actual,exact=(str(out)==str(row['expected'])) and actual==expected),ensure_ascii=False))
