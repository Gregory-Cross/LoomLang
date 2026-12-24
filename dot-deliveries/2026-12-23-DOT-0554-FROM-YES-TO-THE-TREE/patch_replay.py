import pathlib,json,hashlib,sys,re
patches=pathlib.Path(sys.argv[1]);out=pathlib.Path(sys.argv[2]);out.mkdir(exist_ok=True)
m=json.loads((patches/'PATCH-BINDINGS.json').read_text())
for row in m['files']:
 b=(patches/row['path']).read_bytes(); assert len(b)==row['bytes'] and hashlib.sha256(b).hexdigest()==row['sha256']
 p=out/row['target']
 s=b.decode()
 if 'new file mode' in s:
  body=s.split('\n@@ ',1)[1].split('\n',1)[1]
  assert all(l.startswith('+') for l in body.splitlines())
  data=''.join(l[1:]+'\n' for l in body.splitlines()).encode()
 else:
  assert row['target'].endswith('/Shelf.lean')
  old='import Shelf.Proved\nimport Shelf.Pell.ShelfAudit\n'
  lines=s.split('@@ ',1)[1].split('\n',1)[1].splitlines()
  assert ''.join(l[1:]+'\n' for l in lines if l[:1] in (' ','-'))==old
  data=''.join(l[1:]+'\n' for l in lines if l[:1] in (' ','+')).encode()
 assert hashlib.sha256(data).hexdigest()==row['post_sha256']
 p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(data)
print('postimage hash matches',len(m['files']))
