"""Generate only frozen ordinary panel; no search or runtime adaptive inputs."""
from pathlib import Path
P=Path(__file__).parent/'lean';P.mkdir(exist_ok=True)
common="""import Lean
namespace Ordinary
def allOK : List Bool → Prop
  | [] => True
  | b :: bs => b = true ∧ allOK bs
theorem allOK_iff (bs : List Bool) : allOK bs ↔ bs.all id = true := by
  induction bs with
  | nil => simp [allOK]
  | cons b bs ih => cases b <;> simp [allOK, ih]
def graphListRow (r : List Nat) (cs : List Nat) (i : Nat) : Bool :=
  r.all (fun j => cs[i]! != cs[j]!)
def graphBitRow (r : Nat) (cs : List Nat) (i : Nat) : Bool :=
  (List.range cs.length).all (fun j => !(r.testBit j) || cs[i]! != cs[j]!)
def listStep (a b c : List (Nat × Bool)) (p : Nat) : Bool :=
  a.contains (p,true) && b.contains (p,false) &&
  (a.filter (· != (p,true)) ++ b.filter (· != (p,false))) == c
def bitStep (a b c : Nat × Nat) (p : Nat) : Bool :=
  a.1.testBit p && b.2.testBit p &&
  (((a.1 - 2^p) ||| b.1), (a.2 ||| (b.2 - 2^p))) == c
end Ordinary
open Ordinary
"""
def lean(x):
    if type(x)==list: return '['+', '.join(map(lean,x))+']'
    if type(x)==tuple: return '('+', '.join(map(lean,x))+')'
    if type(x)==bool: return str(x).lower()
    return str(x)
modes=['list-default','bits-default','bits-kernel','bits-split','bits-split-kernel']
for n in (4,8,12):
    rows=[[j for j in range(n) if abs(i-j)==1] for i in range(n)]
    colours=[i%2 for i in range(n)]
    rbits=[sum(1<<j for j in r) for r in rows]
    listclauses=[[(0,True)]]+[[(i,False),(i+1,True)] for i in range(n-1)]+[[(n-1,False)]]
    liststeps=[([(i,True)],listclauses[i+1],[(i+1,True)] if i<n-1 else [],i) for i in range(n)]
    def mask(cl):
        return tuple(sum(1<<i for i,s in cl if s==sign) for sign in (True,False))
    bitsteps=[(mask(a),mask(b),mask(c),p) for a,b,c,p in liststeps]
    for family in ('graph','refutation'):
        for mode in modes:
            isbits=mode.startswith('bits'); split='split' in mode; tactic='decide +kernel' if 'kernel' in mode else 'decide'
            if family=='graph':
                dat=rbits if isbits else rows
                rowtype='List Nat' if not isbits else 'Nat'
                prefix=f'def cs : List Nat := {lean(colours)}\ndef rows : List ({rowtype}) := {lean(dat)}\n'
                checker='graphBitRow' if isbits else 'graphListRow'
                terms=[f'{checker} rows[{i}]! cs {i}' for i in range(n)]
            else:
                cls=[mask(c) for c in listclauses] if isbits else listclauses
                cltype='Nat × Nat' if isbits else 'List (Nat × Bool)'
                steps=bitsteps if isbits else liststeps
                prefix=f'def clauses : List ({cltype}) := {lean(cls)}\ndef headClauses : List ({cltype}) := {lean([a for a,b,c,p in steps])}\ndef outputs : List ({cltype}) := {lean([c for a,b,c,p in steps])}\n'
                checker='bitStep' if isbits else 'listStep'
                terms=[f'{checker} headClauses[{i}]! clauses[{i+1}]! outputs[{i}]! {i}' for i in range(n)]
                # explicitly check certificate chain starts at clause 0, outputs feed consecutive inputs, last empty
                prefix+=f'def links : List Bool := [headClauses[0]! == clauses[0]!, '+', '.join(f'outputs[{i}]! == headClauses[{i+1}]!' for i in range(n-1))+f', outputs[{n-1}]! == {lean(mask([]) if isbits else [])}]\n'
                terms+=['links['+str(i)+']!' for i in range(n+1)]
            text=common+prefix
            text+='def checks : List Bool := ['+',\n  '.join(terms)+']\n'
            if split:
                for i,t in enumerate(terms):
                    text+=f'theorem part{i} : {t} = true := by {tactic}\n'
                proof='True.intro'
                for i in reversed(range(len(terms))):
                    proof=f'And.intro part{i} ({proof})'
                text+='theorem chunks : allOK checks := '+proof+'\n'
                text+='theorem confirmed : checks.all id = true := (allOK_iff checks).mp chunks\n'
            else:
                text+='theorem confirmed : allOK checks := by\n  unfold checks allOK\n  '+tactic+'\n'
            # allOK recursively defined Prop, decide synthesizer won't reduce arbitrarily unless unfold; use direct
            # Bool all identity for monolithic instead, same logical proposition accessible via proof term
            if not split:
                text=text.replace('theorem confirmed : allOK checks := by\n  unfold checks allOK\n  '+tactic+'\n', 'theorem confirmed : checks.all id = true := by '+tactic+'\n')
            text+='#print axioms confirmed\n'
            (P/f'{family}-{n}-{mode}.lean').write_text(text)
