import LoomE4.CodedRules
/-
What the functions of CodedRules.lean hand over, the rules of Written.lean say.
-/
namespace LoomE4.Written.Coded
open Decode (J)

/-- The table is that of the document whose names are N. -/
structure Fit (T : Table) (N : Names) : Prop where
  choices : N.choices = T.choices.map fun p => ⟨nm p.1, p.2⟩
  pool : ∀ r k, find T.pool r = some k → Has N.pool (nm r) k.dec
  definitions : N.definitions = decMembers T.definitions
  later : N.later = T.later

theorem K.dec_arr (l : List K) : (K.arr l).dec = .arr (l.map K.dec) := by rw [K.dec, decAll_eq]
theorem K.dec_str (s : Nat) : (K.str s).dec = .str (nm s) := by rw [K.dec]
theorem K.dec_num (n : Nat) : (K.num n).dec = .num n := by rw [K.dec]
theorem K.dec_null : K.null.dec = .null := by rw [K.dec]

theorem every_map {α β γ : Type} {f : α → Option β} {g : α → γ} {h : β → γ} (e : ∀ a b, f a = some b → g a = h b) :
    ∀ {l : List α} {bs : List β}, every f l = some bs → l.map g = bs.map h
  | [], bs, hb => by cases hb; rfl
  | a :: l, bs, hb => by
    unfold every at hb
    split at hb
    · rename_i h1 h2; cases hb; rw [List.map_cons, List.map_cons, e _ _ h1, every_map e h2]
    · cases hb

theorem label_right {k : K} {s : Nat} (h : label k = some s) : k.dec = .str (nm s) := by
  unfold label at h; split at h <;> cases h; rfl

theorem labels_right {l : List K} {ss : List Nat} (h : every label l = some ss) : l.map K.dec = ss.map fun s => .str (nm s) := every_map (fun _ _ => label_right) h

theorem values_part {pool : List (Nat × K)} {P : J} {f : Nat} (ih : ∀ r x, value pool f r = some x → Stands P (nm r) x) :
    ∀ {rs : List Nat} {xs : List Value}, every (value pool f) rs = some xs →
      ∃ part : List (String × Value), rs.map nm = part.map (·.1) ∧ xs = part.map (·.2) ∧ ∀ p ∈ part, Stands P p.1 p.2
  | [], xs, h => by cases h; exact ⟨[], rfl, rfl, by simp⟩
  | r :: rs, xs, h => by
    unfold every at h
    split at h
    · rename_i x xs' h1 h2; cases h
      obtain ⟨part, e1, e2, e3⟩ := values_part ih h2
      exact ⟨(nm r, x) :: part, by rw [List.map_cons, e1]; rfl, by rw [e2]; rfl, List.forall_mem_cons.2 ⟨ih _ _ h1, e3⟩⟩
    · cases h

theorem cond_some {α : Type} {b : Bool} {x : Option α} {y : α} (h : (bif b then x else none) = some y) : b = true ∧ x = some y := by
  cases b <;> simp at h ⊢; exact h

theorem value_right {pool : List (Nat × K)} {P : J} (hp : ∀ r k, find pool r = some k → Has P (nm r) k.dec) (f : Nat) :
    ∀ r x, value pool f r = some x → Stands P (nm r) x := by
  induction f with
  | zero => intro r x h; cases h
  | succ f ih =>
    intro r x h
    unfold value at h
    split at h
    · rename_i hf; cases h; exact .number (hp _ _ hf)
    · rename_i t rs hf
      obtain ⟨ht, h⟩ := cond_some h
      have ht := Nat.eq_of_beq_eq_true ht; subst ht
      split at h
      · rename_i ls hl
        obtain ⟨xs, hx, rfl⟩ := Option.map_eq_some_iff.1 h
        obtain ⟨part, e1, rfl, e3⟩ := values_part ih hx
        refine .tuple ?_ e3
        have := hp _ _ hf
        simp only [K.dec_arr, List.map_cons, List.map_nil, labels_right hl, K.dec_str, n_tuple] at this
        have e : (ls.map fun s => J.str (nm s)) = part.map fun p => J.str p.1 := by
          have := congrArg (List.map J.str) e1
          simpa [List.map_map, Function.comp_def] using this
        rwa [e] at this
      · cases h
    · rename_i t name count j r' hf
      obtain ⟨ht, h⟩ := cond_some h
      have ht := Nat.eq_of_beq_eq_true ht; subst ht
      obtain ⟨x, hx, rfl⟩ := Option.map_eq_some_iff.1 h
      refine .case ?_ (ih _ _ hx)
      have := hp _ _ hf
      simpa only [K.dec_arr, List.map_cons, List.map_nil, K.dec_str, K.dec_num, n_case] using this
    · cases h

