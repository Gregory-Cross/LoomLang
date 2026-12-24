import LoomE4.Decode
import LoomE4.Run
namespace LoomE4.Document652
open LoomE4.Decode
set_option maxHeartbeats 3000000
def localIndices (scope : List String) (b : String) : List Nat :=
  (scope.zipIdx.filter (·.1 == b)).map (·.2)
theorem mem_localIndices (scope : List String) (b : String) (i : Nat) :
    i ∈ localIndices scope b ↔ scope[i]? = some b := by
  simp only [localIndices, List.mem_map, List.mem_filter, beq_iff_eq]
  constructor
  · rintro ⟨⟨name,j⟩,⟨hj,hn⟩,hi⟩
    simp at hi hn
    subst j; subst name
    exact List.mk_mem_zipIdx_iff_getElem?.mp hj
  · intro h
    exact ⟨(b,i),⟨List.mk_mem_zipIdx_iff_getElem?.mpr h,rfl⟩,rfl⟩
theorem unique_local (scope : List String) (b : String) (i : Nat)
    (h : localIndices scope b = [i]) :
    scope[i]? = some b ∧ ∀ j, scope[j]? = some b → j = i := by
  constructor
  · exact (mem_localIndices scope b i).mp (by simp [h])
  · intro j hj
    have hm := (mem_localIndices scope b j).mpr hj
    simpa [h] using hm
theorem local_cons (scope : List String) (b x : String) (i : Nat) :
    (x::scope)[i+1]? = some b ↔ scope[i]? = some b := by rfl
theorem local_head (scope : List String) (b : String) :
    (b::scope)[0]? = some b := rfl
theorem call_index (defs : List DefDoc) (f : String) (i : Nat)
    (h : defs.findIdx? (·.name == f) = some i) :
    ∃ d, defs[i]? = some d ∧ d.name = f ∧
      ∀ j, j < i → ∀ other, defs[j]? = some other → other.name ≠ f := by
  obtain ⟨hi, hh, prior⟩ := List.findIdx?_eq_some_iff_getElem.mp h
  refine ⟨defs[i], List.getElem?_eq_getElem hi, ?_, ?_⟩
  · simpa using hh
  · intro j hj other ho
    have hj' : j<defs.length := by omega
    have he : defs[j] = other := by
      simpa [List.getElem?_eq_getElem hj'] using ho
    have hp := prior j hj
    simpa [he] using hp
theorem call_unique (defs : List DefDoc) (f : String) (i : Nat)
    (h : defs.findIdx? (·.name == f) = some i)
    (uniq : ∀ (j k : Nat) (d e : DefDoc), defs[j]? = some d → defs[k]? = some e → d.name = e.name → j=k)
    (arity : (defs[i]?.map (·.params.length)) = some n) :
    ∃ d, defs[i]? = some d ∧ d.name = f ∧ d.params.length = n ∧
      ∀ j e, defs[j]? = some e → e.name = f → j=i := by
  obtain ⟨d,hd,hn,_⟩ := call_index defs f i h
  refine ⟨d,hd,hn,?_,?_⟩
  · simpa [hd] using arity
  · intro j e he hname
    exact uniq j i e d he hd (hname.trans hn.symm)
theorem zip_map (rho : String→String)(scope : List String)(k:Nat) :
    (scope.map rho).zipIdx k = (scope.zipIdx k).map (fun p => (rho p.1,p.2)) := by
  induction scope generalizing k with
  | nil=>rfl
  | cons x xs ih=>simp [List.zipIdx_cons,ih]
theorem indices_rename (rho : String→String) (inj : Function.Injective rho)
    (scope : List String)(b:String) :
    localIndices (scope.map rho) (rho b) = localIndices scope b := by
  unfold localIndices
  rw [zip_map]
  simp only [List.filter_map,List.map_map,Function.comp_def]
  have h : (fun p : String × Nat => rho p.1 == rho b) = (fun p => p.1 == b) := by
    funext p
    apply Bool.eq_iff_iff.mpr
    simp only [beq_iff_eq]
    exact ⟨fun h => inj h,congrArg rho⟩
  rw [h]
theorem call_rename (rho:String→String)(inj:Function.Injective rho)(defs:List DefDoc)(f:String) :
    (defs.map (fun d=>{d with name:=rho d.name})).findIdx? (·.name == rho f) =
      defs.findIdx? (·.name == f) := by
  induction defs with
  |nil=>rfl
  |cons d ds ih=>
    by_cases h:d.name=f <;> simp [List.findIdx?_cons, h, ih, inj.eq_iff]
#print axioms mem_localIndices
#print axioms unique_local
#print axioms call_unique
#print axioms indices_rename
#print axioms call_rename
end LoomE4.Document652
