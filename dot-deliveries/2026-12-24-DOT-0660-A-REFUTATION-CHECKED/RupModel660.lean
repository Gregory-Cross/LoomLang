import RupValues660
import Scan660
namespace LoomE4.Rup660
open RupGraph660 Refutation660
set_option maxRecDepth 100000
set_option maxHeartbeats 70000000

def walkCode (cs:List (List Nat))(hs:List Nat)(cur:Nat):Nat→Nat→Nat→Nat
 | 0,_,_=>0
 | fuel+1,j,m=>let l:=atN hs j
   if l<cur then
    let c:=atR cs l
    let p:=scanCode c c.length m 0 0
    if p.1=0 then (if fuel=0 then 1 else 0)
    else if p.1=1 then (if fuel=0 then 0 else walkCode cs hs cur fuel (j+1) (setBit m p.2))
    else 0
   else 0


def stepCode (cs hs:List (List Nat))(init:Nat):Nat→Nat→Nat
 | 0,_=>1
 | fuel+1,cur=>let c:=atR cs cur;let h:=atR hs (cur-init)
   if walkCode cs h cur h.length 0 (assumeCode c c.length 0)=1 then stepCode cs hs init fuel (cur+1) else 0


def mainCode (n init:Nat)(cs hs:List (List Nat)):Nat:=
 if init<cs.length then if hs.length=cs.length-init then if (atR cs (cs.length-1)).length=0 then
 if vTable cs n cs.length=1 then stepCode cs hs init (cs.length-init) init else 0 else 0 else 0 else 0

def PrefixModel (a:Assignment)(cs:List (List Nat))(cur:Nat):Prop:=∀ i<cur,Satisfied a (atR cs i)

theorem walk_sound (cs:List (List Nat))(hs:List Nat)(cur fuel j m:Nat)(a:Assignment)
 (hm:PrefixModel a cs cur)(he:Extends a m)(h:walkCode cs hs cur fuel j m=1):False := by
 induction fuel generalizing j m with
 | zero=>simp [walkCode] at h
 | succ fuel ih=>
   let l:=atN hs j
   let c:=atR cs l
   let p:=scanCode c c.length m 0 0
   by_cases hl:l<cur
   · have hc:=hm l hl
     by_cases h0:p.1=0
     · exact falseUnder_no_model he (scan_conflict (c:=c) (m:=m) (u:=0) h0) hc
     · by_cases h1:p.1=1
       · by_cases hf:fuel=0
         · simp [walkCode,l,c,p,hl,h0,h1,hf] at h
         · have hu:=scan_unit (c:=c) (m:=m) (u:=0) h1
           have hh:walkCode cs hs cur fuel (j+1) (setBit m p.2)=1:=by simpa [walkCode,l,c,p,hl,h0,h1,hf] using h
           exact ih _ _ (extends_setBit he (unitUnder_forced he hu hc)) hh
       · simp [walkCode,l,c,p,hl,h0,h1] at h
   · simp [walkCode,l,c,p,hl] at h

theorem step_sound (cs hs:List (List Nat))(init fuel cur:Nat)(a:Assignment)
 (hc:cur+fuel≤cs.length)(hm:PrefixModel a cs cur)(h:stepCode cs hs init fuel cur=1):
 PrefixModel a cs (cur+fuel) := by
 induction fuel generalizing cur with
 | zero=>simpa using hm
 | succ fuel ih=>
   let c:=atR cs cur
   let hs0:=atR hs (cur-init)
   have hw:walkCode cs hs0 cur hs0.length 0 (assumeCode c c.length 0)=1:=by
     by_cases h1:walkCode cs hs0 cur hs0.length 0 (assumeCode c c.length 0)=1
     · exact h1
     · simp [stepCode,c,hs0,h1] at h
   have hcur:Satisfied a c := by
     apply Classical.byContradiction
     intro hc0
     exact walk_sound cs hs0 cur hs0.length 0 _ a hm (assume_extends a c c.length 0 (by omega) (extends_zero a) hc0) hw
   have hnext:PrefixModel a cs (cur+1) := by
     intro i hi
     by_cases e:i=cur
     · subst i;exact hcur
     · exact hm i (by omega)
   have hrest:stepCode cs hs init fuel (cur+1)=1:=by simpa [stepCode,c,hs0,hw] using h
   have hfin:=ih (cur+1) (by omega) hnext hrest
   simpa only [Nat.add_assoc,Nat.add_comm 1 fuel] using hfin

theorem main_sound (n init:Nat)(cs hs:List (List Nat))(h:mainCode n init cs hs=1):
 ¬∃ a:Assignment, PrefixModel a cs init := by
 intro ha
 obtain ⟨a,hm⟩:=ha
 have hi:init<cs.length:=by by_cases hi:init<cs.length;exact hi;simp [mainCode,hi] at h
 have hh:hs.length=cs.length-init:=by by_cases hh:hs.length=cs.length-init;exact hh;simp [mainCode,hi,hh] at h
 have hz:(atR cs (cs.length-1)).length=0:=by by_cases hz:(atR cs (cs.length-1)).length=0;exact hz;simp [mainCode,hi,hh,hz] at h
 have hv:vTable cs n cs.length=1:=by by_cases hv:vTable cs n cs.length=1;exact hv;simp [mainCode,hi,hh,hz,hv] at h
 have hs0:stepCode cs hs init (cs.length-init) init=1:=by simpa [mainCode,hi,hh,hz,hv] using h
 have hf:=step_sound cs hs init (cs.length-init) init a (by omega) hm hs0
 have hlast:=hf (cs.length-1) (by omega)
 have hnil:atR cs (cs.length-1)=[]:=List.length_eq_zero_iff.mp hz
 simp [hnil,Satisfied] at hlast


#print axioms walk_sound
#print axioms step_sound
#print axioms main_sound
end LoomE4.Rup660
