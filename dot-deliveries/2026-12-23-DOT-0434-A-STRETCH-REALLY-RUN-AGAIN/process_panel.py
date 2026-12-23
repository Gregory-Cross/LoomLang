from trial import *
import tempfile,subprocess
for i in range(10):
 d=large(i);ob='linked-exact' if i%2 else 'ordinary';ss,cs=boundaries(d,ob);j=(len(ss)-1)//2;want=b''.join(cs[j:])
 with tempfile.TemporaryDirectory() as tmp:
  p=pathlib.Path(tmp);(p/'doc').write_bytes(raw(d));(p/'state').write_bytes(ss[j])
  c=subprocess.run([sys.executable,'-B',str(P/'resume_file.py'),str(p/'doc'),ob,str(p/'state')],capture_output=True,timeout=20)
  assert c.returncode==0 and c.stdout==want and c.stderr.decode().strip()==sha(ss[-1]),i
 print(json.dumps(dict(id=i,cut=j,checkpoint_bytes=len(ss[j]),checkpoint_sha=sha(ss[j]),suffix_bytes=len(c.stdout),suffix_sha=sha(c.stdout),terminal_sha=sha(ss[-1]))))
