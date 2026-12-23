"""Independent subset of sealed kept row table; NOT the repository kept test."""
import os
os.environ['LOOM_CASES']='__no_case__'
from run import *
table=json.loads((source/'compiler/m2/development/a4_compared.json').read_text())
names=['mul-45-6','divmod-45-6','shl-45-6','shr-45-5','and-45-6','or-45-6','xor-45-45','divmod-6-45','divmod-45-0','divmod-45-6-w','divmod-45-6-c','divmod-45-6-hold']
for row in table:
 if row['name'] not in names: continue
 doc=row['start']; raw=both.a1_emit.written(doc)
 image=both.image(doc,'production')
 for obs in ('ordinary','linked-exact'):
  got=compiled(image,doc,8,obs); ref=run([str(ev),doc['batch']+'/'+doc['start'],obs,'program-stdin',str(len(raw))],raw,8)
  expect=row['streams'][obs]
  ok=(got['sha256']==ref['sha256']==expect['sha256'] and got['bytes']==ref['bytes'] and not got['timed_out'] and not ref['timed_out'] and got['exit']==ref['exit']==0 and got['terminal'] and ref['terminal'] and got['live_closed'])
  print(json.dumps(dict(name=row['name'],observer=obs,ref=ref,compiled=got,expected=expect,exact=ok)),flush=True)