theorem pick_right {T N} (fit : Fit T N) {name : Nat} {c : Choice} (h : pick T name = some c) : N.Choice (nm name) c := by
  unfold pick at h
  unfold Names.Choice
  rw [fit.choices, List.filter_map]
  have : ((fun c : Choice => c.name == nm name) ∘ fun p : Nat × Nat => (⟨nm p.1, p.2⟩ : Choice)) = fun p => Nat.beq p.1 name := by
    funext p; exact nm_beq _ _
  rw [this]
  split at h
  · rename_i e; cases h; rw [e]; rfl
  · cases h

theorem place_right {scope : List Nat} {b i : Nat} (h : place scope b = some i) : Binds (scope.map nm) (nm b) i := by
  apply binds
  unfold place at h
  split at h
  · rename_i j e; cases h
    rw [← e, List.zipIdx_map, List.filter_map, List.map_map]
    have : ((fun p : String × Nat => p.1 == nm b) ∘ Prod.map nm id) = fun p : Nat × Nat => Nat.beq p.1 b := by funext p; exact nm_beq _ _
    rw [this]; rfl
  · cases h

theorem index_right {T N} (fit : Fit T N) {g i : Nat} (h : index T.definitions g = some i) : N.definitions.findIdx? (·.1 == nm g) = some i := by
  rw [fit.definitions, decMembers_eq, List.findIdx?_map, ← h]
  unfold index; congr 1; funext p; exact nm_beq _ _

theorem sameLetters_right : ∀ {l m : List Char}, sameLetters l m = true → l = m
  | [], [], _ => rfl
  | [], _ :: _, h => by cases h
  | _ :: _, [], h => by cases h
  | a :: l, b :: m, h => by
    unfold sameLetters at h
    rw [Bool.and_eq_true] at h
    rw [sameLetters_right h.2, show a = b from Char.toNat_inj.1 (Nat.eq_of_beq_eq_true h.1)]

theorem named_right {cs : List Char} {c : Nat} (h : named cs = some c) : nm c = String.ofList cs := by
  unfold named at h
  obtain ⟨h1, h⟩ := cond_some h
  cases h
  unfold nm; rw [sameLetters_right h1]

theorem dotted (f o : Nat) : String.ofList (letters f ++ '.' :: letters o) = s!"{nm f}.{nm o}" := by
  apply String.toList_inj.1
  simp [nm, toString, String.toList_append]

theorem operation_right {later : Bool} {name : Nat} {op : PrimOp} (h : operation later name = some op) :
    (operations ++ if later then laterOperations else []).lookup (nm name) = some op := by
  unfold operation at h
  obtain ⟨p, hp, rfl⟩ := Option.map_eq_some_iff.1 h
  have hb := List.find?_some hp
  have hm := List.mem_of_find?_eq_some hp
  have hb := Nat.eq_of_beq_eq_true hb; subst hb
  have all : ∀ p ∈ ([(6382692, PrimOp.add), (7566690, PrimOp.sub), (27988538521907813, PrimOp.compare)] ++ (bif later then [(6385252, PrimOp.band), (28530, PrimOp.bor), (7892850, PrimOp.bxor), (7563372, PrimOp.shl), (7563378, PrimOp.shr), (7173484, PrimOp.mul), (110404121227108, PrimOp.divmod)] else [])), (operations ++ if later then laterOperations else []).lookup (nm p.1) = some p.2 := by
    cases later <;> decide +kernel
  exact all p hm

section
variable {T : Table} {N : Names} {f : Nat} {sites : List (Nat × K)}

theorem all_said {go : K → Option Expr} {scope : List String} (h : ∀ k e, go k = some e → Says N (nm f) (K.obj sites).dec scope k.dec e) :
    ∀ {ks : List K} {es : List Expr}, every go ks = some es → SaysAll N (nm f) (K.obj sites).dec scope (ks.map K.dec) es
  | [], es, e => by cases e; exact .nil
  | k :: ks, es, e => by
    unfold every at e
    split at e
    · rename_i h1 h2; cases e; exact .cons (h _ _ h1) (all_said h h2)
    · cases e

