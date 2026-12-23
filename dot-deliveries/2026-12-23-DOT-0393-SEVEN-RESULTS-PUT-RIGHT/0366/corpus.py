import pathlib,json,sys,hashlib,argparse,re,collections
from capture import capture,strict_lines,sha
def main():
 p=argparse.ArgumentParser();p.add_argument('exe',type=pathlib.Path);p.add_argument('inputs',type=pathlib.Path);p.add_argument('out',type=pathlib.Path);p.add_argument('start',type=int);p.add_argument('end',type=int);a=p.parse_args()
 assert sha(a.exe.read_bytes())=='c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad'
 a.out.mkdir(exist_ok=True)
 for f in sorted(a.inputs.glob('*.json'))[a.start:a.end]:
  b=f.read_bytes();d=json.loads(b);key=d.get('fixture_key',d['batch']+'/'+d['start']);key+=('/'+d['reading']) if 'reading'in d else ''
  for obs in ('ordinary','linked-exact'):
   z,r,er=capture(a.exe.resolve(),b,key,obs);base=f.stem+'-'+obs
   (a.out/(base+'.jsonl')).write_bytes(r);(a.out/(base+'.stderr')).write_bytes(er)
   print(json.dumps({'fixture':f.stem,'observer':obs,'input_sha256':sha(b),**z},separators=(',',':')),flush=True)
if __name__=='__main__':main()
