import BoundLoop681
namespace LoomE4.PellBound681
set_option maxRecDepth 30000

def loopTemps (B d a0 L i mp dp ap p2 p1 q2 q1 odd mode x y m z a:Nat):List Nat:=
 [0,1,2,3,d,a0,L,i,mp,dp,ap,p2,p1,q2,q1,odd,mode,x,y,m,z,a,
 m+mp,ap*dp,m*m,dp*z,m*m+dp*z,a*z,a0+m,a+1,(a+1)*z,
 ap*p1,ap*q1,ap*p1+p2,ap*q1+q2,1-odd,i+1,a0+a0]

/-- All actual natural temporaries of one entered typed row, including
every product or sum that can be formed before rejection. The H cap is
the prior frozen uniform formula with B including the raw mode width. -/
theorem BoundLoop.temps {B d a0 x y mode:Nat}{rows:List Row}
 {i mp dp ap p2 p1 q2 q1 odd:Nat}(h:BoundLoop B d a0 x y mode rows i mp dp ap p2 p1 q2 q1 odd)
 {m z a:Nat}(hi:i<rows.length)(hrow:(m,z,a)∈rows):
 ∀ v∈loopTemps B d a0 rows.length i mp dp ap p2 p1 q2 q1 odd mode x y m z a,
 bits v≤wideH B rows.length:=by
 obtain ⟨hm,hz,ha⟩:=h.hrows (m,z,a) hrow
 obtain ⟨hMMp,hAP,hMM,hDZ,hSum,hAz,hA0M,hA1,hA1z,hAzz,h2A⟩:=
   raw_row_widths h.hB h.hd h.ha0 h.hmp h.hdp h.hap hm hz ha
 have hRaw:=wideH_raw B rows.length
 have hCurr:=wideH_conv B rows.length i h.hi
 have hNext:=wideH_conv B rows.length (i+1) (by omega)
 have hCnext:=convWidth_step B i
 have hiB:=Nat.le_trans (bits_mono h.hi) h.hL
 have hiNext:=Nat.le_trans (bits_mono (show i+1≤rows.length by omega)) h.hL
 have hodd:=Nat.le_trans (bits_mono h.hodd) (show bits 1≤1 by decide)
 have hoddNext:=Nat.le_trans (bits_mono (Nat.sub_le 1 odd)) (show bits 1≤1 by decide)
 have hPmul:=mul_width_le h.hap h.hp1
 have hQmul:=mul_width_le h.hap h.hq1
 have hPnext:=recurrence_width h.hap h.hp1 h.hp2
 have hQnext:=recurrence_width h.hap h.hq1 h.hq2
 have hA0A0:=add_width_same h.ha0 h.ha0
 have h0:bits 0=1:=by decide
 have h1:bits 1=1:=by decide
 have h2:bits 2=2:=by decide
 have h3:bits 3=2:=by decide
 have hB:=h.hB
 simp only [Prod.fst,Prod.snd] at hm hz ha hMMp hMM hDZ hSum hAz hA0M hA1 hA1z hAzz
 intro v hv
 simp only [loopTemps,List.mem_cons,List.not_mem_nil,or_false] at hv
 rcases hv with hval|hval|hval|hval|hval|hval|hval|hval|hval|hval|hval|hval|hval|hval|hval|hval|hval|hval|hval|hval|hval|hval|hval|hval|hval|hval|hval|hval|hval|hval|hval|hval|hval|hval|hval|hval|hval|hval
 all_goals
  subst v
  first
  | exact Nat.le_trans h.hd (by omega)
  | exact Nat.le_trans h.ha0 (by omega)
  | exact Nat.le_trans h.hL (by omega)
  | exact Nat.le_trans hiB (by omega)
  | exact Nat.le_trans h.hmp (by omega)
  | exact Nat.le_trans h.hdp (by omega)
  | exact Nat.le_trans h.hap (by omega)
  | exact Nat.le_trans h.hp2 (by omega)
  | exact Nat.le_trans h.hp1 (by omega)
  | exact Nat.le_trans h.hq2 (by omega)
  | exact Nat.le_trans h.hq1 (by omega)
  | exact Nat.le_trans h.hmode (by omega)
  | exact Nat.le_trans h.hx (by omega)
  | exact Nat.le_trans h.hy (by omega)
  | omega
#print axioms BoundLoop.temps
end LoomE4.PellBound681
