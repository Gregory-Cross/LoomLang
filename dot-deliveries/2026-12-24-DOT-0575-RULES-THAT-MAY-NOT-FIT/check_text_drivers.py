"""New uncovered-rule source cases exercise existing closed writer/driver verifiers.
No writer text revision was required. Deliberately wrong emitted body/driver rejected."""
import panel,json,re
from panel import q,au,em
import calls
def raw(i,profile):return (json.dumps(panel.draw.draw(i,profile),separators=(',',':'))+'\n').encode()
for i in (0,5,7,8,9):
 for profile in ('a3b-pair','a4-pair'):
  b,m=em.emit(raw(i,profile),'production');assert b'a1_match(' in b
  print('healthy',i,profile,'driver',b'group_' in b,'text SHA',panel.sha(b))
orig=calls.print_body
def wrong(*args,**kw):
 lines=orig(*args,**kw);return [x.replace('; if(b<0) goto stop;',';') if 'a1_match(' in x else x for x in lines]
calls.print_body=wrong
try:em.emit(raw(0,'a3b-pair'),'production')
except ValueError as e:print('missing matcher negative stop refused',str(e)[:120])
else:raise AssertionError('matcher mutation accepted')
finally:calls.print_body=orig
orig=calls.print_driver
def wrong_driver(g):
 lines=orig(g);out=[]
 for x in lines:
  out.append(re.sub(r'if\(call==(\d+)\)',lambda m:'if(call=='+str(int(m[1])+1)+')',x,count=1))
 return out
calls.print_driver=wrong_driver
try:em.emit(raw(7,'a4-pair'),'production')
except ValueError as e:print('wrong driver way refused',str(e)[:120])
else:raise AssertionError('driver mutation accepted')
finally:calls.print_driver=orig
