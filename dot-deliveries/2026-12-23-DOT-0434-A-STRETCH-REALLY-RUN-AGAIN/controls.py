from trial import *
import copy,collections
def example():
 d=shell(404);d['grant']={'W':10,'C':3};d['selection']=['d','r',1];d['program']['definitions']={'d':{'parameters':['p'],'root':'r','sites':{'r':['tuple',['a','b']],'a':['local','d.p'],'b':['literal','y']}}};return d
def main():
 d=example();ob='linked-exact';ss,cs=boundaries(d,ob)
 idx=next(i+1 for i,c in enumerate(cs) if b'"event":"local"' in c)
 m=Machine.restore(d,ob,ss[idx]);z=json.loads(ss[idx]);assert m.n==2 and m.frames[-1]['completed']==[]
 out=[]
 def attempt(label,change):
  a=copy.deepcopy(z);change(a)
  try:r=Machine.restore(d,ob,canonical(a))
  except (ValueError,TypeError,KeyError,IndexError,AttributeError) as e:out.append(dict(case=label,status='REFUSED',reason=type(e).__name__));return
  try:
   b=complete(r);status='DIFFERENT' if b!=b''.join(cs[idx:]) else 'SAME'
  except Exception:status='EXECUTION_ERROR'
  out.append(dict(case=label,status=status))
 for k in z:attempt('omit-envelope-'+k,lambda a,k=k:a.pop(k))
 for k in z['state']:attempt('omit-state-'+k,lambda a,k=k:a['state'].pop(k))
 nk=next(iter(z['nodes']))
 for k in z['nodes'][nk]:attempt('omit-node-'+k,lambda a,k=k:a['nodes'][nk].pop(k))
 attempt('wrong-document',lambda a:a.update(doc='0'*64))
 attempt('wrong-observer',lambda a:a.update(observer='ordinary'))
 attempt('bad-node-identity',lambda a:a['nodes'][nk].update(ref='WRONG'))
 attempt('cycle',lambda a:a['nodes'][nk].update(slots=[nk]))
 attempt('unreachable-node',lambda a:a['nodes'].update({'"unused"':dict(ref='unused',header={'kind':'natural'},natural=0,slots=[])}))
 try:Machine.restore(d,ob,ss[idx]+b' ');assert False
 except ValueError:out.append(dict(case='noncanonical-text',status='REFUSED'))
 # Array-like frame link cannot be inferred from paid prefix: compare before operand delivery vs child scheduled.
 a=Machine.restore(d,ob,ss[idx]);a.step();assert a.pop_output()==b'';after=a.snapshot();assert after!=ss[idx] and a.n==m.n and a.av==m.av and len(a.frames[-1]['completed'])==1
 out.append(dict(case='same-paid-prefix-different-control',status='DISTINGUISHED',cuts=[idx,idx+1],next_before=m.jobs[-1]['k'],next_after=a.jobs[-1]['k']))
 attempt('wrong-balance',lambda a:a['state']['av'].__setitem__(0,9))
 attempt('wrong-formed-counter',lambda a:a['state'].update(form=9))
 attempt('wrong-visit',lambda a:a['state']['vis'].append(['d','r',1]))
 attempt('wrong-control-skips-delivery',lambda a:a['state']['jobs'][-1].update(i=2))
 # Prefix binding external to snapshot, equal-sized changed byte.
 before=b''.join(cs[:idx]);bad=before.replace(b'"event":"local"',b'"event":"locax"',1);assert len(bad)==len(before) and sha(bad)!=sha(before)
 assert complete(Machine.restore(d,ob,ss[idx]))==b''.join(cs[idx:])
 out.append(dict(case='same-count-wrong-prefix',status='EXTERNAL_DIGEST_REFUSES',prefix_sha=sha(before),wrong_sha=sha(bad),state_sha=sha(ss[idx])))
 # source key order independence; canonical doc binding. shared result two references.
 reverse=lambda x:{k:reverse(x[k]) for k in reversed(list(x))} if isinstance(x,dict) else [reverse(v) for v in x] if isinstance(x,list) else x
 assert Machine.restore(reverse(d),ob,ss[idx]).snapshot()==ss[idx]
 d2=large(0);s2,c2=boundaries(d2,'ordinary');m2=Machine.restore(d2,'ordinary',s2[-1]);assert m2.result[0].s[0] is m2.result[0].s[1]
 out.append(dict(case='shared-result-slots',status='SAME_OBJECT_AFTER_RESTORE',reference=m2.result[0].s[0].r))
 out.append(dict(case='document-key-order',status='SAME_CANONICAL_SNAPSHOT'))
 # Actual run dispute. Ten transitions per stretch, pad last tree leaves with distinct tagged empties.
 stride=10;blocks=[(i,min(i+stride,len(c2)))for i in range(0,len(c2),stride)]
 def leaf(i,a,b,raw):
  return sha(canonical(dict(index=i,start=a,end=b,start_state=sha(s2[a]),end_state=sha(s2[b]),records=sha(raw),doc=digest(d2),observer='ordinary')))
 rawblocks=[b''.join(c2[a:b])for a,b in blocks];where=min(range(len(rawblocks)),key=lambda i:abs(i-len(rawblocks)//2) if rawblocks[i] else 10**6)
 old=rawblocks[where];new=old.replace(b'"batch":"Snapshot434"',b'"batch":"Snapshot435"',1);assert len(new)==len(old) and new!=old
 leaves=[leaf(i,a,b,rawblocks[i])for i,(a,b) in enumerate(blocks)]
 wrong=leaves[:];wrong[where]=leaf(where,*blocks[where],new)
 def tree(leaves):
  v=leaves[:];n=1
  while n<len(v):n*=2
  v += [sha(canonical(['pad',i]))for i in range(len(v),n)]
  ts=[v]
  while len(v)>1:
   v=[sha(canonical(['internal',a,b]))for a,b in zip(v[::2],v[1::2])];ts.append(v)
  return ts
 t,u=tree(leaves),tree(wrong);assert t[-1][0]!=u[-1][0]
 ind=0;messages=2 # two root hashes
 for k in range(len(t)-2,-1,-1):
  messages+=4 # each party sends pair
  ind=ind*2+(t[k][ind*2]==u[k][ind*2])
 assert ind==where
 a,b=blocks[ind];m=Machine.restore(d2,'ordinary',s2[a]);replay=[]
 for _ in range(b-a):m.step();replay.append(m.pop_output())
 replay=b''.join(replay);assert m.snapshot()==s2[b] and replay==old and replay!=new
 out.append(dict(case='real-run-dispute',status='DETECTED',full_transitions=len(c2),blocks=len(blocks),bad_block=ind,cut=[a,b],replayed_transitions=b-a,hash_messages=messages,hash_wire_bytes=messages*32,open_checkpoint_bytes=len(s2[a])+len(s2[b]),correct_record_bytes=len(old),wrong_record_bytes=len(new),root=t[-1][0],wrong_root=u[-1][0],record_digest=sha(old),wrong_record_digest=sha(new),first_difference=next(i for i,(x,y) in enumerate(zip(old,new)) if x!=y)))
 print(json.dumps(out,indent=2))
if __name__=='__main__':main()
