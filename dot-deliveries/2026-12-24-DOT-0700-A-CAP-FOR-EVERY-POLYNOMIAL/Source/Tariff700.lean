import LoomE4.Width
import Graph692Candidate
import LoomE4.Allowance
namespace LoomE4.PolyCap700
set_option maxRecDepth 100000
set_option maxHeartbeats 10000000
def kw (b:Nat):Nat:=bits (4*b+4)
def qcap (b:Nat):Pair:=⟨4*b+4+4*kw b,2⟩
def acap (b:Nat):Pair:=⟨5*b+3+4*kw b,b⟩
def scap (b:Nat):Pair:=⟨5*b+2+4*kw b,b⟩
def mcap (b:Nat):Pair:=⟨b*b+10*b+8*kw b,b⟩
def dcap (b:Nat):Pair:=⟨b*b+10*b+10+8*kw b,2*b+3⟩
def gcap (b:Nat):Pair:=⟨b+2,0⟩
def lcap (b:Nat):Pair:=⟨b+1,b⟩
def tcap (b:Nat):Pair:=⟨3*b+4,4⟩
theorem pw_bound (b x y:Nat)(hx:bits x≤b)(hy:bits y≤b):pw (bits x) (bits y)≤kw b:=bits_mono (by omega)
theorem compare_cap (b x y:Nat)(hx:bits x≤b)(hy:bits y≤b):(compareQuote x y).price≤qcap b:=by
 have h:=pw_bound b x y hx hy
 unfold compareQuote qcap
 dsimp
 split <;> simp only [Quote.price,Quote.known,Pair.le_def] <;> omega
theorem add_cap (b x y:Nat)(hx:bits x≤b)(hy:bits y≤b)(hz:bits (x+y)≤b):(addQuote x y).price≤acap b:=by
 have h:=pw_bound b x y hx hy
 have hm:max (bits x) (bits y)≤b:=by omega
 simp [addQuote,Quote.price,acap,Pair.le_def]
 omega
theorem sub_cap (b x y:Nat)(hx:bits x≤b)(hy:bits y≤b):(subQuote x y).price≤scap b:=by
 have h:=pw_bound b x y hx hy
 have hm:max (bits x) (bits y)≤b:=by omega
 have hz:=bits_mono (Nat.sub_le x y)
 simp [subQuote,Quote.price,scap,Pair.le_def]
 omega
theorem mul_cap (b x y:Nat)(hx:bits x≤b)(hy:bits y≤b)(hz:bits (x*y)≤b):(mulQuote x y).price≤mcap b:=by
 have h:=pw_bound b x y hx hy
 have hm:=Nat.mul_le_mul hx hy
 simp [mulQuote,Quote.price,mcap,Pair.le_def]
 omega
theorem div_cap (b x y:Nat)(hx:bits x≤b)(hy:bits y≤b):(divmodQuote x y).price≤dcap b:=by
 have h:=pw_bound b x y hx hy
 have hb:1≤b:=Nat.le_trans (bits_pos x) hx
 have hq:=bits_mono (Nat.div_le_self x y)
 have hr:=bits_mono (Nat.mod_le x y)
 unfold divmodQuote dcap
 dsimp
 split
 · simp [Quote.price,Quote.known,Pair.le_def];omega
 · split
   · simp [Quote.price,Quote.known,Pair.le_def];omega
   · have hK:bits x-bits y+1≤b:=by have :=bits_pos y;omega
     have hmul:=Nat.mul_le_mul hK (show bits y+1+1≤b+2 by omega)
     have hm : (bits x-bits y+1)*(bits y+1+1)≤b*b+2*b:=by
       calc
        _ ≤ b*(b+2) := hmul
        _ = b*b+2*b := by rw [Nat.mul_add,Nat.mul_comm b 2]
     simp [Quote.price,Pair.le_def]
     omega
theorem get_cap (b i:Nat)(xs:List Value)(hi:bits i≤b)(h:i<xs.length):
    (getEvent (.tuple xs) (.nat i)).1.price≤gcap b:=by
 simp [getEvent,List.getElem?_eq_getElem h,Quote.price,Quote.known,gcap,Pair.le_def];omega
theorem length_cap (b:Nat)(xs:List Value)(h:bits xs.length≤b):
    (lengthEvent (.tuple xs)).1.price≤lcap b:=by
 simp [lengthEvent,Quote.price,Quote.known,lcap,Pair.le_def,h];omega
theorem tuple_cap (b x y z:Nat)(hx:bits x≤b)(hy:bits y≤b)(hz:bits z≤b):
    (tupleQuote [.nat x,.nat y,.nat z]).price≤tcap b:=by
 simp [tupleQuote,Value.h,Quote.price,Quote.known,tcap,Pair.le_def];omega
#print axioms compare_cap
#print axioms add_cap
#print axioms sub_cap
#print axioms mul_cap
#print axioms div_cap
#print axioms get_cap
#print axioms length_cap
#print axioms tuple_cap
end LoomE4.PolyCap700
