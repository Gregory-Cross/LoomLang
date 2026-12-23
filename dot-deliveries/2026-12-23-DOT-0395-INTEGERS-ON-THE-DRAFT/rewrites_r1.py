"""R1 changes only written occurrence names in replaced helpers; no price change."""
from rewrites import rewrite as old_rewrite
import copy
def rewrite(doc,kind):
 x,changed=old_rewrite(doc,kind)
 for n in changed:
  d=x['program']['definitions'][n];sites=d['sites'];mp={s:'new_'+s for s in sites}
  def node(a):
   a=copy.deepcopy(a)
   if a[0]=='local' and a[1].startswith(n+'.'):
    suffix=a[1][len(n)+1:]
    # parameters remain parameters. Only ladder.bind is a written let binder.
    if suffix=='bind' and suffix not in d['parameters']:a[1]=n+'.'+mp[suffix]
   elif a[0]=='prim':a[2]=[mp[s] for s in a[2]]
   elif a[0]=='get':a[1:]=[mp[s] for s in a[1:]]
   elif a[0]=='let':a[1:]=[mp[s] for s in a[1:]]
   elif a[0]=='tuple':a[1]=[mp[s]for s in a[1]]
   return a
  new={mp[s]:node(a) for s,a in sites.items()};d['sites']=new;d['root']=mp[d['root']]
  assert not set(new)&set(d['parameters'])
 return x,changed
