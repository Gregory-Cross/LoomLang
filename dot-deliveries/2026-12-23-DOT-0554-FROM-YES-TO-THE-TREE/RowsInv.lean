import Flags
import CheckInv
import Pow
import Prod
namespace LoomE3.ShelfPrime
open LoomE3.Invert
def REnv (n lim g : Nat) (fs : List Value) (i prev acc len : Nat) : List Value :=
  [.nat n,.nat lim,.nat g,.tuple fs,.nat i,.nat prev,.nat acc,.nat len]

inductive RowFacts (n lim g : Nat) (fs : List Value) (i prev acc len : Nat) (out : Value) : Prop where
  | done : i=len → acc=lim → RowFacts n lim g fs i prev acc len out
  | next {q k t : Nat} {child payload : Value}
      (hi:i<len) (hprev:prev<q) (hq:0<q) (hqn:q<n) (hk:0<k) (hkl:k≤lim)
      (ht:0<t) (htl:t≤lim) (hqt:q*t=lim) (hu:g^t%n≠1)
      (hrow:fs[i]?=some (.tuple [.nat q,.nat k,.nat t,child]))
      (ha:0<capped lim acc q k)
      (hc:Eval program [.nat q,child] primeBody (.case truth 1 payload))
      (tail:Eval program (REnv n lim g fs (i+1) q (capped lim acc q k) len) rowsBody out) :
      RowFacts n lim g fs i prev acc len out

