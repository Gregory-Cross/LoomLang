import LoomE4.Written
import LoomE4.DecodeEnds
/-
The reader of texts reads what is written, and all that is written: `Decode.read text = .ok t` exactly if the text writes the tree t (`read_iff`).
-/
namespace LoomE4.Written
open Decode

/-! ## Digits -/

theorem digitChar_of_isDigit {c : Char} (h : c.isDigit) : Nat.digitChar (c.toNat - '0'.toNat) = c ∧ c.toNat - '0'.toNat < 10 := by
  have h' : 48 ≤ c.toNat ∧ c.toNat ≤ 57 := by
    simp only [Char.isDigit, Bool.and_eq_true, decide_eq_true_eq, UInt32.le_iff_toNat_le] at h; exact h
  obtain ⟨a, b⟩ := h'
  have e : c = Char.ofNat c.toNat := (Char.ofNat_toNat c).symm
  have : ∀ k, 48 ≤ k → k ≤ 57 → Nat.digitChar (k - 48) = Char.ofNat k := by
    intro k h1 h2
    have : k = 48 ∨ k = 49 ∨ k = 50 ∨ k = 51 ∨ k = 52 ∨ k = 53 ∨ k = 54 ∨ k = 55 ∨ k = 56 ∨ k = 57 := by omega
    rcases this with h | h | h | h | h | h | h | h | h | h <;> subst h <;> decide
  exact ⟨(this _ a b).trans e.symm, by have : '0'.toNat = 48 := rfl; omega⟩

