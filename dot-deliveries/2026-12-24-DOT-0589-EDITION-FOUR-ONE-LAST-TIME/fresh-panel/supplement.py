"""Post-draw separately frozen hand starts for page clauses not exercised by fresh coverage."""
import copy,json,hashlib
from fresh import basic,enc,opdoc,structured
def hand():
 def b(pool,s,r='r',**kw):return basic(pool,s,r,**kw)
 yield 'case-form',b({'x':7},{'r':['case','leaf',0,'a'],'a':['local','d.p']},choice=[['leaf',1]])
 yield 'tuple-empty',b({'x':7},{'r':['tuple',[]]})
 yield 'length-tuple',b({'x':['tuple',['e','e']],'e':['tuple',[]]},{'r':['length','a'],'a':['local','d.p']})
 yield 'get-outside',b({'x':['tuple',[]],'k':3},{'r':['get','a','i'],'a':['local','d.p'],'i':['literal','k']})
 yield 'get-wrong-kind',b({'x':7,'i':0},{'r':['get','a','i'],'a':['local','d.p'],'i':['literal','i']})
 yield 'get-index-wrong-kind',b({'x':['tuple',['e']],'e':['tuple',[]]},{'r':['get','a','i'],'a':['local','d.p'],'i':['literal','e']})
 # self jump and cross-definition late calls; each recursive call follows a decreasing test.
 def loop_def(name,target):
  return {'parameters':['p'],'root':'r','sites':{'r':['case_of','test','order',[[1,'done']],'step'],'test':['prim','compare',['a','z']],'a':['local',name+'.p'],'z':['literal','z'],'done':['local',name+'.p'],'step':['call',target,['dec']],'dec':['prim','sub',['b','one']],'b':['local',name+'.p'],'one':['literal','one']}}
 for cross in (False,True):
  defs={'d':loop_def('d','f' if cross else 'd')}
  if cross:defs['f']=loop_def('f','d')
  for phase in (None,'before-quote','hold','commit'):
   q=b({'x':3,'z':0,'one':1},defs['d']['sites'])
   q['program']['definitions']=copy.deepcopy(defs)
   if phase:q['context']['schedule']={'selection':['d','step',2],'after':phase,'cause':'hand loop stop'}
   yield ('cross-tail-' if cross else 'self-tail-')+(phase or 'complete'),q
 # nested operand with earlier obtained argument at a parent call; stops at all phases.
 for phase in ('before-quote','hold','commit'):
  f={'parameters':['q','r'],'root':'u','sites':{'u':['local','f.q']}}
  q=b({'x':7,'y':2},{'r':['call','f',['a','p']],'a':['local','d.p'],'p':['prim','mul',['c','l']],'c':['local','d.p'],'l':['literal','y']},defs={'f':f})
  q['context']['schedule']={'selection':['d','p',1],'after':phase,'cause':'inner operation stop'}
  yield 'pending-call-'+phase,q
 # no-match rule inside analysis subject, also matched rule under tail self context.
 f={'parameters':['q'],'rules':[{'patterns':[['con','leaf',0,[]]],'body':'u'}],'sites':{'u':['local','f.q']}}
 # rule body must name bound variable, not declared parameter, for this zero-pattern so literal instead.
 f['sites']['u']=['literal','x']
 yield 'analysis-subject-unmatched',b({'x':7},{'r':['case_of','s','leaf',[[0,'v']],None],'s':['call','f',['a']],'a':['local','d.p'],'v':['literal','x']},defs={'f':f},choice=[['leaf',1]])
 # canonical zero via binary pool spelling and repeated builtin alias; natural aliases forbidden.
 yield 'zero-binary-label',opdoc('divmod',7,0,'natural')
 a=opdoc('divmod',7,0,'natural');a['pool']['y']=['natural',1,'0'];yield 'binary-zero',a
 # descriptor context / absent allowance / raw malformed sealed controls
 a=opdoc('add',1,2,'natural');del a['grant']['W'];yield 'missing-W',a
 a=opdoc('add',1,2,'natural');del a['grant']['C'];yield 'missing-C',a
 a=opdoc('add',1,2,'natural');a['offered']=['bogus'];yield 'unknown-handle',a
 a=opdoc('add',1,2,'natural');a['pool']['dup']=1;yield 'duplicate-content',a
 a=opdoc('add',1,2,'natural');a['context']['schedule']={'selection':['d','r',0],'after':'commit','cause':'zero visit'};yield 'schedule-visit-zero',a
 a=opdoc('add',1,2,'natural');a['context']['schedule']={'selection':['d','no-site',1],'after':'commit','cause':'unknown site'};yield 'schedule-unknown-site',a
 a=opdoc('add',1,2,'natural');a['extra']=0;yield 'extra-member',a
 a=opdoc('add',1,2,'natural');a['program']['definitions']['d']['sites']['entry']=['literal','x'];yield 'reserved-site',a
def named():
 for i,(k,d) in enumerate(hand()):
  d['start']=f'h{i:03d}'
  yield i,k,d
def raw():
 base=enc(opdoc('add',1,2,'natural'));base=base.replace(b'"pending"',b'"raw"')
 # Exact text cases; no expected semantics inferred from reference; text refuses all except legal trailing WS.
 pairs=[('duplicate-member',base.replace(b'"W":20000',b'"W":20000,"W":20000')),
 ('BOM',b'\xef\xbb\xbf'+base),('leading-zero',base.replace(b'"W":20000',b'"W":020000')),
 ('boolean',base.replace(b'"W":20000',b'"W":true')),('backslash',base.replace(b'"admission":"A"',b'"admission":"\\u0041"')),
 ('control',base.replace(b'"admission":"A"',b'"admission":"A\x01"')),('invalid-UTF8',base.replace(b'"admission":"A"',b'"admission":"\xff"')),
 ('trailing-garbage',base+b'{}'),('trailing-WS',base+b'\t \r\n'),
 ('negative',base.replace(b'"W":20000',b'"W":-1')),('fraction',base.replace(b'"W":20000',b'"W":1.0')),
 ('exponent',base.replace(b'"W":20000',b'"W":1e2')),('truncated',base[:-1])]
 for i,(k,r) in enumerate(pairs):
  yield i,k,r
if __name__=='__main__':
 for i,k,d in named():print(json.dumps(d,ensure_ascii=False,separators=(',',':'),sort_keys=True))
