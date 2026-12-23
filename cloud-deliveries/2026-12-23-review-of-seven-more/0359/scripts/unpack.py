import json,base64,gzip,hashlib
A='A/';n=0
for x in json.load(open(A+'ARCHIVES.json'))['archives']:
    d=b''.join(base64.b64decode(open(A+c['path'],'rb').read()) for c in x['chunks'])
    r=gzip.decompress(d); assert hashlib.sha256(r).hexdigest()==x['sha256'];n+=1
    open('arch/'+x['path'].replace('/','_'),'wb').write(r); print(x['path'],len(r))
