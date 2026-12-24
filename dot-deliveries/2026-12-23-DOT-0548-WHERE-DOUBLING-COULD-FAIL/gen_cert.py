"""Generate finite target closure and upper witness certificate, not trusted in Lean."""
from collections import deque
from pathlib import Path
import sys
N=int(sys.argv[1]); K=int(sys.argv[2]);p=Path(sys.argv[3])
seed=(0,1);seen={seed:0};prev={};q=deque([seed]);best={0:seed,1:seed}
def bits(z):return max(1,z.bit_length())
while q:
 s=q.popleft();c=seen[s]
 zlist=({a+b for a in s for b in s}|{max(a-b,0) for a in s for b in s})-set(s)
 for z in sorted(zlist):
  d=c+bits(z)
  if d>K:continue
  t=tuple(sorted((*s,z)))
  if t not in seen:
   seen[t]=d;prev[t]=(s,bits(z));q.append(t)
   for n in t:
    if n<=2*N and (n not in best or d<seen[best[n]]):best[n]=t
assert len(best)==2*N+1
def leanS(s):return '['+', '.join(map(str,s))+']'
def path(t):
 a=[]
 while t!=seed:
  s,w=prev[t];a.append((t,w));t=s
 return list(reversed(a))
txt=[]
txt.append('def cert : List Entry := [\n'+',\n'.join(f'  ({leanS(s)}, {c})' for s,c in sorted(seen.items(),key=lambda x:(x[1],x[0])))+'\n]')
txt.append('def Ctab : Nat → Nat\n'+'\n'.join(f'  | {n} => {seen[best[n]]}' for n in range(2*N+1))+'\n  | _ => 0')
txt.append('def MaxTarget : Nat := '+str(2*N))
txt.append('def Budget : Nat := '+str(K))
txt.append('theorem cert_closed : closureOK cert Budget = true := by decide')
txt.append('theorem cert_seed : ([0,1],0) ∈ cert := by decide')
txt.append('theorem cert_lower : lowerOK cert Ctab MaxTarget = true := by decide')
txt.append('theorem claim_upper_bound : ∀ n, n ≤ MaxTarget → Ctab n ≤ Budget := by\n  intro n h\n  have hn : '+' ∨ '.join(f'n = {i}' for i in range(2*N+1))+' := by unfold MaxTarget at h; omega\n  rcases hn with '+' | '.join(['rfl']*(2*N+1))+' <;> decide')
txt.append('theorem witness_upper : ∀ n, n ≤ MaxTarget → HasCost n (Ctab n) := by\n  intro n h\n  have hn : '+' ∨ '.join(f'n = {i}' for i in range(2*N+1))+' := by unfold MaxTarget at h; omega\n  rcases hn with '+' | '.join(['rfl']*(2*N+1)))
for n in range(2*N+1):
 s=best[n];w=path(s);ws='['+', '.join(f'({leanS(t)}, {c})' for t,c in w)+']'
 txt.append(f'  · exact ⟨{leanS(s)}, by decide, replay_sound Run.seed (ws := {ws}) (by decide)⟩')
txt.append('theorem finite_doubling : ∀ n, 1 ≤ n → n ≤ '+str(N)+' → C (2*n) = C n + bits (2*n) := by\n  intro n h hn\n  have hcases : '+' ∨ '.join(f'n = {i}' for i in range(1,N+1))+' := by omega\n  rcases hcases with '+' | '.join(['rfl']*N))
for n in range(1,N+1):
 txt.append(f'  · rw [exact_of_opt (optimal_table {n} (by decide)), exact_of_opt (optimal_table (2*{n}) (by decide))]; decide')
# place common proof skeleton prior/after data, certificate theorem names defined in suffix.
p.write_text('\n\n'.join(txt)+'\n')
print('N',N,'K',K,'states',len(seen),'table',[seen[best[n]] for n in range(2*N+1)])
