"""Only repair the accidental site-parameter conflict in three frozen pending-call starts."""
from supplement import named
from fresh import enc
for i,k,d in named():
 if k.startswith('pending-call-'):
  s=d['program']['definitions']['d']['sites'];s['calculation']=s.pop('p');s['r'][2][-1]='calculation'
  d['context']['schedule']['selection'][1]='calculation'
  d['start']+='r2'
  print(enc(d).decode())
