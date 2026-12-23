import gzip,json,subprocess,sys,pathlib,tempfile,resource,hashlib
resource.setrlimit(resource.RLIMIT_AS,(4*1024**3,4*1024**3))
q=pathlib.Path(sys.argv[1]).resolve();p=q/'work/review';p.mkdir(exist_ok=True)
tool=q/'delivery/contrib/record-diff/record-diff.py'; t=q/'inputs/compiler/m2/editions/E3/tests'
# Actual records from two frozen observers for same start; output details stay scratch.
by={}
for l in gzip.open(t/'records.jsonl.gz','rt'):
 n,o,raw=json.loads(l)
 if len(by)>=30 and n not in by:break
 by.setdefault(n,{})[o]=raw.encode()
n=0
for name,obs in by.items():
 if len(obs)!=2:continue
 a,b=obs['ordinary'],obs['linked-exact']
 if a==b:continue
 d=p/f'pair-{n+1}';d.mkdir(exist_ok=True)
 (d/'start.json').write_bytes((t/'documents'/f'{name}.json').read_bytes())
 (d/'left.jsonl').write_bytes(a);(d/'right.jsonl').write_bytes(b)
 n+=1
 if n==3:break
# 20 output-only synthetic runs, deterministic and deliberately not full E3
cases=[]
for i in range(8):cases.append((f'{{"x":{i}}}\n'.encode(),f'{{"x":{i}.0}}\n'.encode()))
cases.extend([(b'',b'{}\n'),(b'{}\n',b'{}\n'),(b'{"x":1,"x":2}\n',b'{}\n'),(b'{"x":1}\n{"x":2}\n',b'{"x":2}\n{"x":1}\n'),(b'{"x":1}',b'{"x":2}\n'),(b'{"x":[1,2]}\n',b'{"x":[1]}\n'),(b'{"x":"\\ud800"}\n',b'{"x":"\\ud801"}\n'),(b'{"x":'+b'9'*5000+b'}\n',b'{"x":0}\n'),(b'{"x":'+b'['*2000+b'1'+b']'*2000+b'}\n',b'{}\n'),(b'{"x":1}\n',b'{ "x":1 }\n'),(b'{"site":"x\\ny","a":0}\n',b'{"site":"x\\ny","a":1}\n'),(b'{"requested":[1,2]}\n',b'{"requested":[1,3]}\n')])
with tempfile.TemporaryDirectory() as td, open(p/'20-outputs.txt','w') as out:
 tmp=pathlib.Path(td);(tmp/'s').write_text('{}')
 for i,(a,b) in enumerate(cases):
  (tmp/'a').write_bytes(a);(tmp/'b').write_bytes(b)
  x=subprocess.run([sys.executable,'-B',str(tool),str(tmp/'s'),str(tmp/'a'),str(tmp/'b')],capture_output=True,text=True,timeout=10)
  print('RUN',i+1,file=out); print(x.stdout,file=out)
print(n,'real pairs',len(cases),'synthetic outputs')
