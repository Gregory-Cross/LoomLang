"""Derive source-bound variants from original JSON and exact mutated sites."""
import sys,json,pathlib,copy,subprocess
root=pathlib.Path(sys.argv[1]); out=pathlib.Path(sys.argv[2]);out.mkdir(exist_ok=True)
p=json.loads((root/'examples/08-prime-proof-tree/program.json').read_text());names=list(p['program']['definitions'])
s=pathlib.Path(__file__).with_name('panel.py').read_text()
from functools import lru_cache
exec(s[s.index('leaf={'):s.index('def cap():')]);exec(s[s.index('faults=['):s.index("if sys.argv[4]=='faults':")])
def cert_expr(c):
 if c==leaf:return '(.case ⟨"pcert",2⟩ 0 .empty)'
 rows=', '.join('(.tuple [.nat %d,.nat %d,.nat %d,%s])'%(r['q'],r['k'],r['t'],cert_expr(r['proof'])) for r in c['factors'])
 return '(.case ⟨"pcert",2⟩ 1 (.tuple [.nat %d,.tuple [%s]]))'%(c['g'],rows)
for i,(name,d,s,repl,n,c) in enumerate(faults):
 m=copy.deepcopy(p);m['program']['definitions'][d]['sites'][s]=repl
 j=out/f'Mutant{i}.json';j.write_text(json.dumps(m))
 text=subprocess.check_output([sys.executable,'-B',str(pathlib.Path(__file__).with_name('resolve.py')),str(j)],text=True)
 body=next(l for l in text.splitlines() if l.startswith('def '+d+'Body')).replace('def '+d+'Body','def mutantBody')
 defs=f'''import PrimeBridge
namespace LoomE3.ShelfPrime
open _root_.ShelfPrime
set_option maxRecDepth 50000
set_option maxHeartbeats 10000000
{body}
def mutant : Program := {{ program with defs := program.defs.set {names.index(d)} ⟨"{d}", {len(p["program"]["definitions"][d]["parameters"])}, .plain mutantBody⟩ }}
def x : Value := question {n} {cert_expr(c)}
def result (P : Program) := (runFor P none 30000 (start x ⟨1000000,1000000⟩)).map Outcome.result
theorem lawful : result program = some (.returned (.case truth 0 .empty)) := rfl
theorem mutatedFalseYes : result mutant = some (.returned yes) := rfl
theorem composite : ¬ PrimeNat {n} := by
  intro h
  rcases h.2 {2 if n==4 else 3} (by decide) with h | h <;> omega
theorem semanticCounterexample : ¬ (∀ v σ grant out, Runs mutant σ v grant out → out.result = .returned yes → ∃ m c, v=question m c ∧ PrimeNat m) := by
  intro universal
  have hres := mutatedFalseYes
  unfold result at hres
  generalize he : runFor mutant none 30000 (start x ⟨1000000,1000000⟩) = o at hres
  cases o with
  | none => cases hres
  | some o =>
    have hyes : o.result = .returned yes := Option.some.inj hres
    have hr : Runs mutant none x ⟨1000000,1000000⟩ o := runFor_ends he
    obtain ⟨m,c,hm,hp⟩ := universal x none _ _ hr hyes
    have hn : m = {n} := by simp [x,question] at hm; omega
    exact composite (hn ▸ hp)
#print axioms semanticCounterexample
end LoomE3.ShelfPrime
'''
 (out/f'Fault{i}.lean').write_text(defs)
