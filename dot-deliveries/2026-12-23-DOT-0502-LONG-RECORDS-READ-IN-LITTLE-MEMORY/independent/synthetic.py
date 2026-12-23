import sys,json
fault=sys.argv[1]
target=19991
n=20000
identity={'batch':'synthetic','start':'deep-test','observer':'ordinary'}
initial=[n+100,0];spent=0
def emit(r):print(json.dumps(identity|r,separators=(',',':')))
for k in range(1,n+1):
 late=k==target
 event='arithmetic' if late and fault=='wrong-arithmetic' else 'literal'
 debit=[2,0] if late and fault=='wrong-arithmetic' else [1,0]
 before=[initial[0]-spent,0];spent+=debit[0]
 settled=[initial[0]-spent,0];commit={'ordinal':k}
 fs=[{'phase':'Quote','requested':debit.copy()},{'phase':'FullHold','pair':debit.copy()},{'phase':'Commit','debit':debit.copy(),'paid_event':commit.copy()}]
 r={'kind':'private-event','event':event,'initial':initial,'balances_before':before,'event_debit':debit,'latest_debit':debit,'settled':settled,'committed_pair':[spent,0],'outstanding':[0,0],'committed_prefix_before':k-1,'committed_prefix_after':k,'terminal':{'commit':commit},'debit_attempted':True,'attempted_debit':debit,'requested':debit,'held_account':[],'request_prefix':[],'trail_prefix':[],'holds_consumed':[debit],'fragments':fs}
 if late:
  if fault=='balance':r['balances_before']=[before[0]+1,0]
  if fault=='prefix':r['committed_prefix_after']=k+1
  if fault=='commit-copy':fs[2]['paid_event']={'ordinal':k+1}
  if fault=='quote-price':fs[0]['requested']=[2,0]
  if fault=='event-kind':r['event']='fictional-operation'
  if fault=='quote-omitted':r['fragments']=fs[1:]
  if fault=='fragment-order':r['fragments']=[fs[0],fs[2],fs[1]]
 emit(r)
 if late:
  s={'kind':'private-structure','available':settled,'committed_prefix':k,'transition':'analysis-enter','definition':'d','occurrence':'site','activation':1,'visit':1,'subject_prefix_before':k}
  emit(s)
  s=s|{'transition':'analysis-select'}
  if fault=='analysis-stack':s['visit']=2
  emit(s)
emit({'kind':'public-projection','projection':{'return':99999 if fault=='projection' else 1}})
