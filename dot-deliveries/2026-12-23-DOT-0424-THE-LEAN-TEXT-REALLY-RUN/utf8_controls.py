import hashlib,json,pathlib,subprocess,sys
p=pathlib.Path(sys.argv[1]);exe=sys.argv[2];tmp=pathlib.Path(sys.argv[3]);sha=lambda b:hashlib.sha256(b).hexdigest()
rows=[]
for n in ['a-form-of-three-bytes-that-is-too-long','reader-no-overlong-form','reader-no-surrogate','reader-nothing-above-the-last-scalar']:
 f=p/'documents'/f'{n}.json';raw=f.read_bytes()
 try:raw.decode('utf-8');raise AssertionError('not malformed')
 except UnicodeDecodeError as e:
  offset=e.start;reason=e.reason
  bad=raw[offset:raw.index(b'"',offset)]
 # Deliberate control: change only the invalid UTF8 sequence to ASCII A.
 fixed=raw[:offset]+b'A'+raw[offset+len(bad):];fixed.decode('utf-8')
 tmp.write_bytes(fixed)
 def ask(file):
  a=subprocess.run([exe,str(file)],capture_output=True,timeout=4)
  return {'exit':a.returncode,'stdout_sha256':sha(a.stdout),'stdout_bytes':len(a.stdout),'stderr_sha256':sha(a.stderr),'response':json.loads(a.stdout)}
 r=ask(f);c=ask(tmp)
 rows.append(dict(name=n,bytes=len(raw),sha256=sha(raw),offset0=offset,bad_hex=bad.hex(),reason=reason,actual=r,ascii_control=c,control_sha256=sha(fixed),same_response=r['response']==c['response']))
print(json.dumps(rows,indent=2,ensure_ascii=False))
