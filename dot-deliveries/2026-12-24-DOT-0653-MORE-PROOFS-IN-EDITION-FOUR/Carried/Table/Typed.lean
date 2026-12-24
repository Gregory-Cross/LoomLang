import Carried.Table.TableBulk
import Carried.Table.General
import Carried.Table.WholeRaw2
namespace LoomE4.TableShelf
open LoomE4 Table14
set_option maxRecDepth 10000
set_option maxHeartbeats 10000000
set_option linter.unusedSimpArgs false

def valChanges (xs : List (Key×Nat)) : List (Key×Value) :=
  xs.map fun (k,v) => (k,.nat v)
def input (d:Nat) (xs:List (Key×Nat)) (ks:List Key) : Value :=
  .tuple [.nat d,encChanges (valChanges xs),encPlaces ks]
def lastNat (init : Nat) (j : Key) : List (Key×Nat)→Nat
  | [] => init
  | (q,v)::xs => lastNat (if j=q then v else init) j xs

theorem lastValue_nat (j:Key) (xs:List (Key×Nat)) (n:Nat) :
    lastValue (some (.nat n)) j (valChanges xs) = some (.nat (lastNat n j xs)) := by
  induction xs generalizing n with
  | nil=>rfl
  | cons kv xs ih=>
    rcases kv with ⟨q,v⟩
    change lastValue (some (.nat n)) j ((q,.nat v)::valChanges xs) = some (.nat (lastNat n j ((q,v)::xs)))
    rw [lastValue,lastNat]
    by_cases h:j=q
    · subst q; simp only [ite_true];exact ih v
    · simp only [h,ite_false];exact ih n

def totalPrice (d:Nat) (xs:List (Key×Nat)) (ks:List Key) : Pair :=
    ⟨22,0⟩+zerosPrice d+writesPrice (valChanges xs)+readsPrice (fun j=>lastNat 0 j xs) ks 0