theorem arms_said {go : List Nat → K → Option Expr} {scope : List Nat} {own : List Char} {own' : String} (hown : String.ofList own = own')
    (h : ∀ scope k e, go scope k = some e → Says N (nm f) (K.obj sites).dec (scope.map nm) k.dec e) :
    ∀ {ks : List K} {i : Nat} {es : List (Nat × Expr)}, arms go scope own i ks = some es → SaysArms N (nm f) (K.obj sites).dec (scope.map nm) own' i (ks.map K.dec) es
  | [], i, es, e => by unfold arms at e; cases e; exact .nil
  | k :: ks, i, es, e => by
    unfold arms at e
    split at e
    · rename_i e'; cases e'
    · rename_i i _ _ j t ts e'
      cases e'
      split at e
      · rename_i b hb
        split at e
        · rename_i h1 h2; cases e
          rw [List.map_cons, K.dec_arr]
          refine .cons ?_ (arms_said hown h h2)
          have := h _ _ _ h1
          rw [List.map_cons, named_right hb] at this
          have e : String.ofList (own ++ ['.', 'b'] ++ Nat.toDigits 10 i) = s!"{own'}.b{i}" := by
            subst hown
            apply String.toList_inj.1
            simp [toString, String.toList_append]
          rwa [e] at this
        · cases e
      · cases e
    · cases e

theorem expr_said (fit : Fit T N) (n : Nat) : ∀ scope k e, expr T f sites n scope k = some e → Says N (nm f) (K.obj sites).dec (scope.map nm) k.dec e := by
  induction n with
  | zero => intro scope k e h; unfold expr at h; cases h
  | succ n ih =>
    intro scope k e h
    unfold expr at h
    split at h
    case h_2 => cases h
    rename_i n' scope' o e1
    cases e1
    have beq : ∀ {a b : Nat}, Nat.beq a b = true → a = b := Nat.eq_of_beq_eq_true
    split at h
    · rename_i t b hs
      have hs := find_has hs
      simp only [K.dec_arr, List.map_cons, List.map_nil] at hs
      cases h1 : Nat.beq t w_local with
      | true =>
        rw [h1, Bool.cond_true] at h; cases beq h1
        obtain ⟨i, hi, rfl⟩ := Option.map_eq_some_iff.1 h
        exact .loc (by simpa only [K.dec_arr, K.dec_str, n_local] using hs) (place_right hi)
      | false =>
      rw [h1, Bool.cond_false] at h
      cases h2 : Nat.beq t w_literal with
      | true =>
        rw [h2, Bool.cond_true] at h; cases beq h2
        obtain ⟨x, hx, rfl⟩ := Option.map_eq_some_iff.1 h
        exact .lit (by simpa only [K.dec_arr, K.dec_str, n_literal] using hs) (value_right fit.pool _ _ _ hx)
      | false =>
      rw [h2, Bool.cond_false] at h
      obtain ⟨h3, h⟩ := cond_some h
      cases beq h3
      obtain ⟨a, ha, rfl⟩ := Option.map_eq_some_iff.1 h
      exact .len (by simpa only [K.dec_arr, K.dec_str, n_length] using hs) (ih _ _ _ ha)
    · rename_i t es hs
      have hs := find_has hs
      simp only [K.dec_arr, List.map_cons, List.map_nil] at hs
      obtain ⟨h3, h⟩ := cond_some h
      cases beq h3
      obtain ⟨a, ha, rfl⟩ := Option.map_eq_some_iff.1 h
      exact .tup (by simpa only [K.dec_arr, K.dec_str, n_tuple] using hs) (all_said (ih _) ha)
    · rename_i t a b hs
      have hs := find_has hs
      simp only [K.dec_arr, List.map_cons, List.map_nil] at hs
      cases h1 : Nat.beq t w_get with
      | true =>
        rw [h1, Bool.cond_true] at h; cases beq h1
        split at h
        · rename_i ha hb; cases h
          exact .get (by simpa only [K.dec_arr, K.dec_str, n_get] using hs) (ih _ _ _ ha) (ih _ _ _ hb)
        · cases h
      | false =>
      rw [h1, Bool.cond_false] at h
      obtain ⟨h3, h⟩ := cond_some h
      cases beq h3
      split at h
      · rename_i c hc
        split at h
        · rename_i ha hb; cases h
          have hb := ih _ _ _ hb
          rw [List.map_cons, named_right hc, dotted] at hb
          exact .letIn (by simpa only [K.dec_arr, K.dec_str, n_let] using hs) (ih _ _ _ ha) hb
        · cases h
      · cases h
    · rename_i t g es hs
      have hs := find_has hs
      simp only [K.dec_arr, List.map_cons, List.map_nil] at hs
      split at h
      · cases h
      · rename_i es' hes
        have all := all_said (ih _) hes
        cases h1 : Nat.beq t w_call with
        | true =>
          rw [h1, Bool.cond_true] at h; cases beq h1
          obtain ⟨i, hi, rfl⟩ := Option.map_eq_some_iff.1 h
          exact .call (by simpa only [K.dec_arr, K.dec_str, n_call] using hs) (index_right fit hi) all
        | false =>
        rw [h1, Bool.cond_false] at h
        obtain ⟨h3, h⟩ := cond_some h
        cases beq h3
        split at h
        · rename_i op l r hop _; cases h
          have hop := operation_right hop
          rw [← fit.later] at hop
          match es, all, hs with
          | [], all, _ => cases all
          | [_], all, _ => cases all with | cons _ h => cases h
          | [a, b], all, hs => cases all with | cons ha h => cases h with | cons hb _ => exact .prim (by simpa only [K.dec_arr, K.dec_str, n_prim, List.map_cons, List.map_nil] using hs) hop ha hb
          | _ :: _ :: _ :: _, all, _ => cases all with | cons _ h => cases h with | cons _ h => cases h
        · cases h
    · rename_i t name j a hs
      have hs := find_has hs
      simp only [K.dec_arr, List.map_cons, List.map_nil] at hs
      obtain ⟨h3, h⟩ := cond_some h
      cases beq h3
      split at h
      · rename_i hc ha; cases h
        exact .cas (by simpa only [K.dec_arr, K.dec_str, n_case, K.dec_num] using hs) (pick_right fit hc) (ih _ _ _ ha)
      · cases h
    · rename_i t a name ts els hs
      have hs := find_has hs
      simp only [K.dec_arr, List.map_cons, List.map_nil] at hs
      obtain ⟨h3, h⟩ := cond_some h
      cases beq h3
      split at h
      · rename_i hc ha has
        have has := arms_said (dotted f o) ih has
        split at h
        · cases h
          exact .caseOf (by simpa only [K.dec_arr, K.dec_str, n_case_of, K.dec_null] using hs) (pick_right fit hc) (ih _ _ _ ha) has
        · obtain ⟨e, he, rfl⟩ := Option.map_eq_some_iff.1 h
          exact .caseElse (by simpa only [K.dec_arr, K.dec_str, n_case_of, K.dec_null] using hs) (pick_right fit hc) (ih _ _ _ ha) has (ih _ _ _ he)
      · cases h
    · cases h
