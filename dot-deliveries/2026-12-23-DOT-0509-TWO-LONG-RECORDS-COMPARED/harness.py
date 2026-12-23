"""Linux comparator core harness. No Windows attestation manufactured.
Run with bound input root; summary only, no output bytes stored.
"""
import sys,pathlib,json,hashlib,io,threading,time,subprocess,resource,types,importlib,fcntl
resource.setrlimit(resource.RLIMIT_AS,(4*1024**3,4*1024**3))
q=pathlib.Path(sys.argv[1]).resolve(); d=q/'inputs/compiler/m2/development';sys.path.insert(0,str(d))
import os,importlib.util
if os.environ.get('STREAM_COMPARE_PATH'):
 spec=importlib.util.spec_from_file_location('stream_compare_patched',os.environ['STREAM_COMPARE_PATH'])
 S=importlib.util.module_from_spec(spec);spec.loader.exec_module(S)
else:import stream_compare as S
# Only absent Windows failure-type boundary. No successful attestation.
class GateError(Exception):
 def __init__(self,*a,**k):super().__init__(*a)
sys.modules['image']=types.SimpleNamespace(GateError=GateError)
def unavailable(*a):raise ValueError('unbound helper')
S.stop_record=S.envelopes=S.subject_cut=unavailable;S.DEPTH=64;S.E3_PROFILES=('a3a-pair','a3b-pair')
def encode(x):return (json.dumps(x,sort_keys=True,ensure_ascii=False,separators=(',',':'))+'\n').encode()
fixture=json.loads((d/'stream_compare_test.json').read_text())[0]
assert fixture['name']=='a result'
lines=[encode(dict(r,start_context=fixture['context']) if r.get('start_context',0) is None else r) for r in fixture['records']]
assert hashlib.sha256(b''.join(lines)).hexdigest()==fixture['sha256']
start=json.loads(json.dumps(fixture['start']),parse_int=str);obs=fixture['observer']
def one(a,b,exits=(0,0),err=(False,False),block=65536,seconds=3,limit=2**30):
 S.BLOCK=block;s=S.Session(seconds,limit,2**24);result={'first':None}
 readers=[s.reader(io.BytesIO(v),i) for i,v in enumerate((a,b))]
 for t in readers:t.start()
 def ended(k):
  while readers[k].is_alive():s.check();time.sleep(.001)
  return readers[k].eof and exits[k]==0 and not err[k]
 ending=S.Ending(start,obs);exception=None
 try:together=S.compare_rows(s,result,ending,ended)
 except Exception as e:together=False;exception=str(e)
 s.cancel.set()
 for t in readers:t.join(1)
 first=result['first']
 # This is the core-only conditional result, with attestation intentionally hypothetical.
 # Actual launcher evidence is not present in any of these tests.
 if first:
  reasons=S.not_counted(first,True,exits[0]==0,False)
  verdict='mismatch if attested' if not reasons else 'incomplete'
 elif together and ending.result and exits==(0,0) and not any(err):verdict='equal if attested'
 else:verdict='incomplete'
 return dict(core_together=together,conditional=verdict,first=None if not first else {k:first.get(k) for k in ('index','byte','kind','short_side','short_side_ended','image_guard')},exception=exception,complete=ending.complete,exits=exits,stderr=err,workers=[t.is_alive() for t in readers])
raw=b''.join(lines)
def alt(row):
 v=json.loads(row);v['batch']='different';return encode(v)
def digit(row):
 # mutate one digit only, independent raw byte change
 i=next(i for i,x in enumerate(row) if 48<=x<=57)
 return row[:i]+bytes([49 if row[i]==48 else 48])+row[i+1:]
def changed(i):return b''.join(lines[:i]+[digit(lines[i])]+lines[i+1:])
cases=[
 ('healthy',raw,raw,(0,0),(False,False)),
 ('first-digit',raw,changed(0),(0,0),(False,False)),
 ('middle-digit',raw,changed(1),(0,0),(False,False)),
 ('last-digit',raw,changed(2),(0,0),(False,False)),
 ('lost',raw,lines[0]+lines[2],(0,0),(False,False)),
 ('doubled',raw,lines[0]+lines[1]*2+lines[2],(0,0),(False,False)),
 ('exchange',raw,lines[1]+lines[0]+lines[2],(0,0),(False,False)),
 ('inside-cut',raw,raw[:-7],(0,0),(False,False)),
 ('at-LF-cut',raw,raw[:-1],(0,0),(False,False)),
 ('after-LF-cut',raw,b''.join(lines[:-1]),(0,0),(False,False)),
 ('ref-exit',raw,raw,(2,0),(False,False)),
 ('img-exit',raw,raw,(0,2),(False,False)),
 ('both-exit',raw,raw,(2,2),(False,False)),
 ('both-cut',raw[:-7],raw[:-7],(0,0),(False,False)),
 ('both-empty',b'',b'',(0,0),(False,False)),
 ('ref-stderr',raw,raw,(0,0),(True,False)),
 ('img-stderr',raw,raw,(0,0),(False,True)),
 ('member-order',raw,b''.join((json.dumps(dict(reversed(list(json.loads(lines[0]).items()))),separators=(',',':')).encode()+b'\n',*lines[1:])),(0,0),(False,False)),
 ('both-wrong-event-id',alt(lines[0])+b''.join(lines[1:]),alt(lines[0])+b''.join(lines[1:]),(0,0),(False,False)),
 ('both-CRLF',raw.replace(b'\n',b'\r\n'),raw.replace(b'\n',b'\r\n'),(0,0),(False,False))]
if __name__=='__main__':
 for name,a,b,exits,err in cases:
  x=one(a,b,exits,err)
  # Independent raw oracle: exact first byte ignoring semantics, if present.
  pos=next((i for i,(u,v) in enumerate(zip(a,b)) if u!=v),min(len(a),len(b))) if a!=b else None
  agree=[]
  for block in (1,2,3,5,7,31,127):
   y=one(a,b,exits,err,block=block,seconds=8)
   agree.append((y['conditional'],y['first'])==(x['conditional'],x['first']))
  print(json.dumps(dict(name=name,oracle_first=pos,block_invariant=all(agree),core=x,actual='not attested'),separators=(',',':')),flush=True)
