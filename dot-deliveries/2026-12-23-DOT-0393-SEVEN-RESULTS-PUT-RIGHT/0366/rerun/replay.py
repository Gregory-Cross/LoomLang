import pathlib,sys,json,base64,lzma,hashlib,io,resource,fcntl
P=pathlib.Path(__file__).resolve().parents[1];sys.path.insert(0,str(P))
from capture import capture,strict_lines,sha
from compare_names import expected,diff
from template import doc,encode
E=pathlib.Path(sys.argv[1]).resolve();L=pathlib.Path(sys.argv[2]);assert sha(E.read_bytes())=='c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad'
resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30))
index=json.loads((P/'ARCHIVE-INDEX.json').read_text())
def stream(k):return lzma.LZMAFile(io.BytesIO(base64.b64decode(b''.join((P/a).read_bytes().strip()for a in index[k]['chunks']),validate=True)))
def text(k):
 with stream(k) as f:b=f.read()
 assert len(b)==index[k]['raw_bytes'] and sha(b)==index[k]['sha256']
 return b
def rows(k):return [json.loads(x) for x in text(k).split(b'\n') if x]
plans={x['id']:x for k in ('plan','supp_plan') for x in rows(k)}
old={ (x['id'],x['observer']):x for x in rows('case_results')}
corpus={ (x['fixture'],x['observer']):x for x in rows('corpus_results')}
ground={ (x['control']+'-'+x['observer']):x for x in map(json.loads,(P/'GROUNDS-RUN.jsonl').open())}
collision={x['name']:x for x in map(json.loads,(P/'COLLISION-CONTROLS.jsonl').open())}
allowed=json.loads((P/'IDENTITY-PATHS.json').read_text())
baseline={(k,o):strict_lines((P/'baseline'/f'baseline-{k}-{o}.jsonl').read_bytes())for k in ('success','unmatched')for o in ('ordinary','linked-exact')}
with L.open('a')as lock:
 for k in ('name_records','corpus_records','ground_records','collision_records'):
  count=0;size=0;h=hashlib.sha256()
  with stream(k)as f:
   while True:
    line=f.readline()
    if not line:break
    a=json.loads(line);fields=[f.read(a[x+'_bytes'])for x in ('input','stdout','stderr')]
    for name,b in zip(('input','stdout','stderr'),fields):assert len(b)==a[name+'_bytes'] and sha(b)==a[name+'_sha256']
    for b in [line]+fields:h.update(b);size+=len(b)
    b,r,e=fields;d=json.loads(b);obs=a['observer'];ident=a['id']
    if k=='ground_records':obs='linked-exact' if ident.endswith('-linked-exact') else 'ordinary';want=ground[ident]
    elif k=='name_records':want=old[(ident,obs)]
    elif k=='corpus_records':want=corpus[(ident,obs)]
    else:want=collision[ident]
    key=d.get('fixture_key',d['batch']+'/'+d['start']);key+=('/'+d['reading'])if 'reading'in d else ''
    if count%100==0:fcntl.flock(lock,fcntl.LOCK_EX)
    z,rr,ee=capture(E,b,key,obs);ok=rr==r and ee==e and z['exit']==want['exit'] and z['fault'] is None
    alpha=None;input_match=None
    if k=='name_records':
     p=plans[ident];input_match=encode(doc(p['role'],p['name'],builtin=p.get('builtin',False),kind=p['kind']))==b
     if want['comparison']=='equal':
      exp=expected(baseline[p['kind'],obs],p['role'],p['name'],allowed)
      want_bytes=b''.join(json.dumps(x,ensure_ascii=False,separators=(',',':'),sort_keys=True).encode()+b'\n'for x in exp)
      alpha=want_bytes==rr
    print(json.dumps(dict(archive=k,id=ident,observer=obs,exact=ok,input_match=input_match,alpha_byte_equal=alpha,**z),separators=(',',':')),flush=True)
    count+=1
    if count%100==0:fcntl.flock(lock,fcntl.LOCK_UN)
   assert count==index[k]['records'] and size==index[k]['raw_bytes'] and h.hexdigest()==index[k]['sha256']
   if count%100:fcntl.flock(lock,fcntl.LOCK_UN)
 for k in ('unclassified_data_tokens',):text(k)
