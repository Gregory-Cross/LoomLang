import Proved03
namespace LoomE4.Allowance620
open First03

theorem bits_mono {x y : Nat} (h:x≤y) : bits x≤bits y := by
  by_cases hx:x=0
  · subst x
    by_cases hy:y=0 <;> simp [bits,hy]
  · have hy:y≠0:=by omega
    have hlog:x.log2≤y.log2 := (Nat.le_log2 hy).mpr (Nat.le_trans (Nat.log2_self_le hx) h)
    simp [bits,hx,hy]; omega

def P (D:Nat):Nat := bits (4*D+4)
theorem pw_bound {x y D:Nat} (hx:bits x≤D) (hy:bits y≤D) : pw (bits x) (bits y)≤P D := by
  unfold pw P
  apply bits_mono
  omega

theorem cmp_bound {x y D:Nat} (hx:bits x≤D) (hy:bits y≤D) :
    (compareQuote x y).price≤⟨4*D+4+4*P D,2⟩ := by
  have hw:=pw_bound hx hy
  have hm: max (bits x) (bits y)≤D := Nat.max_le.mpr ⟨hx,hy⟩
  constructor <;> simp only [compareQuote] <;> split <;> simp [Quote.price,Quote.known] <;> omega

theorem add_bound {x y D:Nat} (hx:bits x≤D) (hy:bits y≤D) (hz:bits (x+y)≤D) :
    (addQuote x y).price≤⟨5*D+3+4*P D,D⟩ := by
  have hw:=pw_bound hx hy
  have hm: max (bits x) (bits y)≤D := Nat.max_le.mpr ⟨hx,hy⟩
  constructor <;> simp [addQuote,Quote.price] <;> omega

theorem sub_bound {x y D:Nat} (hx:bits x≤D) (hy:bits y≤D) :
    (subQuote x y).price≤⟨5*D+2+4*P D,D⟩ := by
  have hw:=pw_bound hx hy
  have hm: max (bits x) (bits y)≤D := Nat.max_le.mpr ⟨hx,hy⟩
  have hz: bits (x-y)≤D:=Nat.le_trans (bits_mono (Nat.sub_le x y)) hx
  constructor <;> simp [subQuote,Quote.price] <;> omega

def turnW (D:Nat):Nat := 14*D+15+12*P D
def turnC (D:Nat):Nat := 2*D+2
theorem numeric_le (D:Nat) (hD:1≤D) (n:Nat) (hn:bits n≤D) (hs:bits (First03.total n)≤D) :
    numericPrice n ≤ ⟨(n+1)*turnW D,(n+1)*turnC D⟩ := by
  have h0: bits 0≤D := by exact hD
  have h1: bits 1≤D := by exact hD
  induction n with
  | zero =>
    have hc:=cmp_bound h0 h0
    have hw:=hc.1
    have hc2:=hc.2
    simp [Quote.price] at hw hc2
    constructor <;> simp only [numericPrice,Pair.add_W,Pair.add_C,localQuote,literalQuote,Quote.price,Quote.known] <;> simp only [Nat.zero_add,Nat.one_mul,Nat.add_zero] <;> simp [turnW,turnC] <;> omega
  | succ n ih =>
    have hnm: bits n≤D:=Nat.le_trans (bits_mono (by omega : n≤n+1)) hn
    have htm: bits (First03.total n)≤D:=Nat.le_trans (bits_mono (by simp [First03.total])) hs
    have hb:=ih hnm htm
    have hc:=cmp_bound hn h0
    have hd:=sub_bound hn h1
    have ht:=add_bound hn htm (show bits (n+1+First03.total n)≤D from hs)
    have hbw:=hb.1
    have hbc:=hb.2
    have hcw:=hc.1
    have hcc:=hc.2
    have hdw:=hd.1
    have hdc:=hd.2
    have htw:=ht.1
    have htc:=ht.2
    simp [Quote.price] at hcw hcc hdw hdc htw htc
    constructor <;>
      simp only [numericPrice,Pair.add_W,Pair.add_C,localQuote,literalQuote,callQuote,Quote.price,Quote.known] <;>
      simp only [Nat.add_mul] at * <;>
      simp [turnW,turnC] at * <;> omega

def Dsum (n : Nat) : Nat := bits (n*(n+1)+2)
def sumAllowance (n : Nat) : Pair := ⟨3+(n+1)*turnW (Dsum n),(n+1)*turnC (Dsum n)⟩
theorem enough_width (n:Nat) : 1≤Dsum n := by
 unfold Dsum bits; split <;> omega
theorem sum_price_le (n:Nat) : First03.price (.nat n)≤sumAllowance n := by
  have hnle : n≤n*(n+1)+2 := by
    calc
      n=n*1 := by simp
      _≤n*(n+1) := Nat.mul_le_mul_left n (by omega)
      _≤_ := by omega
  have htle : First03.total n≤n*(n+1)+2 := by
    have h:=twice_total n
    omega
  have hb:=numeric_le (Dsum n) (enough_width n) n (bits_mono hnle) (bits_mono htle)
  constructor <;> simp [First03.price,bodyPrice,sumAllowance,Pair.add_W,Pair.add_C,entryQuote,localQuote,callQuote,Quote.price,Quote.known]
  · have h : (numericPrice n).W ≤ (n+1)*turnW (Dsum n) := hb.1
    omega
  · exact hb.2

theorem covers_sum (n:Nat) (k:Pair) (h:sumAllowance n≤k) :
    ∃ o, Runs First03.program none (.nat n) k o ∧
      (∀ o', Runs First03.program none (.nat n) k o'→o'=o) ∧
      o.result=.returned (.nat (First03.total n)) ∧
      LoomE4.total o.trace=First03.price (.nat n) ∧ k=First03.price (.nat n)+o.bal := by
  have hb:=sum_price_le n
  have hc: First03.price (.nat n)≤k:=⟨Nat.le_trans hb.1 h.1,Nat.le_trans hb.2 h.2⟩
  obtain ⟨o,hr,hu,hret,_⟩:=First03.whole (.nat n) k
  exact ⟨o,hr,hu,hret hc⟩
#print axioms sum_price_le
#print axioms covers_sum
end LoomE4.Allowance620