theorem rowsFact (n lim g : Nat) (fs : List Value) (i prev acc len : Nat) (outPayload : Value)
    (hn:1<n) (hg:g<n) (ha:acc≤lim) (hlen:len=fs.length)
    (h:Eval program (REnv n lim g fs i prev acc len) rowsBody (.case truth 1 outPayload)) :
    RowFacts n lim g fs i prev acc len (.case truth 1 outPayload) := by
  have hf := truthTagNotFalse outPayload
  have hn0 := truthTagNotNone outPayload
  obtain ⟨x,y,e,hx,hy,he,h⟩ := compareCaseInv h hn0
  have hx' := knownLoc hx rfl
  have hy' := knownLoc hy rfl
  simp at hx' hy'
  subst x; subst y
  by_cases hi:i<len
  · simp [kOrder,hi,findArm] at he
    subst e
    obtain ⟨row,hget,h⟩ := letInv h
    have hidx : i<fs.length := by omega
    let row0 := fs[i]'hidx
    have hr0 : fs[i]?=some row0 := List.getElem?_eq_getElem hidx
    obtain ⟨wa,wb,hwa,hwb,heGet⟩ := getInv hget
    have hwa' := knownLoc hwa (w:=.tuple fs) rfl
    have hwb' := knownLoc hwb (w:=.nat i) rfl
    rw [hwa',hwb'] at heGet
    have hr : row=row0 := by simpa [getEvent,hr0] using heGet
    subst row
    obtain ⟨l,z,hl,hz,hflag,h⟩ := cmpGuardInv (b0:=false) (b1:=true) (b2:=false) h hf hn0
    obtain ⟨xs,hxs,hxl⟩ := lengthNatural hl
    have hrowEq := knownLoc hxs rfl
    have hz' := litInv hz
    simp at hz'
    subst z
    have hxl4 : xs.length=4 := by have he := flagEQ hflag; omega
    rcases xs with _ | ⟨qv,xs⟩
    · simp at hxl4
    rcases xs with _ | ⟨kv,xs⟩
    · simp at hxl4
    rcases xs with _ | ⟨tvv,xs⟩
    · simp at hxl4
    rcases xs with _ | ⟨child,xs⟩
    · simp at hxl4
    have hnil : xs.length=0 := by change xs.length+1+1+1+1=4 at hxl4; omega
    have hnil := List.length_eq_zero_iff.mp hnil
    subst xs
    -- Row value is now known tuple from the length guard. Keep exact indexed fact.
    have hrow0 : row0=.tuple [qv,kv,tvv,child] := by simpa [getEvent,hr0] using hrowEq.symm
    rw [hrow0] at hr0
    rw [←hrowEq] at h
    obtain ⟨q0,hget,h⟩ := letInv h
    have hq0 := knownGet hget rfl rfl
    subst q0
    obtain ⟨k0,hget,h⟩ := letInv h
    have hk0 := knownGet hget rfl rfl
    subst k0
    obtain ⟨t0,hget,h⟩ := letInv h
    have ht0 := knownGet hget rfl rfl
    subst t0
    obtain ⟨c0,hget,h⟩ := letInv h
    have hc0 := knownGet hget rfl rfl
    subst c0
    obtain ⟨q,z,hq,hz,hflag,h⟩ := cmpGuardInv (b0:=false) (b1:=true) (b2:=true) h hf hn0
    have hq' := knownLoc hq rfl
    subst qv
    obtain ⟨k,z,hk,hz,hflag,h⟩ := cmpGuardInv (b0:=false) (b1:=true) (b2:=true) h hf hn0
    have hk' := knownLoc hk rfl
    subst kv
    obtain ⟨t,z,ht,hz,hflag,h⟩ := cmpGuardInv (b0:=false) (b1:=true) (b2:=true) h hf hn0
    have ht' := knownLoc ht rfl
    subst tvv
    obtain ⟨hflag,h⟩ := cmpGuardKnown (b0:=false) (b1:=false) (b2:=true) h hf hn0 (.loc rfl) (.loc rfl)
    have hp : prev<q := flagGT hflag
    obtain ⟨hflag,h⟩ := cmpGuardKnown (b0:=true) (b1:=false) (b2:=false) h hf hn0 (.loc rfl) (.loc rfl)
    have hqn : q<n := flagLT hflag
    obtain ⟨hflag,h⟩ := cmpGuardKnown (b0:=false) (b1:=false) (b2:=true) h hf hn0 (.loc rfl) .lit
    have hk : 0<k := flagGT hflag
    obtain ⟨hflag,h⟩ := cmpGuardKnown (b0:=true) (b1:=true) (b2:=false) h hf hn0 (.loc rfl) (.loc rfl)
    have hkl : k≤lim := flagLE hflag
    obtain ⟨hflag,h⟩ := cmpGuardKnown (b0:=false) (b1:=false) (b2:=true) h hf hn0 (.loc rfl) .lit
    have ht : 0<t := flagGT hflag
    obtain ⟨hflag,h⟩ := cmpGuardKnown (b0:=true) (b1:=true) (b2:=false) h hf hn0 (.loc rfl) (.loc rfl)
    have htl : t≤lim := flagLE hflag
    obtain ⟨cm,hm⟩ := mulCorrect q t
    obtain ⟨hflag,h⟩ := cmpGuardKnown (b0:=false) (b1:=true) (b2:=false) h hf hn0
      (callKnown (.cons (.loc rfl) (.cons (.loc rfl) .nil)) (d:=mulDef) rfl rfl hm) (.loc rfl)
    have hqt : q*t=lim := flagEQ hflag
    obtain ⟨cp,hchild,h⟩ := guardInv h hf hn0
    have hc := callBodyInv (.cons (.loc rfl) (.cons (.loc rfl) .nil)) (d:=primeDef) rfl rfl hchild
    obtain ⟨cw,hw⟩ := powCorrect g t n hg hn
    obtain ⟨hflag,h⟩ := cmpGuardKnown (b0:=true) (b1:=false) (b2:=true) h hf hn0
      (callKnown (.cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) .nil))) (d:=powDef) rfl rfl hw) .lit
    have hu : g^t%n≠1 := flagNE hflag
    have hqpos : 0<q := by omega
    obtain ⟨ca,ha'⟩ := prodCorrect lim acc q k ha hqpos
    have h := letKnown (callKnown (.cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) .nil)))) (d:=prodDef) rfl rfl ha') h
    obtain ⟨hflag,h⟩ := cmpGuardKnown (b0:=false) (b1:=false) (b2:=true) h hf hn0 (.loc rfl) .lit
    have ha2 : 0<capped lim acc q k := flagGT hflag
    have ht' := callBodyInv (.cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) (.cons (plusVal rfl) (.cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) .nil)))))))) (d:=rowsDef) rfl rfl h
    exact .next hi hp hqpos hqn hk hkl ht htl hqt hu hr0 ha2 hc ht'
  · by_cases heq:i=len
    · simp [kOrder,hi,heq,findArm] at he
      subst e
      obtain ⟨x,y,e,hx,hy,he,h⟩ := compareCaseInv h hn0
      have hx' := knownLoc hx rfl
      have hy' := knownLoc hy rfl
      simp at hx' hy'
      subst x; subst y
      by_cases hlt:acc<lim
      · simp [kOrder,hlt,findArm] at he
        subst e
        exact False.elim (hf (litInv h))
      · by_cases hac:acc=lim
        · exact .done heq hac
        · simp [kOrder,hlt,hac,findArm] at he
          subst e
          exact False.elim (hf (litInv h))
    · simp [kOrder,hi,heq,findArm] at he
      subst e
      exact False.elim (hf (litInv h))

#print axioms rowsFact
end LoomE3.ShelfPrime
