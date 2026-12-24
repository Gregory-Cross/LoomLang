from pathlib import Path
import re,sys
root=Path(sys.argv[1]);out=Path(sys.argv[2]);out.mkdir(exist_ok=True,parents=True)
for p in (root/'PackedSem604.lean',root/'TrialSem604.lean',root/'NetSem.lean'):
 if not p.exists():continue
 s=p.read_text().replace('import ', 'import Kit608\nimport ',1)
 s=re.sub(r'(theorem (?:eq_sem|lt_sem) [^\n]+:= by\n(?:.*\n){2})  cases x <;> cases y <;> try rfl\n  rename_i a b\n  by_cases h:a<b\n  · simp [^\n]+\n  · by_cases he:a=b <;> simp [^\n]+',lambda m:m[1]+'  order_cases608 x y '+('ebit' if 'eq_sem' in m[1] else 'lbit'),s)
 s=re.sub(r'(theorem guard_nat [\s\S]+? := by\n)  by_cases h:a<1\n  · simp [^\n]+\n  · by_cases he:a=1 <;> simp [^\n]+',r'\1  exact Kit608.guard_nat a yes no',s)
 for name in ['shl_nat','shr_nat','bor_nat','band_nat','bxor_nat','mul_nat','divmod_nat','rem_get']:
  s=re.sub(r'(theorem '+name+r'[^\n]+):=rfl',lambda m:m[1]+':=Kit608.'+name+' '+('k p' if name in ['divmod_nat','rem_get'] else 'a b'),s)
 s=s.replace(':=by rw [Nat.shiftLeft_eq];simp',':=Kit608.one_shl n',1)
 (out/p.name).write_text(s)
