"""Page-only transcription of first ten private-event lines of five hand images."""
import json, pathlib, hashlib
P=pathlib.Path
root=P('q0562')
def where(occ):return dict(definition='d',occurrence=occ,site='d.'+occ)
def pay(occ,k):return dict(**where(occ),visit=1,activation=1,commit_ordinal=k)
def make(d,k,event,occ,src,pub,pending):
 before=[200-k+1,20]; after=[200-k,20]; debit=[1,0]; pe=pay(occ,k)
 ctx=dict(d['context'],offered=d['offered'],selection=d['selection'],choices={'option':2,'order':3,'truth':2},entry='d',grant=d['grant'],admitted_input='u')
 line=dict(batch=d['batch'],start=d['start'],observer=d['observer'],kind='private-event',start_context=ctx,**where(occ),visit=1,activation=None if k==1 else 1,event=event,source=src,initial=[200,20],balances_before=before,requested=debit,deficits=[0,0],settled=after,attempted_debit=debit,debit_attempted=True,event_debit=debit,latest_debit=debit,committed_prefix_before=k-1,committed_prefix_after=k,committed_pair=[k,0],fragments=[dict(phase='Quote',requested=debit),dict(phase='WorkCheck',affordable=True),dict(phase='FullHold',pair=debit,unreserved=after),dict(phase='Stage',**pub),dict(phase='Commit',debit=debit,paid_event=pe,publication=pub)],holds_reached=[debit],holds_released=[],holds_consumed=[debit],outstanding=[0,0],held_account=[],request_prefix=[],trail_prefix=[],pending_arguments=[],phase='Commit',terminal={'commit':pe})
 if pending:line['pending_construction']=pending
 return line
for i in range(5):
 d=json.loads((root/'blind'/f'hand{i}-offer.json').read_bytes())
 rows=[make(d,1,'entry','entry',{'binder':'d.p','handle':'h','reference':'u'},{'activation':1,'definition':'d','bindings':[{'binder':'d.p','bound_by_commit':1,'reference':'u'}]},[])]
 done=[]; contributions=[]
 for j in range(9):
  occ='s'+str(j); pos=j+1;k=j+2
  literal=(i+j)%2==1
  ref='v' if literal else 'u';event='literal' if literal else 'local'
  src={'literal':'v','reference':'v'} if literal else {'binder':'d.p','bound_by_commit':1,'reference':'u'}
  fr=dict(**where('root'),activation=1,position=pos,child=occ,event='tuple',completed=done.copy(),contribution_reads=contributions.copy())
  rows.append(make(d,k,event,occ,src,{'reference':ref},[fr]))
  done.append(dict(position=pos,reference=ref,site=where(occ),paid_event=pay(occ,k)))
  contributions.append(dict(access='argument-contribution',phase='OperandObtained',position=pos,reference=ref,contribution=d['pool'][ref].bit_length()))
 raw=b''.join((json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False)+'\n').encode() for x in rows)
 (root/'reader-scratch'/f'hand{i}-first10.jsonl').write_bytes(raw)
 print(f'hand{i} lines={len(rows)} bytes={len(raw)} sha256={hashlib.sha256(raw).hexdigest()} final-settled={rows[-1]["settled"]} last-completed={len(rows[-1]["pending_construction"][0]["completed"])}')