end

section
variable {T : Table} {N : Names}

theorem pattern_said (fit : Fit T N) (n : Nat) : ∀ k p xs, pattern T n k = some (p, xs) → SaysPattern N k.dec p (xs.map nm) := by
  induction n with
  | zero => intro k p xs h; unfold pattern at h; cases h
  | succ n ih =>
    intro k p xs h
    unfold pattern at h
    split at h
    · rename_i n' t x e; cases e
      obtain ⟨h3, h⟩ := cond_some h
      cases Nat.eq_of_beq_eq_true h3
      cases h
      simp only [K.dec_arr, K.dec_str, List.map_cons, List.map_nil, n_var]; exact .var
    · rename_i n' t name j ps e; cases e
      obtain ⟨h3, h⟩ := cond_some h
      cases Nat.eq_of_beq_eq_true h3
      simp only [K.dec_arr, K.dec_str, K.dec_num, List.map_cons, List.map_nil, n_con]
      split at h
      · rename_i hc _; cases h; exact .con0 (pick_right fit hc)
      · rename_i hc _
        obtain ⟨⟨p', ys⟩, hp, e⟩ := Option.map_eq_some_iff.1 h
        cases e
        exact .con1 (pick_right fit hc) (ih _ _ _ hp)
      · cases h
    · cases h

theorem patterns_said (fit : Fit T N) : ∀ {ks : List K} {ps xs}, patterns T ks = some (ps, xs) → SaysPatterns N (ks.map K.dec) ps (xs.map nm)
  | [], ps, xs, h => by unfold patterns at h; cases h; exact .nil
  | k :: ks, ps, xs, h => by
    unfold patterns at h
    split at h
    · rename_i h1 h2; cases h
      rw [List.map_append]; exact .cons (pattern_said fit _ _ _ _ h1) (patterns_said fit h2)
    · cases h

