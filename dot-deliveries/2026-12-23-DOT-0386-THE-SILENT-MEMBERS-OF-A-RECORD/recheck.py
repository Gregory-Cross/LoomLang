import sys,json,lzma,base64,glob
from checker import check
from stored import *
from collections import Counter
a=Counter();bad=[]
for p in sorted(glob.glob(sys.argv[1]+'/raw-*.xz')):
 for line in lzma.open(p):
  i,b,e,rc,err=json.loads(line);r=parse(base64.b64decode(b));a['purchases']+=1
  if rc==0:a['exit0']+=1
  elif rc==2:a['exit2']+=1
  if err:a['caps']+=1
  for j,x in enumerate(r or []):
   v=check(x);a['records']+=1
   if not v['errors'] and not v['open']:a['shape-pass']+=1
   else:
    a['error-records']+=bool(v['errors']);a['open-records']+=bool(v['open']);bad.append([i,j,v])
open(sys.argv[2],'w').write(json.dumps({'counts':dict(a),'bad':bad},indent=1)+'\n');print(a)