theorem typedReturns (d:Nat) (xs:List (Key×Nat)) (ks:List Key)
    (hx:∀ kv∈xs,kv.1.length=d) (hk:∀ j∈ks,j.length=d) :
    Returns program (input d xs ks) (.nat ((ks.map fun j=>lastNat 0 j xs).sum)) (totalPrice d xs ks) := by
  have hxs : ∀ kv∈valChanges xs,kv.1.length=d := by
    intro kv h
    obtain ⟨x,hm,rfl⟩ := List.mem_map.1 h
    exact hx x hm
  obtain ⟨t,ht,hf,hist⟩ := zero_history d (Value.nat 0) (valChanges xs) hxs
  have hread : ∀ j∈ks,Table14.read t j=some (.nat (lastNat 0 j xs)) := by
    intro j hm
    rw [hist j (hk j hm),lastValue_nat]
  have hz := zeros_body d (.leaf (.nat 0))
  rw [grow_leaf] at hz
  have hw := writes_rule _ _ t ht
  have hr := reads_rule t ks 0 (fun j=>lastNat 0 j xs) hread
  simp only [Nat.zero_add] at hr
  have hbody :
      Computes program [input d xs ks] body_main (.nat ((ks.map fun j=>lastNat 0 j xs).sum))
        (⟨21,0⟩+zerosPrice d+writesPrice (valChanges xs)+readsPrice (fun j=>lastNat 0 j xs) ks 0) := by
    rw [body_main]
    have hnew := invoke_zeros (s:=⟨"main","new"⟩)
        (obtains_two (get_field (s:=⟨"main","levels"⟩) (s':=⟨"main","levels_of"⟩) (s'':=⟨"main","levels_at"⟩) (i:=0) (n:=0) (env:=[input d xs ks]) rfl rfl)
          (computes_lit (s:=⟨"main","blank"⟩) (v:=encTree (.leaf (.nat 0))))) hz
    have hc := invoke_writes (s:=⟨"main","changed"⟩)
      (obtains_two hnew (get_field (s:=⟨"main","changes"⟩) (s':=⟨"main","changes_of"⟩) (s'':=⟨"main","changes_at"⟩) (i:=1) (n:=0) rfl rfl)) hw
    have hh := invoke_reads (s:=⟨"main","go"⟩)
      (obtains_cons hc (obtains_two (get_field (s:=⟨"main","places"⟩) (s':=⟨"main","places_of"⟩) (s'':=⟨"main","places_at"⟩) (i:=2) (n:=0) rfl rfl) (computes_lit (s:=⟨"main","start"⟩)))) hr
    apply Computes.cast hh
    apply Pair.ext' <;> simp [Pair.add_W,Pair.add_C,Quote.price,Quote.known,localQuote,literalQuote,callQuote,
      show bits 0=1 by decide,show bits 1=1 by decide,show bits 2=2 by decide] <;> omega
  have h := program_returns_whole (P:=program) (x:=input d xs ks) (d:=def_main) rfl rfl hbody
  have hp : entryQuote.price + (⟨21,0⟩+zerosPrice d+writesPrice (valChanges xs)+readsPrice (fun j=>lastNat 0 j xs) ks 0) =
      totalPrice d xs ks := by
    apply Pair.ext' <;> simp [totalPrice,Pair.add_W,Pair.add_C,entryQuote,Quote.price,Quote.known] <;> omega
  rwa [hp] at h

theorem typedAnyReturn {d xs ks σ k o v}
    (hx:∀ kv∈xs,kv.1.length=d) (hk:∀ j∈ks,j.length=d)
    (h:Runs program σ (input d xs ks) k o) (hr:o.result=.returned v) :
    v = .nat ((ks.map fun j=>lastNat 0 j xs).sum) ∧ totalPrice d xs ks ≤ k ∧ total o.trace=totalPrice d xs ks := by
  have hp:=typedReturns d xs ks hx hk
  rcases runs_without_schedule h with hi|hn
  · obtain ⟨i,out,hh⟩:=hi
    rw [hr] at hh;cases hh
  obtain ⟨o',_,hu,h₁,h₂⟩:=hp k
  obtain rfl:=hu o hn
  by_cases hk':totalPrice d xs ks ≤ k
  · obtain ⟨hres,ht,hbal⟩ := h₁ hk'
    rw [hr] at hres
    exact ⟨End.returned.inj hres,hk',ht⟩
  · obtain ⟨r,hh,_⟩:=h₂ hk'
    rw [hr] at hh;cases hh

theorem writes_bound (d b : Nat) (xs : List (Key×Value))
    (hd : ∀ kv∈xs,kv.1.length=d) (hv:∀ kv∈xs,kv.2.h≤b) :
    (writesPrice xs).W≤xs.length*(34*d+22+b)+1 ∧ (writesPrice xs).C=xs.length*(5*d+2) := by
  rw [writes_price_fixed d xs hd]
  have hs : (xs.map fun kv=>kv.2.h).sum ≤ xs.length*b := by
    induction xs with
    | nil=>simp
    | cons x xs ih=>
      have hx:=hv x (by simp)
      have hr:=ih (fun kv hm=>hd kv (List.mem_cons_of_mem _ hm)) (fun kv hm=>hv kv (List.mem_cons_of_mem _ hm))
      simp [Nat.add_mul];omega
  constructor
  · simp [Nat.mul_add];omega
  · rfl
/-! ## The two definitions in this program -/

theorem read_typed (t : Tree Value) (k : Key) : program.value 4 [encTree t,encWay k] = Table14.read t k := read_typed_any has_read t k
theorem change_typed (t : Tree Value) (k : Key) (v : Value) :
    program.value 5 [encTree t,encWay k,v] = (Table14.change t k v).map encTree := change_typed_any has_change t k v

/-! ## Outside the table -/

theorem writes_typed (t : Tree Value) (xs : List (Key×Value)) : program.value 2 [encTree t,encChanges xs] = (writeAll t xs).map encTree := by
  induction xs generalizing t with
  | nil => exact writes_end _
  | cons kv xs ih =>
    obtain ⟨k,v⟩ := kv
    have h := writes_cell (encTree t) (.tuple [encWay k,v,encChanges xs])
    rw [← change_raw] at h
    refine h.trans ?_
    rw [show get (.tuple [encWay k,v,encChanges xs]) 0 = encWay k from rfl,show get (.tuple [encWay k,v,encChanges xs]) 1 = v from rfl,
      show get (.tuple [encWay k,v,encChanges xs]) 2 = encChanges xs from rfl,change_typed,writeAll]
    cases Table14.change t k v with
    | none => rfl
    | some u => exact ih u

theorem writeAll_outside {d : Nat} {t : Tree Value} (hf : Full d t) (xs : List (Key×Value)) (h : ∃ kv∈xs,kv.1.length≠d) : writeAll t xs = none := by
  induction xs generalizing t with
  | nil => obtain ⟨_,h,_⟩ := h; cases h
  | cons kv xs ih =>
    obtain ⟨k,v⟩ := kv
    rw [writeAll]
    by_cases hk : k.length = d
    · obtain ⟨u,hu,hfu⟩ := change_full hf hk v
      rw [hu]
      obtain ⟨q,hq,hl⟩ := h
      rcases List.mem_cons.1 hq with rfl|hq
      · exact absurd hk hl
      · exact ih hfu ⟨q,hq,hl⟩
    · rw [change_outside hf hk]; rfl

theorem reads_outside {d : Nat} {t : Tree Value} (hf : Full d t) (ks : List Key) (h : ∃ k∈ks,k.length≠d) (a : Value) :
    program.value 3 [encTree t,encPlaces ks,a] = none := by
  induction ks generalizing a with
  | nil => obtain ⟨_,h,_⟩ := h; cases h
  | cons k ks ih =>
    have e := reads_cell (encTree t) (.tuple [encWay k,encPlaces ks]) a
    rw [← read_raw] at e
    refine e.trans ?_
    rw [show get (.tuple [encWay k,encPlaces ks]) 0 = encWay k from rfl,show get (.tuple [encWay k,encPlaces ks]) 1 = encPlaces ks from rfl,read_typed]
    by_cases hk : k.length = d
    · obtain ⟨w,hw⟩ := read_full hf hk
      rw [hw]
      obtain ⟨q,hq,hl⟩ := h
      rcases List.mem_cons.1 hq with rfl|hq
      · exact absurd hk hl
      · exact ih ⟨q,hq,hl⟩ _
    · rw [read_outside hf hk]; rfl

theorem rawZeros_tree (d:Nat) (t:Tree Value) : rawZeros d (encTree t) = encTree (grow d t) := by
  induction d generalizing t with
  | zero => rfl
  | succ d ih => exact ih (.fork t t t t)

/-- **If one way in the input is too short or too long, no run returns a value.** -/
theorem whole_outside {d:Nat} {xs:List (Key×Nat)} {ks:List Key} (h:(∃ kv∈xs,kv.1.length≠d) ∨ ∃ k∈ks,k.length≠d)
    {σ k o v} (hr:Runs program σ (input d xs ks) k o) : o.result≠.returned v := by
  intro hv
  have e := ordinaryReturned hr hv
  have hz : initial (get (input d xs ks) 0) = encTree (zeros d (.nat 0)) := by
    rw [← grow_leaf]; exact rawZeros_tree d (.leaf (.nat 0))
  rw [rawMain,hz,show get (input d xs ks) 1 = encChanges (valChanges xs) from rfl,
    show get (input d xs ks) 2 = encPlaces ks from rfl,← writes_raw,writes_typed] at e
  have hf := zeros_full d (Value.nat 0)
  by_cases hx : ∃ kv∈xs,kv.1.length≠d
  · obtain ⟨⟨q,w⟩,hm,hl⟩ := hx
    rw [writeAll_outside hf (valChanges xs) ⟨(q,.nat w),List.mem_map.2 ⟨(q,w),hm,rfl⟩,hl⟩] at e
    cases e
  · obtain ⟨u,hu,hfu,_⟩ := written_history hf (valChanges xs) (by
      intro kv hm
      obtain ⟨y,hy,rfl⟩ := List.mem_map.1 hm
      exact Classical.byContradiction fun hn => hx ⟨y,hy,hn⟩)
    rw [hu] at e
    change rawReads (encTree u) (.nat 0) (encPlaces ks) = _ at e
    rw [← reads_raw,reads_outside hfu ks (h.resolve_left hx)] at e
    cases e

/-! ## The edition lets the program in -/

theorem admitted14 : program.admitted = true := by decide +kernel
theorem screened14 : program.screened = true := by decide +kernel
/-- With every input whose cases are those of the program. -/
theorem enters_table (x : Value) : program.enters none x = x.ok program := by
  simp [Program.enters,admitted14,screened14,Program.scheduleOk]

/-! ## The two inputs of the shelf, as `run.py` writes the first, with answer and price -/

example : input 1 [([1],7),([3],5),([1],9)] [[1],[3],[0]] = .tuple [.nat 1,
    cell 1 (.tuple [way 2 (way 0 .empty),.nat 7,cell 1 (.tuple [way 4 (way 0 .empty),.nat 5,cell 1 (.tuple [way 2 (way 0 .empty),.nat 9,cell 0 .empty])])]),
    cell 1 (.tuple [way 2 (way 0 .empty),cell 1 (.tuple [way 4 (way 0 .empty),cell 1 (.tuple [way 1 (way 0 .empty),cell 0 .empty])])])] := rfl
example : Returns program (input 1 [([1],7),([3],5),([1],9)] [[1],[3],[0]]) (.nat 14) ⟨478,43⟩ :=
  typedReturns 1 _ _ (by decide) (by decide)
example : Returns program (input 2 [([0,3],78),([1,3],34),([2,0],37),([0,2],84),([3,2],38),([3,2],87),([3,0],50),([0,3],33),([1,3],40),([2,3],33),([2,3],80),([1,0],20),([2,0],21),([0,0],83),([0,2],15),([2,2],3)]
    [[0,2],[2,0],[1,2],[3,0],[3,0],[3,2],[0,3],[0,3],[2,3],[1,1],[0,3],[3,3],[1,2],[2,0],[3,2],[1,2]]) (.nat 510) ⟨3174,339⟩ :=
  typedReturns 2 _ _ (by decide) (by decide)
example : lastNat 0 [1] [([1],7),([3],5),([1],9)] = 9 ∧ lastNat 0 [0] [([1],7),([3],5),([1],9)] = 0 := by decide
end LoomE4.TableShelf