theorem once_right : ∀ {xs : List Nat}, once xs = true → (xs.map nm).Nodup
  | [], _ => .nil
  | x :: xs, h => by
    unfold once at h
    rw [Bool.and_eq_true, List.all_eq_true] at h
    rw [List.map_cons, List.nodup_cons]
    refine ⟨fun m => ?_, once_right h.2⟩
    obtain ⟨y, hy, e⟩ := List.mem_map.1 m
    have := h.1 y hy
    rw [nm_inj.1 e] at this; simp at this

theorem rule_said (fit : Fit T N) {f : Nat} {sites : List (Nat × K)} {i : Nat} {k : K} {r : Rule} (h : rule T f sites i k = some r) :
    SaysRule N (nm f) (K.obj sites).dec i k.dec r := by
  unfold rule at h
  split at h
  · split at h
    · rename_i l _ _ ps body hp hb
      split at h
      · rename_i ps' xs hps
        obtain ⟨ho, h⟩ := cond_some h
        split at h
        · rename_i scope hs
          obtain ⟨e, he, rfl⟩ := Option.map_eq_some_iff.1 h
          have hp := find_has hp
          have hb := find_has hb
          rw [n_patterns, K.dec_arr] at hp
          rw [n_body] at hb
          refine ⟨_, _, _, hp, hb, patterns_said fit hps, once_right ho, ?_⟩
          have := expr_said fit _ _ _ _ he
          rw [← every_map (g := fun x => s!"{nm f}.r{i}.{nm x}") (h := nm) (fun a b hab => ?_) hs] at this
          · rw [List.map_map]; exact this
          · rw [named_right hab]
            apply String.toList_inj.1
            simp [nm, toString, String.toList_append]
        · cases h
      · cases h
    · cases h
  · cases h

theorem rules_said (fit : Fit T N) {f : Nat} {sites : List (Nat × K)} : ∀ {ks : List K} {i : Nat} {rs : List Rule}, rules T f sites i ks = some rs →
    SaysRules N (nm f) (K.obj sites).dec i (ks.map K.dec) rs
  | [], i, rs, h => by unfold rules at h; cases h; exact .nil
  | k :: ks, i, rs, h => by
    unfold rules at h
    split at h
    · rename_i h1 h2; cases h; exact .cons (rule_said fit h1) (rules_said fit h2)
    · cases h

theorem find_none {l : List (Nat × K)} {n : Nat} (h : find l n = none) (v : J) : ¬ Has (K.obj l).dec (nm n) v := by
  rw [K.dec, has_obj]
  induction l with
  | nil => intro h; cases h
  | cons p l ih =>
    obtain ⟨m, k⟩ := p
    unfold find at h
    rw [decMembers, List.lookup_cons, nm_beq]
    cases e : Nat.beq n m with
    | true => rw [e] at h; cases h
    | false => rw [e] at h; exact ih h

theorem definition_said (fit : Fit T N) {f : Nat} {k : K} {D : Def} (h : definition T (f, k) = some D) : SaysDefinition N (nm f) k.dec D := by
  unfold definition at h
  split at h
  · rename_i f' l e; cases e
    split at h
    · rename_i ps sites hp hs
      have hp := find_has hp
      have hs := find_has hs
      rw [n_parameters, K.dec_arr] at hp
      rw [n_sites] at hs
      split at h
      · rename_i ls hl
        rw [labels_right hl, show (ls.map fun s => J.str (nm s)) = (ls.map nm).map J.str by rw [List.map_map]; rfl] at hp
        split at h
        · rename_i root hr
          have hr := find_has hr
          rw [n_root] at hr
          split at h
          · rename_i scope hsc
            obtain ⟨e, he, rfl⟩ := Option.map_eq_some_iff.1 h
            have := expr_said fit _ _ _ _ he
            rw [← every_map (g := fun p => s!"{nm f}.{nm p}") (h := nm) (fun a b hab => by rw [named_right hab, dotted]) hsc] at this
            have d := SaysDefinition.plain hp hs hr (by rw [List.map_map]; exact this)
            rwa [List.length_map] at d
          · cases h
        · rename_i no
          split at h
          · rename_i rs hr
            obtain ⟨rs', hrs, rfl⟩ := Option.map_eq_some_iff.1 h
            have hr := find_has hr
            rw [n_rules, K.dec_arr] at hr
            have d := SaysDefinition.ruled hp hs hr (fun v hv => find_none no v (by rw [n_root]; exact hv)) (rules_said fit hrs)
            rwa [List.length_map] at d
          · cases h
      · cases h
    · cases h
  · cases h

