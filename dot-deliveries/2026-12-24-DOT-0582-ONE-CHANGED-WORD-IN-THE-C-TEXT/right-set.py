"""All bound final E3/E4 test starts, emitter baseline/patch comparison only."""
import sys,pathlib,json,hashlib,time,collections
q=pathlib.Path(sys.argv[1]);sys.path.insert(0,str(q/'tree/compiler/m2/machine'));import a1_emit
def items(ed):
 t=q/'tree/compiler/m2/editions'/f'E{ed}'/'tests'
 if ed==3:
  for p in sorted((t/'documents').glob('*.json')):yield p.name,p.read_bytes()
 else:
  a=(t/'starts.jsonl').read_bytes().split(b'\n')
  if a[-1]==b'':a.pop()
  for i,b in enumerate(a):yield str(i),b+b'\n'
def check(ed):
 for n,b in items(ed):
  h=hashlib.sha256(b).hexdigest()
  try:
   t,m=a1_emit.emit(b,'production');z=dict(name=n,raw_sha=h,status='emitted',text_sha=hashlib.sha256(t).hexdigest(),bytes=len(t),report_only=b'M1_INVALID; }' in t and b'if(!a1_step' not in t)
  except Exception as e:z=dict(name=n,raw_sha=h,status='no-text',reason=type(e).__name__)
  print(json.dumps(z,separators=(',',':')),flush=True)
if __name__=='__main__':check(int(sys.argv[2]))