/-- A list of digits of the base b that doesn't begin with 0, unless it is 0 alone, is what `toDigits` gives for its number. -/
theorem toDigits_ofDigitChars {b : Nat} (hb : 1 < b) (hb' : b ≤ 10) (ds : List Char) :
    ds ≠ [] → (∀ c ∈ ds, c.isDigit ∧ c.toNat - '0'.toNat < b) → (ds.length > 1 → ds.head? ≠ some '0') → Nat.toDigits b (Nat.ofDigitChars b ds 0) = ds := by
  -- from the last digit
  suffices H : ∀ n (ds : List Char), ds.length = n + 1 → (∀ c ∈ ds, c.isDigit ∧ c.toNat - '0'.toNat < b) → (ds.length > 1 → ds.head? ≠ some '0') →
      Nat.toDigits b (Nat.ofDigitChars b ds 0) = ds ∧ (ds.head? ≠ some '0' → 0 < Nat.ofDigitChars b ds 0) by
    intro ne h1 h2
    cases ds with
    | nil => exact absurd rfl ne
    | cons c cs => exact (H cs.length _ rfl h1 h2).1
  intro n
  induction n with
  | zero =>
    intro ds hl h1 _
    match ds, hl with
    | [c], _ =>
      obtain ⟨hc, hd⟩ := h1 c (.head _)
      obtain ⟨e, _⟩ := digitChar_of_isDigit hc
      rw [Nat.ofDigitChars_cons, Nat.ofDigitChars_nil, Nat.mul_zero, Nat.zero_add]
      refine ⟨by rw [Nat.toDigits_of_lt_base hd, e], fun hne => Nat.pos_of_ne_zero fun h0 => hne ?_⟩
      rw [h0] at e; rw [← e]; rfl
  | succ n ih =>
    intro ds hl h1 h2
    have ne : ds ≠ [] := by intro h; rw [h] at hl; simp at hl
    obtain ⟨xs, c, rfl⟩ : ∃ xs c, ds = xs ++ [c] := ⟨ds.dropLast, ds.getLast ne, (List.dropLast_concat_getLast ne).symm⟩
    have hxl : xs.length = n + 1 := by simpa using hl
    have hhead : (xs ++ [c]).head? = xs.head? := by cases xs with | nil => simp at hxl | cons => rfl
    have hx0 := h2 (by simp; omega)
    rw [hhead] at hx0
    obtain ⟨ih1, ih2⟩ := ih xs hxl (fun d hd => h1 d (List.mem_append_left _ hd)) fun _ => hx0
    obtain ⟨hc, hd⟩ := h1 c (by simp)
    obtain ⟨e, _⟩ := digitChar_of_isDigit hc
    have pos := ih2 hx0
    rw [Nat.ofDigitChars_append, Nat.ofDigitChars_cons, Nat.ofDigitChars_nil]
    refine ⟨?_, fun _ => Nat.lt_of_lt_of_le (Nat.mul_pos (by omega) pos) (Nat.le_add_right ..)⟩
    rw [← Nat.toDigits_append_toDigits hb pos hd, ih1, Nat.toDigits_of_lt_base hd, e]

theorem toDigits_inj {b m n : Nat} (hb : 1 < b) (hb' : b ≤ 10) (h : Nat.toDigits b m = Nat.toDigits b n) : m = n := by
  rw [← Nat.ofDigitChars_toDigits (n := m) hb hb', h, Nat.ofDigitChars_toDigits hb hb']

/-! ## Spaces and strings -/

abbrev IsBlank (c : Char) : Prop := c = ' ' ∨ c = '\t' ∨ c = '\n' ∨ c = '\r'

theorem skip_eq (cs : List Char) : ∃ a, cs = a ++ skip cs ∧ Blank a := by
  induction cs with
  | nil => exact ⟨[], rfl, by simp [Blank]⟩
  | cons c cs ih =>
    unfold skip
    split
    · rename_i h
      obtain ⟨a, e, ha⟩ := ih
      exact ⟨c :: a, by rw [List.cons_append, ← e], List.forall_mem_cons.2 ⟨h, ha⟩⟩
    · exact ⟨[], rfl, by simp [Blank]⟩

theorem skip_blank {a cs : List Char} (h : Blank a) : skip (a ++ cs) = skip cs := by
  induction a with
  | nil => rfl
  | cons c a ih =>
    rw [List.cons_append, skip, ite_eq_left (h c (.head _))]
    exact ih fun d hd => h d (.tail _ hd)

theorem skip_stop {c : Char} {cs : List Char} (h : ¬ IsBlank c) : skip (c :: cs) = c :: cs := by
  rw [skip, ite_eq_right h]

abbrev PlainChar (c : Char) : Prop := c ≠ '"' ∧ c ≠ '\\' ∧ 0x20 ≤ c.toNat

theorem readString_right {acc cs rest : List Char} {s : String} (h : readString acc cs = .ok (s, rest)) :
    ∃ w, cs = w ++ '"' :: rest ∧ s = String.ofList (acc.reverse ++ w) ∧ ∀ c ∈ w, PlainChar c := by
  induction cs generalizing acc with
  | nil => simp [readString] at h
  | cons c cs ih =>
    unfold readString at h
    split at h
    · rename_i e; cases e; cases h; exact ⟨[], rfl, by simp, by simp⟩
    · cases h
    · rename_i n1 n2 e; cases e
      split at h
      · cases h
      · rename_i hc
        obtain ⟨w, e, hs, hw⟩ := ih h
        refine ⟨c :: w, by rw [e]; rfl, by simpa using hs, List.forall_mem_cons.2 ⟨⟨fun e => ?_, fun e => ?_, by omega⟩, hw⟩⟩
        · subst e; exact n1 rfl
        · subst e; exact n2 rfl
    · cases h

theorem readString_all {w rest : List Char} (hw : ∀ c ∈ w, PlainChar c) (acc : List Char) :
    readString acc (w ++ '"' :: rest) = .ok (String.ofList (acc.reverse ++ w), rest) := by
  induction w generalizing acc with
  | nil => simp [readString]
  | cons c w ih =>
    obtain ⟨h1, h2, h3⟩ := hw c (.head _)
    rw [List.cons_append]; unfold readString
    split
    · rename_i e; cases e; exact absurd rfl h1
    · rename_i e; cases e; exact absurd rfl h2
    · rename_i e; cases e
      rw [ite_eq_right (by omega), ih fun d hd => hw d (.tail _ hd)]; simp
    · rename_i e; cases e

/-! ## Right: what the reader reads is written -/

theorem bind_ok {x : R α} {f : α → R β} {b : β} (h : (x >>= f) = .ok b) : ∃ a, x = .ok a ∧ f a = .ok b := by
  cases x with
  | error => cases h
  | ok a => exact ⟨a, rfl, h⟩

theorem Blank.append {a b : List Char} (ha : Blank a) (hb : Blank b) : Blank (a ++ b) := fun c h => (List.mem_append.1 h).elim (ha c) (hb c)

theorem Items.space {k l ds b} (hb : Blank b) (h : Items k l ds) : Items k l (b ++ ds) := by
  cases h with
  | one ha h hc => simpa [List.append_assoc] using Items.one (hb.append ha) h hc
  | more ha h hc r => simpa [List.append_assoc] using Items.more (hb.append ha) h hc r

theorem Members.space {k l ds b} (hb : Blank b) (h : Members k l ds) : Members k l (b ++ ds) := by
  cases h with
  | one ha hn h1 h2 h hd => simpa [List.append_assoc] using Members.one (hb.append ha) hn h1 h2 h hd
  | more ha hn h1 h2 h hd r => simpa [List.append_assoc] using Members.more (hb.append ha) hn h1 h2 h hd r

theorem read_right_in (n : Nat) :
    (∀ room cs t rest, readValueIn n room cs = .ok (t, rest) → ∃ a ds, cs = a ++ ds ++ rest ∧ Blank a ∧ Text room t ds) ∧
    (∀ room acc cs t rest, readItemsIn n room acc cs = .ok (t, rest) → ∃ l ds, t = .arr (acc.reverse ++ l) ∧ cs = ds ++ ']' :: rest ∧ Items room l ds) ∧
    (∀ room acc cs t rest, readMembersIn n room acc cs = .ok (t, rest) → (acc.map (·.1)).Nodup →
      ∃ l ds, t = .obj (acc.reverse ++ l) ∧ cs = ds ++ '}' :: rest ∧ Members room l ds ∧ ((acc.reverse ++ l).map (·.1)).Nodup) := by
  induction n with
  | zero => exact ⟨fun _ _ _ _ h => (nomatch h), fun _ _ _ _ _ h => (nomatch h), fun _ _ _ _ _ h => (nomatch h)⟩
  | succ n ih =>
    obtain ⟨iv, ii, im⟩ := ih
    refine ⟨fun room cs t rest h => ?_, fun room acc cs t rest h => ?_, fun room acc cs t rest h hacc => ?_⟩
    · rw [rounds3.value] at h
      unfold Round.readValue at h
      obtain ⟨a, ha, hb⟩ := skip_eq cs
      split at h
      · rename_i e; cases h; exact ⟨a, _, by rw [ha, e]; simp, hb, .null⟩
      · rename_i e
        obtain ⟨⟨s, r⟩, h1, h2⟩ := bind_ok h
        cases h2
        obtain ⟨w, e', hs, hw⟩ := readString_right h1
        have hl : s.toList = w := by rw [hs]; simp
        refine ⟨a, _, ?_, hb, .str (s := s) (by unfold Plain; rw [hl]; exact hw)⟩
        rw [ha, e, e', hl]; simp
      · rename_i cs' e
        split at h
        · cases h
        · rename_i hr
          obtain ⟨k, rfl⟩ := Nat.exists_eq_succ_of_ne_zero hr
          obtain ⟨b, hb', hbb⟩ := skip_eq cs'
          split at h
          · rename_i e'; cases h; exact ⟨a, _, by rw [ha, e, hb', e']; simp, hb, .arrEmpty hbb⟩
          · obtain ⟨l, ds, rfl, e'', hi⟩ := ii _ _ _ _ _ h
            -- the spaces before the first item belong to it
            refine ⟨a, '[' :: (b ++ ds) ++ [']'], by rw [ha, e, hb', e'']; simp, hb, .arr ?_⟩
            exact Items.space hbb hi
      · rename_i cs' e
        split at h
        · cases h
        · rename_i hr
          obtain ⟨k, rfl⟩ := Nat.exists_eq_succ_of_ne_zero hr
          obtain ⟨b, hb', hbb⟩ := skip_eq cs'
          split at h
          · rename_i e'; cases h; exact ⟨a, _, by rw [ha, e, hb', e']; simp, hb, .objEmpty hbb⟩
          · obtain ⟨l, ds, rfl, e'', hi, hn⟩ := im _ _ _ _ _ h (by simp)
            refine ⟨a, '{' :: (b ++ ds) ++ ['}'], by rw [ha, e, hb', e'']; simp, hb, .obj ?_ hn⟩
            exact Members.space hbb hi
      · rename_i c cs' _ _ _ _ e
        dsimp only at h
        split at h
        · cases h
        · rename_i hd
          cases h
          have hd1 : (c :: cs').takeWhile Char.isDigit ≠ [] := fun h => hd (.inl h)
          have hc : c.isDigit := by
            cases hc : c.isDigit with
            | true => rfl
            | false => exact absurd (by rw [List.takeWhile_cons, hc]; rfl) hd1
          refine ⟨a, (c :: cs').takeWhile Char.isDigit, ?_, hb, ?_⟩
          · rw [List.append_assoc]
            have := List.takeWhile_append_dropWhile (p := Char.isDigit) (l := c :: cs')
            have h2 : (c :: cs').drop ((c :: cs').takeWhile Char.isDigit).length = (c :: cs').dropWhile Char.isDigit := by
              conv => lhs; arg 2; rw [← this]
              rw [List.drop_left]
            rw [h2, this, ← e]; exact ha
          · have := toDigits_ofDigitChars (b := 10) (by decide) (by decide) ((c :: cs').takeWhile Char.isDigit) hd1
              (fun d hd => ⟨(List.all_eq_true.1 (List.all_takeWhile (p := Char.isDigit) (l := c :: cs'))) d hd,
                (digitChar_of_isDigit ((List.all_eq_true.1 (List.all_takeWhile (p := Char.isDigit) (l := c :: cs'))) d hd)).2⟩)
              (fun hl h0 => hd (.inr ⟨by rw [List.takeWhile_cons, hc] at h0; simpa using h0, hl⟩))
            have t := Text.num (k := room) (Nat.ofDigitChars 10 ((c :: cs').takeWhile Char.isDigit) 0)
            rw [this] at t
            exact t
      · cases h
    · rw [rounds3.items] at h
      unfold Round.readItems at h
      obtain ⟨⟨v, r⟩, h1, h2⟩ := bind_ok h
      obtain ⟨a, ds, e, ha, ht⟩ := iv _ _ _ _ h1
      obtain ⟨b, hb, hbb⟩ := skip_eq r
      dsimp only at h2
      split at h2
      · rename_i e'
        obtain ⟨l, ds', rfl, e'', hi⟩ := ii _ _ _ _ _ h2
        refine ⟨v :: l, _, by simp, ?_, .more ha ht hbb hi⟩
        rw [e, hb, e', e'']; simp
      · rename_i e'; cases h2
        exact ⟨[v], _, by simp, by rw [e, hb, e']; simp, .one ha ht hbb⟩
      · cases h2
    · rw [rounds3.members] at h
      unfold Round.readMembers at h
      obtain ⟨a, ha, hab⟩ := skip_eq cs
      split at h
      · rename_i cs1 e
        obtain ⟨⟨k, r⟩, h1, h2⟩ := bind_ok h
        obtain ⟨w, e1, hk, hw⟩ := readString_right h1
        have hl : k.toList = w := by rw [hk]; simp
        have hp : Plain k := by unfold Plain; rw [hl]; exact hw
        obtain ⟨b, hb, hbb⟩ := skip_eq r
        dsimp only at h2
        split at h2
        · cases h2
        · rename_i hnew
          have hacc' : (((k, J.null) :: acc).map (·.1)).Nodup := by
            rw [List.map_cons, List.nodup_cons]
            refine ⟨fun hm => hnew ?_, hacc⟩
            obtain ⟨p, hp, e⟩ := List.mem_map.1 hm
            exact List.any_eq_true.2 ⟨p, hp, by simpa using e⟩
          split at h2
          · rename_i cs2 e2
            obtain ⟨⟨v, r2⟩, h3, h4⟩ := bind_ok h2
            obtain ⟨c, ds, e3, hc, ht⟩ := iv _ _ _ _ h3
            obtain ⟨d, hd, hdb⟩ := skip_eq r2
            dsimp only at h4
            split at h4
            · rename_i e4
              obtain ⟨l, ds', rfl, e5, hi, hn⟩ := im _ _ _ _ _ h4 (by simpa using hacc')
              refine ⟨(k, v) :: l, _, by simp, ?_, .more hab hp hbb hc ht hdb hi, by simpa using hn⟩
              rw [ha, e, e1, hb, e2, e3, hd, e4, e5, hl]; simp
            · rename_i e4; cases h4
              refine ⟨[(k, v)], _, by simp, ?_, .one hab hp hbb hc ht hdb, ?_⟩
              · rw [ha, e, e1, hb, e2, e3, hd, e4, hl]; simp
              · have : (acc.reverse ++ [(k, v)]).map (·.1) = (((k, J.null) :: acc).map (·.1)).reverse := by simp
                rw [this]; exact List.pairwise_reverse.2 (hacc'.imp fun h => Ne.symm h)
            · cases h4
          · cases h2
      · cases h
/-! ## All: what is written is read -/

/-- The first letter of a tree is no space and closes nothing. -/
theorem Text.first {k t ds} (h : Text k t ds) : ∃ c r, ds = c :: r ∧ ¬ IsBlank c ∧ c ≠ ']' ∧ c ≠ '}' := by
  cases h with
  | null => exact ⟨_, _, rfl, by decide, by decide, by decide⟩
  | num n =>
    cases hd : Nat.toDigits 10 n with
    | nil => exact absurd hd Nat.toDigits_ne_nil
    | cons c r =>
      have hc : c.isDigit := Nat.isDigit_of_mem_toDigits (b := 10) (n := n) (by decide) (by decide) (by rw [hd]; exact .head _)
      refine ⟨c, r, rfl, ?_, ?_, ?_⟩
      · rintro (h | h | h | h) <;> subst h <;> exact absurd hc (by decide)
      · rintro rfl; exact absurd hc (by decide)
      · rintro rfl; exact absurd hc (by decide)
  | str | arrEmpty | arr | objEmpty | obj => exact ⟨_, _, rfl, by decide, by decide, by decide⟩

theorem Items.first {k l ds} (h : Items k l ds) (rest : List Char) : ∃ c r, skip (ds ++ rest) = c :: r ∧ c ≠ ']' := by
  cases h with
  | one ha h _ | more ha h _ _ =>
    obtain ⟨c, r, rfl, h1, h2, _⟩ := h.first
    simp only [List.append_assoc, List.cons_append]
    rw [skip_blank ha, skip_stop h1]
    exact ⟨_, _, rfl, h2⟩

theorem Members.first {k l ds} (h : Members k l ds) (rest : List Char) : ∃ r, skip (ds ++ rest) = '"' :: r := by
  cases h with
  | one ha | more ha =>
    simp only [List.append_assoc, List.cons_append]
    rw [skip_blank ha, skip_stop (by decide)]
    exact ⟨_, rfl⟩

/-- What follows doesn't go on with digits. -/
def Ended (rest : List Char) : Prop := ∀ c r, rest = c :: r → c.isDigit = false

theorem Ended.blank {b : List Char} {c : Char} {rest : List Char} (hb : Blank b) (hc : c.isDigit = false) : Ended (b ++ c :: rest) := by
  intro d r e
  cases b with
  | nil => cases e; exact hc
  | cons x b =>
    cases e
    rcases hb d (.head _) with h | h | h | h <;> subst h <;> decide

theorem readValue_blank {room a cs} (ha : Blank a) : readValue room (a ++ cs) = readValue room cs := by
  rw [read_text.1]; unfold Round.readValue; rw [skip_blank ha]

theorem readItems_skip {k acc cs} : readItems k acc (skip cs) = readItems k acc cs := by
  obtain ⟨a, e, ha⟩ := skip_eq cs
  conv => rhs; rw [e]
  rw [read_text.2.1]; unfold Round.readItems; rw [readValue_blank ha]

theorem skip_skip (cs : List Char) : skip (skip cs) = skip cs := by
  obtain ⟨a, e, ha⟩ := skip_eq cs
  conv => rhs; rw [e]
  rw [skip_blank ha]

theorem readMembers_skip {k acc cs} : readMembers k acc (skip cs) = readMembers k acc cs := by
  rw [read_text.2.2]; unfold Round.readMembers; rw [skip_skip]

/-- A number from 10 on doesn't begin with 0. -/
theorem toDigits_head {n : Nat} (hn : 0 < n) : (Nat.toDigits 10 n).head? ≠ some '0' := by
  induction n using Nat.strongRecOn with
  | _ n ih =>
    by_cases h : n < 10
    · rw [Nat.toDigits_of_lt_base h]
      intro e
      have : ∀ k, 0 < k → k < 10 → [Nat.digitChar k].head? ≠ some '0' := by
        intro k h1 h2
        have : k = 1 ∨ k = 2 ∨ k = 3 ∨ k = 4 ∨ k = 5 ∨ k = 6 ∨ k = 7 ∨ k = 8 ∨ k = 9 := by omega
        rcases this with h | h | h | h | h | h | h | h | h <;> subst h <;> decide
      exact this n hn h e
    · rw [Nat.toDigits_eq_ite (by decide), ite_eq_right h, List.head?_append]
      have := ih (n / 10) (by omega) (by omega)
      cases hh : (Nat.toDigits 10 (n / 10)).head? with
      | none => exact absurd (List.head?_eq_none_iff.1 hh) Nat.toDigits_ne_nil
      | some c => rw [hh] at this; simpa using this

theorem new_name {acc l : List (String × J)} {n : String} {t : J} (once : ((acc.reverse ++ (n, t) :: l).map (·.1)).Nodup) : ¬ acc.any (·.1 == n) = true := by
  intro h
  obtain ⟨p, hp, e⟩ := List.any_eq_true.1 h
  rw [List.map_append] at once
  exact (List.nodup_append.1 once).2.2 p.1 (List.mem_map.2 ⟨p, List.mem_reverse.2 hp, rfl⟩) n (by simp) (by simpa using e)

/-- The items that are read go behind those that were there. -/
theorem read_all_in {k t ds} (h : Text k t ds) : ∀ rest, Ended rest → readValue k (ds ++ rest) = .ok (t, rest) := by
  refine Text.rec
    (motive_1 := fun k t ds _ => ∀ rest, Ended rest → readValue k (ds ++ rest) = .ok (t, rest))
    (motive_2 := fun k l ds _ => ∀ acc rest, readItems k acc (ds ++ ']' :: rest) = .ok (.arr (acc.reverse ++ l), rest))
    (motive_3 := fun k l ds _ => ∀ acc rest, ((acc.reverse ++ l).map (·.1)).Nodup → readMembers k acc (ds ++ '}' :: rest) = .ok (.obj (acc.reverse ++ l), rest))
    ?_ ?_ ?_ ?_ ?_ ?_ ?_ ?_ ?_ ?_ ?_ h
  · intro k rest _
    rw [read_text.1]; rfl
  · intro k n rest hr
    rw [read_text.1]; unfold Round.readValue
    have all : ∀ c ∈ Nat.toDigits 10 n, c.isDigit := fun c hc => Nat.isDigit_of_mem_toDigits (by decide) (by decide) hc
    have tw : (Nat.toDigits 10 n ++ rest).takeWhile Char.isDigit = Nat.toDigits 10 n := by
      rw [List.takeWhile_append_of_pos all]
      cases rest with
      | nil => simp
      | cons c r => rw [List.takeWhile_cons, hr c r rfl]; simp
    obtain ⟨c, r, e, h1, _⟩ := (Text.num (k := k) n).first
    have hc : c.isDigit := all c (by rw [e]; exact .head _)
    rw [e, List.cons_append, skip_stop h1]
    split
    · rename_i e'; injection e' with h; subst h; exact absurd hc (by decide)
    · rename_i e'; injection e' with h; subst h; exact absurd hc (by decide)
    · rename_i e'; injection e' with h; subst h; exact absurd hc (by decide)
    · rename_i e'; injection e' with h; subst h; exact absurd hc (by decide)
    · rename_i e'; cases e'
      dsimp only
      rw [← List.cons_append, ← e, tw]
      rw [ite_eq_right]
      · have := Nat.ofDigitChars_toDigits (b := 10) (n := n) (by decide) (by decide)
        rw [List.drop_left]
        unfold Nat.ofDigitChars at this
        rw [this]
      · rintro (h | ⟨h, hl⟩)
        · exact Nat.toDigits_ne_nil h
        · subst h
          -- only 0 begins with 0
          by_cases hn : n < 10
          · rw [Nat.toDigits_of_lt_base hn] at hl; simp at hl
          · exact toDigits_head (n := n) (by omega) (by rw [e]; rfl)
    · rename_i e'; cases e'
  · intro k s hp rest _
    rw [read_text.1]; unfold Round.readValue
    rw [List.append_assoc, List.cons_append, skip_stop (by decide)]
    simp only [List.cons_append, List.nil_append]
    rw [readString_all hp]
    simp [bind, Except.bind]
  · intro k b hb rest _
    rw [read_text.1]; unfold Round.readValue
    rw [List.append_assoc, List.cons_append, skip_stop (by decide)]
    simp only [List.cons_append, List.nil_append]
    rw [ite_eq_right (by omega), skip_blank hb, skip_stop (by decide)]
    rfl
  · intro k l cs hi ih rest _
    rw [read_text.1]; unfold Round.readValue
    rw [List.append_assoc, List.cons_append, skip_stop (by decide)]
    simp only [List.cons_append, List.nil_append]
    rw [ite_eq_right (by omega)]
    obtain ⟨c, r, e, hc⟩ := hi.first (']' :: rest)
    have := ih [] rest
    rw [e]
    split
    · rename_i e'; cases e'; exact absurd rfl hc
    · rw [← e, readItems_skip]; exact this
  · intro k b hb rest _
    rw [read_text.1]; unfold Round.readValue
    rw [List.append_assoc, List.cons_append, skip_stop (by decide)]
    simp only [List.cons_append, List.nil_append]
    rw [ite_eq_right (by omega), skip_blank hb, skip_stop (by decide)]
    rfl
  · intro k l cs hi once ih rest _
    rw [read_text.1]; unfold Round.readValue
    rw [List.append_assoc, List.cons_append, skip_stop (by decide)]
    simp only [List.cons_append, List.nil_append]
    rw [ite_eq_right (by omega)]
    obtain ⟨r, e⟩ := hi.first ('}' :: rest)
    have := ih [] rest (by simpa using once)
    rw [e]
    split
    · rename_i e'; cases e'
    · rw [← e, readMembers_skip]; exact this
  · intro k t a cs b ha _ hb ih acc rest
    rw [read_text.2.1]; unfold Round.readItems
    simp only [List.append_assoc]
    rw [readValue_blank ha, ih _ (.blank hb (by decide))]
    simp only [bind, Except.bind]
    rw [skip_blank hb, skip_stop (by decide)]
    simp
  · intro k t a cs b l ds ha _ hb _ ih ihr acc rest
    rw [read_text.2.1]; unfold Round.readItems
    simp only [List.append_assoc, List.cons_append]
    rw [readValue_blank ha, ih _ (.blank hb (by decide))]
    simp only [bind, Except.bind]
    rw [skip_blank hb, skip_stop (by decide)]
    simp only [ihr]; simp
  · intro k n t a b c cs d ha hn hb hc _ hd ih acc rest once
    rw [read_text.2.2]; unfold Round.readMembers
    simp only [List.append_assoc, List.cons_append]
    rw [skip_blank ha, skip_stop (by decide)]
    simp only
    rw [readString_all hn]
    simp only [bind, Except.bind, List.reverse_nil, List.nil_append, String.ofList_toList]
    rw [ite_eq_right (new_name once), skip_blank hb, skip_stop (by decide)]
    simp only
    rw [readValue_blank hc, ih _ (.blank hd (by decide))]
    simp only
    rw [skip_blank hd, skip_stop (by decide)]
    simp
  · intro k n t a b c cs d l ds ha hn hb hc _ hd _ ih ihr acc rest once
    rw [read_text.2.2]; unfold Round.readMembers
    simp only [List.append_assoc, List.cons_append]
    rw [skip_blank ha, skip_stop (by decide)]
    simp only
    rw [readString_all hn]
    simp only [bind, Except.bind, List.reverse_nil, List.nil_append, String.ofList_toList]
    rw [ite_eq_right (new_name once), skip_blank hb, skip_stop (by decide)]
    simp only
    rw [readValue_blank hc, ih _ (.blank hd (by decide))]
    simp only
    rw [skip_blank hd, skip_stop (by decide)]
    simp only
    rw [ihr _ _ (by simpa using once)]
    simp

/-! ## The whole text -/

/-- THEOREM. The reader reads the tree t exactly if the text writes t. -/
theorem read_iff (text : String) (t : J) :
    Decode.read text = .ok t ↔ ∃ a cs b, text.toList = a ++ cs ++ b ∧ Blank a ∧ Text 64 t cs ∧ Blank b := by
  constructor
  · intro h
    obtain ⟨⟨v, rest⟩, h1, h2⟩ := bind_ok h
    obtain ⟨a, ds, e, ha, ht⟩ := (read_right_in _).1 _ _ _ _ h1
    dsimp only at h2
    split at h2
    · rename_i hs
      cases h2
      obtain ⟨b, hb, hbb⟩ := skip_eq rest
      rw [hs, List.append_nil] at hb
      exact ⟨a, ds, rest, e, ha, ht, hb ▸ hbb⟩
    · cases h2
  · rintro ⟨a, cs, b, e, ha, ht, hb⟩
    unfold Decode.read
    have hend : Ended b := by
      intro c r e; subst e
      rcases hb c (.head _) with h | h | h | h <;> subst h <;> decide
    rw [e, List.append_assoc, readValue_blank ha, read_all_in ht _ hend]
    have : skip b = [] := by
      have := skip_blank (cs := []) hb
      rwa [List.append_nil] at this
    simp only [bind, Except.bind, this, ite_true]

/-- THEOREM. A file writes a tree exactly if it is strict UTF-8 and the reader reads that tree. -/
theorem file_iff (bytes : ByteArray) (t : J) : File bytes t ↔ ∃ text : String, text.toUTF8 = bytes ∧ Decode.read text = .ok t := by
  constructor
  · rintro ⟨text, a, cs, b, h, e, ha, ht, hb⟩; exact ⟨text, h, (read_iff _ _).2 ⟨a, cs, b, e, ha, ht, hb⟩⟩
  · rintro ⟨text, h, hr⟩; obtain ⟨a, cs, b, e, ha, ht, hb⟩ := (read_iff _ _).1 hr; exact ⟨text, a, cs, b, h, e, ha, ht, hb⟩

/-- THEOREM. No file writes two trees. -/
theorem File.one {bytes : ByteArray} {t t' : J} (h : File bytes t) (h' : File bytes t') : t = t' := by
  obtain ⟨x, hx, hr⟩ := (file_iff _ _).1 h
  obtain ⟨y, hy, hr'⟩ := (file_iff _ _).1 h'
  have : x = y := String.toByteArray_inj.1 (hx.trans hy.symm)
  subst this
  exact Except.ok.inj (hr.symm.trans hr')

end LoomE4.Written
