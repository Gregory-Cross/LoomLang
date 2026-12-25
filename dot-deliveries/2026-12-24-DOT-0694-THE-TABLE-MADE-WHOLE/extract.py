import re,sys,pathlib,hashlib,json
base=pathlib.Path(sys.argv[1]); roots=base/'source'; output=[]
for arg in sys.argv[2:]:
 p=pathlib.Path(arg)
 for part in re.split(r'(?m)^diff --git ',p.read_text())[1:]:
  m=re.search(r'(?m)^\+\+\+ b/(reference/lean/(?:E3-shelf|E4-shelf)/[^\n]+\.lean)$',part)
  if not m or '\nnew file mode ' not in part:continue
  q=roots/m[1]; block=part.splitlines(keepends=True); start=next(i for i,line in enumerate(block) if line.startswith('@@ ')); lines=[]
  for line in block[start+1:]:
   if line.startswith('+'): lines.append(line[1:])
   elif line.startswith('\\ No newline'): lines[-1]=lines[-1].rstrip('\n')
   else: raise ValueError((q,line[:100]))
  raw=''.join(lines).encode()
  expected=re.search(r'(?m)^index 0+\.\.([0-9a-f]+)',part)[1]
  blob=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
  assert blob.startswith(expected),(q,blob,expected)
  if q.exists():assert q.read_bytes()==raw,q
  else:q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(raw)
  output.append(dict(path=m[1],patch=p.name,sha256=hashlib.sha256(raw).hexdigest(),blob=blob))
print(json.dumps(output,indent=2))