/-- THEOREM. The definitions that the kernel computes are those that the document writes. -/
theorem definitions_said (fit : Fit T N) : ∀ {ds : List (Nat × K)} {Ds : List Def}, definitions T ds = some Ds → SaysDefinitions N (decMembers ds) Ds
  | [], Ds, h => by unfold definitions at h; cases h; exact .nil
  | (f, k) :: ds, Ds, h => by
    unfold definitions at h
    split at h
    · rename_i h1 h2; cases h; exact .cons (definition_said fit h1) (definitions_said fit h2)
    · cases h
end

/-! ## The whole start -/

def builtIn : List (Nat × Nat) := [(122528780087150, 2), (478660552050, 3), (500136506472, 2)]
theorem builtIn_right : (builtIn.map fun p => (⟨nm p.1, p.2⟩ : Choice)) = [option, order, truth] := by decide +kernel

def choicesOf : K → Option (List (Nat × Nat))
  | .obj l => every (fun p => match p.2 with | .num n => some (p.1, n) | _ => none) l
  | .arr l => every (fun k => match k with | .arr [.str s, .num n] => some (s, n) | _ => none) l
  | _ => none

theorem choices_said {k : K} {cs : List (Nat × Nat)} (h : choicesOf k = some cs) : SaysChoices k.dec (cs.map fun p => ⟨nm p.1, p.2⟩) := by
  unfold choicesOf at h
  split at h
  · rename_i l
    have := every_map (g := fun p : Nat × K => (nm p.1, p.2.dec)) (h := fun p : Nat × Nat => (nm p.1, J.num p.2)) (fun a b hab => by
      obtain ⟨a1, a2⟩ := a
      dsimp only at hab
      split at hab
      · cases hab; rw [K.dec_num]
      · cases hab) h
    rw [K.dec, decMembers_eq, this]
    have o := SaysChoices.object (cs.map fun p => ⟨nm p.1, p.2⟩)
    rwa [List.map_map] at o
  · have := every_map (g := K.dec) (h := fun p : Nat × Nat => J.arr [.str (nm p.1), .num p.2]) (fun a b hab => by
      split at hab
      · cases hab; rw [K.dec_arr]; simp only [List.map_cons, List.map_nil, K.dec_str, K.dec_num]
      · cases hab) h
    rw [K.dec_arr, this]
    have o := SaysChoices.list (cs.map fun p => ⟨nm p.1, p.2⟩)
    rwa [List.map_map] at o
  · cases h

/-- The program of the members `program` and `declarations` of a document. -/
def program (kp kd : K) (pool : List (Nat × K)) (later : Bool) : Option Program :=
  match kp, choicesOf kd with
  | .obj l, some cs => match find l w_entry, find l w_definitions with
    | some (.str main), some (.obj ds) => match definitions ⟨builtIn ++ cs, pool, ds, later⟩ ds, index ds main with
      | some Ds, some i => some ⟨cs.map fun p => ⟨nm p.1, p.2⟩, Ds, i⟩
      | _, _ => none
    | _, _ => none
  | _, _ => none

theorem program_said {kp kd : K} {pool : List (Nat × K)} {later : Bool} {P : Program} (h : program kp kd pool later = some P) {t : J}
    (hp : ∀ r k, find pool r = some k → Has t (nm r) k.dec) :
    ∃ N main, N.pool = t ∧ N.later = later ∧ Has kp.dec "definitions" (.obj N.definitions) ∧ SaysDefinitions N N.definitions P.defs ∧ Has kp.dec "entry" (.str main) ∧
      N.definitions.findIdx? (·.1 == main) = some P.entry ∧ SaysChoices kd.dec P.declared ∧ N.choices = [option, order, truth] ++ P.declared := by
  unfold program at h
  split at h
  · rename_i l cs hc
    split at h
    · rename_i main ds hm hd
      split at h
      · rename_i Ds i hD hi
        cases h
        let N : Names := ⟨[option, order, truth] ++ cs.map fun p => ⟨nm p.1, p.2⟩, t, decMembers ds, later⟩
        have fit : Fit ⟨builtIn ++ cs, pool, ds, later⟩ N := ⟨by rw [List.map_append, builtIn_right], hp, rfl, rfl⟩
        have hm := find_has hm
        have hd := find_has hd
        rw [n_entry, K.dec_str] at hm
        rw [n_definitions, K.dec] at hd
        exact ⟨N, _, rfl, rfl, hd, definitions_said fit hD, hm, index_right fit hi, choices_said hc, rfl⟩
      · cases h
    · cases h
  · cases h

