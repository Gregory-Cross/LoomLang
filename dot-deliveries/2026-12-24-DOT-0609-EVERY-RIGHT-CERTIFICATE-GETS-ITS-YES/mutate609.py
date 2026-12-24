from pathlib import Path
import sys
s=Path(sys.argv[1]).read_text();out=Path(sys.argv[2])
reps=[
 [('↔\n ∃ n rs w,v=question n rs 0 w','→\n ∃ n rs w,v=question n rs 0 w'),(' sat_any_iff v',' (sat_any_iff v).1')],
 [('↔\n ∃ n rs w,v=question n rs 1 w ∧ Valid n rs ∧ w<2^rs.length ∧ combine rs w=2^n :=\n unsat_any_iff v','→\n ∃ n rs w,v=question n rs 1 w ∧ Valid n rs ∧ w<2^rs.length := by\n  intro h\n  obtain ⟨n,rs,w,e,hv,hw,_⟩:=(unsat_any_iff v).1 h\n  exact ⟨n,rs,w,e,hv,hw⟩')],
 [('Prop:=Valid n rs','Prop:=True')],
 [('Bool:=RowsMath.dot n r w','Bool:=false')],
 [(' Returns program (question n rs 0 w) (if',' ∃ p,Returns program (question n rs 0 w) (if'),('(entryQuote.price+Price.mainSatPrice n rs w) :=\n Price.mainSatReturns n rs w hv hw','p :=\n ⟨_,Price.mainSatReturns n rs w hv hw⟩')],
 [('{σ k o v} (h:Runs program σ','{k o v} (h:Runs program none')]
]
for i,rr in enumerate(reps,1):
 a=s
 for old,new in rr:
  assert a.count(old)==1,(i,old,a.count(old))
  a=a.replace(old,new)
 p=out/f'M{i}'/'Shelf4/Rows/Claims609.lean';p.parent.mkdir(parents=True,exist_ok=True);p.write_text(a)
