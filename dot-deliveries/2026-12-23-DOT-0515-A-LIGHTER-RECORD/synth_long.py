"""Generated ledger shapes, not valid executed E3 programs; no raw data saved."""
import sys,fcntl,json
from measure import measure
from codec import wire
from pathlib import Path
class Rows:
 def __init__(self,n,wide):self.n=n;self.k=0;self.wide=wide
 def readline(self,cap):
  self.k+=1;k=self.k;n=self.n
  identity={'batch':'synthetic','start':'loop-shape','observer':'ordinary','start_context':{'program':'toy','profile':'a3b-pair','padding':'p'*120,'grant':{'W':n,'C':0}}}
  if k==n+1:return wire({'batch':'synthetic','start':'loop-shape','observer':'ordinary','kind':'public-projection','projection':{'result':0}})
  if k>n+1:return b''
  debit=[1,0];commit={'ordinal':k}
  row=dict(identity,kind='private-event',event='literal',definition='d',occurrence='n',site='d.n',visit=k,initial=[n,0],balances_before=[n-k+1,0],event_debit=debit,latest_debit=debit,settled=[n-k,0],committed_pair=[k,0],outstanding=[0,0],committed_prefix_before=k-1,committed_prefix_after=k,terminal={'commit':commit},debit_attempted=True,attempted_debit=debit,requested=debit,deficits=[0,0],held_account=[],request_prefix=[],trail_prefix=[],holds_consumed=[debit],fragments=[{'phase':'Quote','requested':debit},{'phase':'FullHold','pair':debit},{'phase':'Commit','debit':debit,'paid_event':commit}],source={'literal':'x'*self.wide})
  return wire(row)
q=Path(sys.argv[1]).resolve()
with open(q.parent/'loom-workshop-r5/build.lock','a') as lock:
 for n,w in ((30000,4),(90000,100)):
  fcntl.flock(lock,fcntl.LOCK_EX)
  try:r=measure(Rows(n,w))
  finally:fcntl.flock(lock,fcntl.LOCK_UN)
  print(json.dumps(dict(synthetic=True,shape=n,width=w,**r)),flush=True)