/-- THEOREM, for every document that has a given program: whatever the rest of the document is, its input and its allowance too, the start that it says has the program
that the kernel has computed. The pool may have more labels than those that the program needs. -/
theorem program_of {t : J} {s : Start} (hs : SaysStart t s) {kp kd : K} {pool : List (Nat × K)} {later : Bool} {P : Program} (h : program kp kd pool later = some P)
    (h1 : Has t "program" kp.dec) (h2 : Has t "declarations" kd.dec) {pt : J} (h3 : Has t "pool" pt) (h4 : ∀ r k, find pool r = some k → Has pt (nm r) k.dec)
    {context descriptors : J} {profile : String} (h5 : Has t "context" context) (h6 : Has context "descriptors" descriptors) (h7 : Has descriptors "profile" (.str profile))
    (h8 : later = (profile == "a4-pair")) : s.program = P := by
  obtain ⟨N, main, e1, e2, a1, a2, a3, a4, a5, a6⟩ := program_said h h4
  have : SaysStart t ⟨P, s.input, s.allowance, s.schedule⟩ :=
    ⟨⟨N, _, _, main, _, _, _, h1, a1, a2, a3, a4, h2, a5, a6, by rw [e1]; exact h3, h5, h6, h7, e2.trans h8⟩, hs.input, hs.allowance, hs.schedule⟩
  exact congrArg Start.program (hs.one this)

/-- The document t carries the program with these three members, as `program.json` of a shelf's folder has them. Its pool may have more labels, and all the rest, the input
and the allowance too, may be anything. `later`: its profile is that of edition 4. -/
structure Carries (t : J) (program declarations : K) (pool : List (Nat × K)) (later : Bool) : Prop where
  program : Has t "program" program.dec
  declarations : Has t "declarations" declarations.dec
  pool : ∃ p, Has t "pool" p ∧ ∀ r k, find pool r = some k → Has p (nm r) k.dec
  profile : ∃ context descriptors name, Has t "context" context ∧ Has context "descriptors" descriptors ∧ Has descriptors "profile" (.str name) ∧ later = (name == "a4-pair")

/-- THEOREM, for every file that carries a program: a run of the file is a run of the program that the kernel has computed, on what the file gives as input. -/
theorem run_of_carrier {bytes : ByteArray} {t : J} (ht : File bytes t) {kp kd : K} {pool : List (Nat × K)} {later : Bool} (c : Carries t kp kd pool later) {P : Program}
    (h : program kp kd pool later = some P) {o : Outcome} (hr : FileRuns bytes o) :
    ∃ s, FileSays bytes s ∧ s.program = P ∧ Runs P s.schedule s.input s.allowance o := by
  obtain ⟨a, ha, hr⟩ := hr
  have hs := right ha
  obtain ⟨t', ht', hs'⟩ := hs
  cases ht.one ht'
  obtain ⟨p, h3, h4⟩ := c.pool
  obtain ⟨_, _, _, h5, h6, h7, h8⟩ := c.profile
  have e := program_of hs' h c.program c.declarations h3 h4 h5 h6 h7 h8
  exact ⟨_, right ha, e, e ▸ hr⟩

/-- A member of a coded object. -/
def part (k : K) (n : Nat) : Option K := match k with
  | .obj l => find l n
  | _ => none

theorem part_has {k v : K} {n : Nat} (h : part k n = some v) : Has k.dec (nm n) v.dec := by
  unfold part at h
  split at h
  · exact find_has h
  · cases h

/-- What a coded document has beside its program, if nothing is to interrupt the run: whether the profile is that of edition 4, the input, the allowance. -/
def rest (k : K) : Option (Bool × Value × Pair) :=
  match part k w_pool, part k w_context, part k w_offered, part k w_admissions, part k w_grant with
  | some (.obj pool), some context, some (.arr [.str handle]), some admissions, some grant =>
    match part context w_descriptors, part context w_schedule, part admissions handle, part grant w_W, part grant w_C with
    | some descriptors, some (.str never), some (.str r), some (.num W), some (.num C) =>
      bif Nat.beq never w_no_external_interruption then match part descriptors w_profile, value pool (pool.length + 1) r with
        | some (.str profile), some x => some (Nat.beq profile w_a4_pair, x, ⟨W, C⟩)
        | _, _ => none
      else none
    | _, _, _, _, _ => none
  | _, _, _, _, _ => none

