import SchurWalk664
namespace LoomE4.Rup660
open RupGraph660 Refutation660 Schur664
set_option maxRecDepth 100000
set_option maxHeartbeats 70000000
set_option linter.unusedSimpArgs false

def input664 (n c:Nat)(ds hs:List (List Nat)):Value:=.tuple [.nat n,.nat c,tableV ds,tableV hs]
def main664Code (n c:Nat)(ds hs:List (List Nat)):Nat:=
 if 0<ds.length then if hs.length=ds.length then if (atR ds (ds.length-1)).length=0 then
 if vTable ds (n*c) ds.length=1 then stepCode (full n c ds) hs (origCountCode n c) ds.length (origCountCode n c) else 0 else 0 else 0 else 0

theorem schur_main_value (n c:Nat)(ds hs:List (List Nat))
 (hc:c=2 ∨ c=3)(hlen:(originals n c).length=origCountCode n c)
 (horig:∀j<origCountCode n c,origAtCode n c j=atR (originals n c) j):
 program.value 18 [input664 n c ds hs]=some (.nat (main664Code n c ds hs)) := by
 rw [value_plain (d:=def_schurMain664) rfl rfl]
 have hcol:c=2 ∨ c=3:=hc
 have vo:=orig_count_value n c
 by_cases hi:0<ds.length
 · have g:=get_table ds (ds.length-1) (by omega)
   have vt:=table_value ds (n*c) ds.length (by omega)
   by_cases hh:hs.length=ds.length
   · have vw:=schur_steps_value n c 0 ds.length ds hs hlen horig (by omega) (by omega)
     simp [rowV,tableV,getEvent] at g
     simp only [rowV,tableV,Nat.zero_add] at vt vw
     by_cases he0:(atR ds (ds.length-1)).length=0 <;> by_cases ht:vTable ds (n*c) ds.length=1 <;>
     (rcases hc with rfl|rfl) <;>
     simp [body_schurMain664,input664,ev,evs,evArms,evElse,primEvent,orderOf,order,Value.empty,getEvent,lengthEvent,rowV,tableV,main664Code,g,vt,vw,vo,hi,hh,he0,ht,eq_comm] <;> (intro hb;split at hb <;> omega)
   · rcases hc with rfl|rfl <;>
     simp [body_schurMain664,input664,ev,evs,evArms,evElse,primEvent,orderOf,order,Value.empty,getEvent,lengthEvent,rowV,tableV,main664Code,hi,hh,eq_comm] <;> (intro hb;split at hb <;> omega)
 · rcases hc with rfl|rfl <;>
   simp [body_schurMain664,input664,ev,evs,evArms,evElse,primEvent,orderOf,order,Value.empty,getEvent,lengthEvent,rowV,tableV,main664Code,hi,eq_comm] <;> (intro hb;split at hb <;> omega)

theorem main664_sound (n c:Nat)(ds hs:List (List Nat))
 (hlen:(originals n c).length=origCountCode n c)(h:main664Code n c ds hs=1):
 ¬∃ a:Assignment,Model a (originals n c) := by
 intro ha
 obtain ⟨a,hm⟩:=ha
 let oc:=origCountCode n c
 have hl:(full n c ds).length=oc+ds.length:=by simp [full,oc,hlen]
 have hi:0<ds.length:=by by_cases hp:0<ds.length;exact hp;simp [main664Code,hp] at h
 have hh:hs.length=ds.length:=by by_cases hp:hs.length=ds.length;exact hp;simp [main664Code,hi,hp] at h
 have hz:(atR ds (ds.length-1)).length=0:=by by_cases hp:(atR ds (ds.length-1)).length=0;exact hp;simp [main664Code,hi,hh,hp] at h
 have hv:vTable ds (n*c) ds.length=1:=by by_cases hp:vTable ds (n*c) ds.length=1;exact hp;simp [main664Code,hi,hh,hz,hp] at h
 have hstep:stepCode (full n c ds) hs oc ds.length oc=1:=by simpa [main664Code,hi,hh,hz,hv,oc] using h
 have hp:PrefixModel a (full n c ds) oc:=by
   intro i hi
   have he:=append_at_left (originals n c) ds i (by dsimp [oc] at hi;omega)
   rw [full,he]
   exact hm _ (atR_mem _ _ (by dsimp [oc] at hi;omega))
 have hfin:=step_sound (full n c ds) hs oc ds.length oc a (by omega) hp hstep
 have hlast:=hfin (oc+ds.length-1) (by omega)
 have hidx:oc≤oc+ds.length-1:=by omega
 have he:=append_at_right (originals n c) ds (oc+ds.length-1) (by dsimp [oc] at hidx;omega)
 have hs0:oc+ds.length-1-oc=ds.length-1:=by omega
 rw [full,he,hlen] at hlast
 change Satisfied a (atR ds (oc+ds.length-1-oc)) at hlast
 rw [hs0,List.length_eq_zero_iff.mp hz] at hlast
 simp [Satisfied] at hlast

theorem runs_schur14 (ds hs:List (List Nat)) {k:Pair}{o:Outcome}
 (run:Runs program none (input664 14 3 ds hs) k o)(ret:o.result=.returned (.nat 1)):Schur 14 3 := by
 have hlen:(originals 14 3).length=origCountCode 14 3:=count14.2.trans count14.1.symm
 have ho:∀j<origCountCode 14 3,origAtCode 14 3 j=atR (originals 14 3) j:=originals14_lookup
 have hv:=value_of_run run ret
 change program.value 18 [input664 14 3 ds hs]=some (.nat 1) at hv
 have hm:main664Code 14 3 ds hs=1:=by simpa using (schur_main_value 14 3 ds hs (Or.inr rfl) hlen ho).symm.trans hv
 exact schur_of_no_model 14 3 (Or.inr rfl) (main664_sound 14 3 ds hs hlen hm)

theorem runs_schur5 (ds hs:List (List Nat)) {k:Pair}{o:Outcome}
 (run:Runs program none (input664 5 2 ds hs) k o)(ret:o.result=.returned (.nat 1)):Schur 5 2 := by
 have hlen:(originals 5 2).length=origCountCode 5 2:=count5.2.trans count5.1.symm
 have ho:∀j<origCountCode 5 2,origAtCode 5 2 j=atR (originals 5 2) j:=originals5_lookup
 have hv:=value_of_run run ret
 change program.value 18 [input664 5 2 ds hs]=some (.nat 1) at hv
 have hm:main664Code 5 2 ds hs=1:=by simpa using (schur_main_value 5 2 ds hs (Or.inl rfl) hlen ho).symm.trans hv
 exact schur_of_no_model 5 2 (Or.inl rfl) (main664_sound 5 2 ds hs hlen hm)

#print axioms schur_main_value
#print axioms main664_sound
#print axioms runs_schur14
#print axioms runs_schur5
end LoomE4.Rup660
