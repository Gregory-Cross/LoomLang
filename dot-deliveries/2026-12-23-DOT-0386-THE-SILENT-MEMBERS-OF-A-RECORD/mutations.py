"""Twenty record-only form changes; frozen choices; no native modifications."""
import copy,json,lzma,base64,sys
from checker import check
from pathlib import Path
E=P=None
for f in sorted(Path(sys.argv[1]).glob('raw-*.xz')):
 for l in lzma.open(f):
  i,b,_,rc,err=json.loads(l)
  for x in [json.loads(v) for v in base64.b64decode(b).splitlines()]:
   if x.get('kind')=='private-event' and x.get('event')=='entry' and x.get('phase')=='Commit' and x.get('observer')=='linked-exact' and E is None:E=x
   if x.get('kind')=='public-projection' and 'result'in x.get('projection',{}) and x.get('observer')=='linked-exact' and P is None:P=x
  if E and P:break
 if E and P:break
assert E and P and not check(E)['errors'] and not check(P)['errors']
def remove(d,k):del d[k]
def add(d,k,v):d[k]=v
mut=[
 ('root missing event_debit',E,lambda x:remove(x,'event_debit')),
 ('root unknown key',E,lambda x:add(x,'extra',0)),
 ('observer invalid word',E,lambda x:add(x,'observer','spectator')),
 ('event invalid word',E,lambda x:add(x,'event','fake')),
 ('phase invalid word',E,lambda x:add(x,'phase','Quoted')),
 ('pair has extra component',E,lambda x:x['event_debit'].append(0)),
 ('entry activation nonnull',E,lambda x:add(x,'activation',1)),
 ('terminal Commit missing',E,lambda x:remove(x['terminal'],'commit')),
 ('terminal unknown nested member',E,lambda x:add(x['terminal']['commit'],'extra',0)),
 ('missing start_context scope',E,lambda x:remove(x['start_context'],'scope')),
 ('choices value string',E,lambda x:add(x['start_context']['choices'],'c','2')),
 ('fragment Quote requested omitted',E,lambda x:remove(x['fragments'][0],'requested')),
 ('fragment unknown field',E,lambda x:add(x['fragments'][0],'extra',0)),
 ('fragment phase unknown word',E,lambda x:add(x['fragments'][0],'phase','Q')),
 ('linked sample missing',P,lambda x:remove(x['projection'],'selected_debit')),
 ('result plus stop',P,lambda x:add(x['projection'],'stop',{'axis':'work'})),
 ('reversed fragment sequence',E,lambda x:x['fragments'].reverse()),
 ('wrong commit ordinal',E,lambda x:add(x['terminal']['commit'],'commit_ordinal',99)),
 ('wrong price, same pair shape',E,lambda x:add(x,'event_debit',[999,0])),
 ('duplicate fragment, same shape',E,lambda x:x['fragments'].append(copy.deepcopy(x['fragments'][0]))),
]
out=[]
for label,x,f in mut:
 a=copy.deepcopy(x);f(a);v=check(a);out.append({'fault':label,'detected':bool(v['errors'] or v['open']),'result':v,'record':a})
print(sum(x['detected'] for x in out),'/',len(out))
Path(sys.argv[2]).write_text(json.dumps(out,ensure_ascii=False,indent=1)+'\n')
