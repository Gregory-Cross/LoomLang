import sys,pathlib,subprocess,tempfile,re,json,hashlib
q=pathlib.Path(sys.argv[1]).resolve();ref=pathlib.Path(sys.argv[2]).resolve()
tests=[
 ('duplicate-ascii',b'{"a":1,"a":2}',9,'/a'),
 ('duplicate-utf8','{"é":1,"é":2}'.encode(),11,'/é'),
 ('leading-zero',b'{"a":01}',6,'/a'),
 ('escape',b'{"a":"\\x"}',6,'/a'),
 ('utf8-continuation',b'{"a":"\xc3("}',7,'/a'),
 ('unclosed-string',b'{"a":"z',7,'/a'),
 ('trailing',b'{"a":1}X',7,''),
 ('depth',b'['*65+b']'*65,64,'/0'*64),
 ('array-delimiter',b'[123 4]',5,'/0'),
 ('empty',b'',0,''),
 ('bom',b'\xef\xbb\xbf{}',0,''),
 ('colon-after-member',b'{"a" 1}',5,'/a'),
 ('truncated-null',b'{"a":nul',8,'/a'),
 ('duplicate-escaped-pointer',b'{"a/b~":1,"a/b~":2}',15,'/a~1b~0'),
]
prefix=(b'refused:',b'program:',b'document:',b'reader:')
for n,b,at,ptr in tests:
 with tempfile.NamedTemporaryFile(dir=q,delete=True) as f:
  f.write(b);f.flush()
  m=subprocess.run(['node',str(q/'delivery/model/blind.mjs'),f.name,'ordinary'],capture_output=True,timeout=10)
 r=subprocess.run([str(ref),'dot589/reader','ordinary','program-stdin',str(len(b))],input=b,capture_output=True,timeout=10)
 def diag(x):
  e=x.stderr.decode('utf8','replace');match=re.search(r'(?:byte|offset)\s+(\d+)',e);return dict(exit=x.returncode,stdout=len(x.stdout),prefix=next((p.decode() for l in x.stderr.split(b'\n') for p in prefix if l.startswith(p)),None),loc=int(match.group(1)) if match else None,ptr_expected=ptr in e,diag_sha=hashlib.sha256(x.stderr).hexdigest())
 print(json.dumps(dict(name=n,expected_byte=at,model=diag(m),reference=diag(r)),ensure_ascii=False),flush=True)
