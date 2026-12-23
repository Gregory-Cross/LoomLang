import pathlib,json,gzip,base64,hashlib
root=pathlib.Path('..')
sets={'0389-R1':['grid-r1','replay-r1'],'0381-R1':['packing-r1','packing-native-r1','381-main-r1','381-supplement-r1'],'0387-R1':['more-r1','loop-r1','387-repeat-r1']}
for folder,names in sets.items():
 p=pathlib.Path(folder);rows=[]
 for n in names:
  b=(root/(n+'.jsonl')).read_bytes();parts=[]
  if len(b)<=120000:
   f=n+'.jsonl';(p/f).write_bytes(b);parts=[f];enc='raw'
  else:
   z=base64.b64encode(gzip.compress(b,mtime=0));enc='gzip/base64'
   for i in range(0,len(z),96000):
    f=n+'-'+str(i//96000).zfill(3)+'.gz.b64';(p/f).write_bytes(z[i:i+96000]+b'\n');parts.append(f)
   assert gzip.decompress(base64.b64decode(b''.join((p/f).read_bytes()for f in parts)))==b
  rows.append(dict(name=n,encoding=enc,bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),parts=parts))
 (p/'ARCHIVE-R1.json').write_text(json.dumps(rows,indent=2)+'\n')
