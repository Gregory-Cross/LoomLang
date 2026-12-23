import json,time
D=json.load(open('CLOSURE.json'));M=json.load(open('MAPS.json'))
maps={op:[tuple(a) for a,b in ms] for op,ms in M.items()}
S=[{tuple(t) for t in ts} for p,ts in D['states']]
def trans(s,m):
 x,h,z=s;L,a,A,C,d=m;H=h+2*A-a
 return x+L-2*d,H,z+a*x+2*C-H*L
def norm(s):return sum(abs(x) for x in s),s
# A: reduce every existing state set to its D=0 goals, check original edge inclusions.
goals=[{s for s in ss if s[1]==s[2]==0} for ss in S]
bad=[]
for i,op,j in D['edges']:
 im={trans(s,m) for s in goals[i] for m in maps[op]}
 if not goals[j]<=im:bad.append((i,op,j,sorted(goals[j]-im)))
print('goal-only bad edges',len(bad),'first',bad[:4])
# B: small certificate via adding one predecessor per required target state in existing graph.
start=time.monotonic()
T=[{min(g,key=norm)} for g in goals];added=0
# Precompute map inverse for each source edge. This is bounded, and only
# selects witnesses from previously generated state sets and maps.
pre={}
for i,op,j in D['edges']:
 d={}
 for s in S[i]:
  for m in maps[op]:
   t=trans(s,m)
   if t in S[j]:d.setdefault(t,set()).add(s)
 assert set(d)==S[j],(i,op,j)
 pre[i,op,j]=d
 if time.monotonic()-start>90:print('90s cap precompute');raise SystemExit
rounds=0
while True:
 rounds+=1;changed=False
 for i,op,j in D['edges']:
  for t in sorted(T[j]):
   ps=pre[i,op,j][t]
   if T[i]&ps:continue
   T[i].add(min(ps,key=norm));changed=True;added+=1
  if time.monotonic()-start>90:print('90s cap propagation');raise SystemExit
 if not changed:break
for i,op,j in D['edges']:
 assert T[j]<={trans(s,m) for s in T[i] for m in maps[op]}
assert all(T[i]&goals[i] for i in range(len(T)))
print('trimmed counts',len(T),sum(map(len,T)),'max',max(map(len,T)),'rounds',rounds,'s',time.monotonic()-start)
json.dump({'roots':D['roots'],'box':D['box'],'states':[(D['states'][i][0],sorted(t)) for i,t in enumerate(T)],'edges':D['edges']},open('TRIMMED.json','w'),separators=(',',':'))