theorem find_mem {l : List (Nat × K)} {n : Nat} {k : K} (h : find l n = some k) : (n, k) ∈ l := by
  induction l with
  | nil => cases h
  | cons p l ih =>
    obtain ⟨m, k'⟩ := p
    unfold find at h
    cases e : Nat.beq n m with
    | true => rw [e] at h; cases h; rw [Nat.eq_of_beq_eq_true e]; exact .head _
    | false => rw [e] at h; exact .tail _ (ih h)

theorem start_said {k kp kd : K} {pool docPool : List (Nat × K)} {later : Bool} {P : Program} {x : Value} {a : Pair} (hP : program kp kd pool later = some P)
    (h1 : part k w_program = some kp) (h2 : part k w_declarations = some kd) (h3 : part k w_pool = some (.obj docPool))
    (h4 : pool.map (fun p => find docPool p.1) = pool.map fun p => some p.2) (h : rest k = some (later, x, a)) : SaysStart k.dec ⟨P, x, a, none⟩ := by
  unfold rest at h
  split at h
  · rename_i pool' context handle admissions grant g3 g4 g5 g6 g7
    cases h3.symm.trans g3
    split at h
    · rename_i descriptors never r W C f1 f2 f3 f4 f5
      obtain ⟨hn, h⟩ := cond_some h
      cases Nat.eq_of_beq_eq_true hn
      split at h
      · rename_i profile x' f6 hx
        cases h
        have h1 := part_has h1; have h2 := part_has h2; have h3 := part_has h3; have g4 := part_has g4; have g5 := part_has g5; have g6 := part_has g6
        have g7 := part_has g7; have f1 := part_has f1; have f2 := part_has f2; have f3 := part_has f3; have f4 := part_has f4; have f5 := part_has f5; have f6 := part_has f6
        rw [n_program] at h1; rw [n_declarations] at h2; rw [n_pool] at h3; rw [n_context] at g4
        rw [n_offered, K.dec_arr, List.map_cons, List.map_nil, K.dec_str] at g5
        rw [n_admissions] at g6; rw [n_grant] at g7; rw [n_descriptors] at f1
        rw [n_schedule, K.dec_str, n_no_external_interruption] at f2
        rw [K.dec_str] at f3; rw [n_W, K.dec_num] at f4; rw [n_C, K.dec_num] at f5; rw [n_profile, K.dec_str] at f6
        obtain ⟨N, main, e1, e2, a1, a2, a3, a4, a5, a6⟩ := program_said hP (t := (K.obj docPool).dec) fun r k hr =>
          find_has (List.map_inj_left.1 h4 (r, k) (find_mem hr))
        exact {
          names := ⟨N, _, _, main, _, _, _, h1, a1, a2, a3, a4, h2, a5, a6, by rw [e1]; exact h3, g4, f1, f6, e2.trans (by rw [← nm_beq, n_a4_pair])⟩
          input := ⟨_, _, _, _, h3, g5, g6, f3, value_right (fun r k => find_has) _ _ _ hx⟩
          allowance := ⟨_, g7, f4, f5⟩
          schedule := ⟨_, _, g4, f2, .never⟩ }
      · cases h
    · cases h
  · cases h

/-- **THEOREM.** What a file says. The kernel computes `hP` once for each program, and for each file: its bytes from the tree (`bytes`), that the tree is well formed
(`good`), that it holds this program and these labels (`h1` to `h4`), and the input and the allowance (`h`). -/
theorem file_said {k kp kd : K} {pool docPool : List (Nat × K)} {later : Bool} {P : Program} {x : Value} {a : Pair} (hP : program kp kd pool later = some P) {p : Piece}
    (bytes : k.piece = p) (good : k.good 64 = true)
    (h1 : part k w_program = some kp) (h2 : part k w_declarations = some kd) (h3 : part k w_pool = some (.obj docPool))
    (h4 : pool.map (fun p => find docPool p.1) = pool.map fun p => some p.2) (h : rest k = some (later, x, a)) : FileSays p.bytes ⟨P, x, a, none⟩ :=
  ⟨k.dec, bytes ▸ file_right good, start_said hP h1 h2 h3 h4 h⟩

end LoomE4.Written.Coded
