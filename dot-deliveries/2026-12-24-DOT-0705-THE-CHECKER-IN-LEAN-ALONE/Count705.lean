import Checker705
namespace Refute705

def hintsTotal : List Step → Nat
  | [] => 0
  | s::ss => s.hints.length+hintsTotal ss

def rawClauses (x:Input):List Clause:= x.initial++x.steps.map Step.clause
def rawLits (x:Input):Nat:=(rawClauses x |>.map List.length).sum
def quote (D F:Nat):Nat:=1+D*(F+1)
def bound (x:Input):Nat:=prepCharge x+x.initial.length+1+1+x.steps.length+
  (hintsTotal x.steps+x.steps.length)*quote (rawLits x) (rawLits x+hintsTotal x.steps)

theorem dedup_len (c:Clause): (dedup c).length≤c.length:=by
 induction c with
 | nil=>simp [dedup]
 | cons l ls ih=>by_cases h:l∈ls <;> simp [dedup,h] <;> omega

theorem mem_le_sum (xs:List Nat)(v:Nat)(h:v∈xs):v≤xs.sum:=by
 induction xs with
 | nil=>simp at h
 | cons a as ih=>
   simp only [List.mem_cons] at h
   simp only [List.sum_cons]
   rcases h with rfl|hm
   · omega
   · have:=ih hm;omega

theorem raw_len (x:Input)(c:Clause)(h:c∈rawClauses x):c.length≤rawLits x:=
 mem_le_sum ((rawClauses x).map List.length) c.length (List.mem_map.mpr ⟨c,h,rfl⟩)

theorem hint_mem (ss:List Step)(s:Step)(h:s∈ss):s.hints.length≤hintsTotal ss:=by
 induction ss with
 | nil=>simp at h
 | cons a as ih=>
   simp only [List.mem_cons] at h
   unfold hintsTotal
   rcases h with rfl|hm
   · omega
   · have:=ih hm;omega

theorem hints_map (ss:List Step):hintsTotal (ss.map (fun s=> ⟨dedup s.clause,s.hints⟩))=hintsTotal ss:=by
 induction ss with
 | nil=>rfl
 | cons a as ih=>simp [hintsTotal,ih]

theorem follow_bound (db:List Clause)(D F:Nat)(hd:∀ c∈db,c.length≤D)
 (fs:Clause)(hs:List Nat)(hf:fs.length+hs.length≤F):
 (follow db fs hs).2≤(hs.length+1)*quote D F:=by
 induction hs generalizing fs with
 | nil=>simp [follow,quote]
 | cons i hs ih=>
   have hfs:fs.length+1≤F+1:=by simp at hf;omega
   cases hg:db[i]? with
   | none=>simp [follow,hg,quote,Nat.mul_add,Nat.add_mul] <;> omega
   | some c=>
     have hc:=hd c (List.mem_of_getElem? hg)
     have hb:1+c.length*(fs.length+1)≤quote D F:=Nat.add_le_add_left (Nat.mul_le_mul hc hfs) 1
     cases hr:residual fs c with
     | nil=>
       simp only [follow,hg,hr,List.length_cons]
       simp only [Nat.add_assoc,Nat.add_mul,Nat.one_mul]
       omega
     | cons l ls=>
       cases ls with
       | nil=>
         have hf':(l.neg::fs).length+hs.length≤F:=by simp at hf ⊢;omega
         have hrec:=ih (l.neg::fs) hf'
         simp only [Nat.add_mul,Nat.one_mul] at hrec
         simp only [follow,hg,hr,List.length_cons]
         simp only [Nat.add_assoc,Nat.add_mul,Nat.one_mul]
         omega
       | cons l' ls=>
         simp only [follow,hg,hr,List.length_cons]
         simp only [Nat.add_assoc,Nat.add_mul,Nat.one_mul]
         omega

theorem steps_bound (db:List Clause)(ss:List Step)(D H:Nat)
 (hd:∀ c∈db,c.length≤D)(hs:∀ s∈ss,s.clause.length≤D ∧ s.hints.length≤H):
 (checkSteps db ss).2≤1+ss.length+(hintsTotal ss+ss.length)*quote D (D+H):=by
 induction ss generalizing db with
 | nil=>simp [checkSteps,hintsTotal]
 | cons s ss ih=>
   obtain ⟨hcl,hh⟩:=hs s (by simp)
   have hc:=follow_bound db D (D+H) hd s.clause s.hints (by omega)
   have hq:1+(follow db s.clause s.hints).2≤1+(s.hints.length+1)*quote D (D+H):=by omega
   have hb:1+ss.length+(hintsTotal ss+ss.length)*quote D (D+H)+1+(s.hints.length+1)*quote D (D+H)
       =1+(s::ss).length+(hintsTotal (s::ss)+(s::ss).length)*quote D (D+H):=by
     simp only [List.length_cons,hintsTotal,Nat.add_mul];omega
   by_cases h:(follow db s.clause s.hints).1=true
   · by_cases he:s.clause.isEmpty=true
     · simp only [checkSteps,if_pos h,if_pos he]
       rw [←hb];omega
     · have hd':∀ c∈db++[s.clause],c.length≤D:=by
         intro c hm
         simp only [List.mem_append,List.mem_singleton] at hm
         rcases hm with hm|rfl
         · exact hd c hm
         · exact hcl
       have hr:=ih (db++[s.clause]) hd' (fun t ht=>hs t (by simp [ht]))
       simp only [checkSteps,if_pos h,if_neg he]
       rw [←hb];omega
   · simp only [checkSteps,if_neg h]
     rw [←hb];omega

theorem checker_bound (x:Input):(check x).2≤bound x:=by
 let y:=normalize x
 let D:=rawLits x
 let H:=hintsTotal x.steps
 have hd:∀ c∈y.initial,c.length≤D:=by
   intro c hm
   change c∈x.initial.map dedup at hm
   obtain ⟨z,hz,rfl⟩:=List.mem_map.mp hm
   exact Nat.le_trans (dedup_len z) (raw_len x z (by simp [rawClauses,hz]))
 have hs:∀ s∈y.steps,s.clause.length≤D ∧ s.hints.length≤H:=by
   intro s hm
   change s∈x.steps.map (fun s=>⟨dedup s.clause,s.hints⟩) at hm
   obtain ⟨z,hz,rfl⟩:=List.mem_map.mp hm
   exact ⟨Nat.le_trans (dedup_len z.clause) (raw_len x z.clause (by simp [rawClauses,List.mem_map];exact Or.inr ⟨z,hz,rfl⟩)),hint_mem x.steps z hz⟩
 have hlen:y.initial.length=x.initial.length:=by simp [y,normalize]
 have hslen:y.steps.length=x.steps.length:=by simp [y,normalize]
 have hnt:hintsTotal y.steps=H:=hints_map _
 have hb:=steps_bound y.initial y.steps D H hd hs
 rw [hslen,hnt] at hb
 change (if y.initial.all (fun c=> !c.isEmpty) then ((checkSteps y.initial y.steps).1,prepCharge x+y.initial.length+1+(checkSteps y.initial y.steps).2) else (Result.initialBad,prepCharge x+y.initial.length+1)).2≤bound x
 by_cases h:y.initial.all (fun c=> !c.isEmpty)=true
 · rw [if_pos h,hlen]
   unfold bound;change _≤prepCharge x+x.initial.length+1+1+x.steps.length+(H+x.steps.length)*quote D (D+H)
   omega
 · rw [if_neg h,hlen]
   unfold bound;omega

#print axioms follow_bound
#print axioms steps_bound
#print axioms checker_bound
end Refute705
