from pathlib import Path
import sys,re,hashlib,json
T=Path(sys.argv[1]);E=T/'source/reference/lean/E3-shelf/Shelf';D=T/'extension';out=[]
def trans(p,q):
 s=p.read_text().replace('LoomE3','LoomE4')
 s=s.replace('import Shelf.Price.Bounds','import Rewrite698.Bounds').replace('import Shelf.Price.Rounds','import Rewrite698.Rounds').replace('import Shelf.Code.Program','import Shelf4.Code.Program')
 s=re.sub(r'(?m)^import Shelf\.Code\.Price\.(\w+)$',r'import Rewrite698.\1',s)
 if p.name=='Bit.lean':
  a=s.index('theorem xor_call '); b=s.index('\nend LoomE4.CodeAllowance',a)
  s=s[:a]+'''theorem xor_call {B x y:Nat}(hx:x<2)(hy:y<2)(hB:1≤B):
    BCall program 3 [.nat x,.nat y] (.nat ((x+y)%2)) (xorBill B) := by
  have hl : Computes program [.nat x,.nat y] (.loc ⟨"xor","s1"⟩ 0) (.nat x) localQuote.price := computes_loc rfl
  have hr : Computes program [.nat x,.nat y] (.loc ⟨"xor","s2"⟩ 1) (.nat y) localQuote.price := computes_loc rfl
  have hq := computes_xor (s:=⟨"xor","s0"⟩) hl hr
  have hc : Computes program [.nat x,.nat y] xorBody (.nat ((x+y)%2)) ⟨23,1⟩ := by
    have h1:x=0∨x=1:=by omega
    have h2:y=0∨y=1:=by omega
    rcases h1 with rfl|rfl <;> rcases h2 with rfl|rfl <;>
      exact hq
  refine ⟨xorDef,xorBody,[.nat x,.nat y],rfl,Or.inl ⟨rfl,rfl⟩,⟨_,hc,?_⟩⟩
  have hp : 5 ≤ bits (4*B+4) ∨ B < 3 := by
    by_cases h : 3 ≤ B
    · exact Or.inl (Nat.le_trans (by decide : 5≤bits 16) (bits_mono (by omega)))
    · exact Or.inr (by omega)
  have hp' : 4 ≤ bits (4*B+4) := Nat.le_trans (by decide : 4≤bits 8) (bits_mono (by omega))
  simp [xorBill,eqBill,cmpBill,Pair.le_def]
  omega
'''+s[b:]
 q.parent.mkdir(parents=True,exist_ok=True);q.write_text(s)
 out.append({'input':str(p.relative_to(T/'source')),'input_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'output':str(q.relative_to(D)),'output_sha256':hashlib.sha256(q.read_bytes()).hexdigest()})
trans(E/'Price/Bounds.lean',D/'Rewrite698/Bounds.lean')
trans(E/'Price/Rounds.lean',D/'Rewrite698/Rounds.lean')
for p in sorted((E/'Code/Price').glob('*.lean')):trans(p,D/'Rewrite698'/p.name)
print(json.dumps(out,indent=2))
