#!/usr/bin/env python3
"""twelve.py CHECKS-FOLDER: twelve faults of the third reader in parts 2 to 4, planted with the machinery of checks/faults.py.

For each fault every proof that it touches is mended, so that only a check can notice it."""
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, sys.argv.pop(1))
import faults as F
R, M, D = "LoomE3/Rules.lean", "Main.lean", "LoomE3/Decode.lean"
RET = "(p a ≤ k ∧ o.result = .returned (f a) ∧ total o.trace = p a) ∨ (¬ p a ≤ k ∧ ∃ r, o.result = .cut r) ∨"
F.FAULTS = [
 ("build", "2 any_run: some value comes out, not this one", F.HERE, R, RET, RET.replace("o.result = .returned (f a)", "(∃ v, o.result = .returned v)"),
  R, "exact .inl ⟨hk, (h₁ hk).1, (h₁ hk).2.1⟩", "exact .inl ⟨hk, ⟨_, (h₁ hk).1⟩, (h₁ hk).2.1⟩"),
 ("build", "2 any_run: only without a schedule", F.HERE, R, "    {σ : Schedule} {k : Pair} {o : Outcome} (ho : Runs P σ (enc a) k o) :", "    {k : Pair} {o : Outcome} (ho : Runs P none (enc a) k o) :"),
 ("build", "2 any_run: refused although the allowance covers", F.HERE, R, RET, RET.replace("(¬ p a ≤ k ∧ ∃ r, o.result = .cut r)", "(∃ r, o.result = .cut r)"),
  R, "exact .inr (.inl ⟨hk, r, hr⟩)", "exact .inr (.inl ⟨r, hr⟩)"),
 ("build", "2 exists_solves_iff: the checks before entry are forgotten", F.HERE, R, ": (∃ p, Solves P enc f p) ↔\n    Nonempty A ∧ ∀ a, P.enters none (enc a) = true ∧ ∃ k o,",
  ": (∃ p, Solves P enc f p) →\n    Nonempty A ∧ ∀ a, True ∧ ∃ k o,", R, "  constructor\n  · rintro ⟨p, hA, h⟩\n    refine ⟨hA, fun a => ⟨(h a).1, p a, ?_⟩⟩\n    obtain ⟨o, ho, _, h₁, _⟩ := (h a).2 (p a)\n    exact ⟨o, ho, (h₁ ⟨Nat.le_refl _, Nat.le_refl _⟩).1⟩\n  · rintro ⟨hA, h⟩\n    have h' : ∀ a, ∃ q, Returns P (enc a) (f a) q := fun a => by\n      obtain ⟨_, k, o, ho, hr⟩ := h a\n      have hb := behaves_of_finished ho (by rw [hr]; rfl)\n      rw [hr] at hb\n      exact ⟨_, hb⟩\n    exact ⟨fun a => Classical.choose (h' a), hA, fun a => ⟨(h a).1, Classical.choose_spec (h' a)⟩⟩\n",
  "  rintro ⟨p, hA, h⟩\n  refine ⟨hA, fun a => ⟨trivial, p a, ?_⟩⟩\n  obtain ⟨o, ho, _, h₁, _⟩ := (h a).2 (p a)\n  exact ⟨o, ho, (h₁ ⟨Nat.le_refl _, Nat.le_refl _⟩).1⟩\n"),
 ("compare", "3 the last document without a line feed is lost", F.HERE, M, "  return lines.push (b.extract start b.size)", "  return lines"),
 ("compare", "3 a CR alone ends a line too", F.HERE, M, "    if b[i]! = 10 then", "    if b[i]! = 10 ∨ b[i]! = 13 then"),
 ("compare", "3 the CR of an empty line counts as a document", F.HERE, M, "(if start < i ∧ b[i - 1]! = 13 then i - 1 else i)", "i"),
 ("compare", "3 a byte order mark is dropped in silence", F.HERE, M, "match Decode.documentOfBytes bytes with", "match Decode.documentOfBytes (if bytes.size > 3 ∧ bytes[0]! = 0xEF ∧ bytes[1]! = 0xBB ∧ bytes[2]! = 0xBF then bytes.extract 3 bytes.size else bytes) with"),
 ("compare", "3 the bytes FE and FF are left out", F.HERE, M, "match Decode.documentOfBytes bytes with", "match Decode.documentOfBytes ⟨bytes.data.filter (· < 0xFE)⟩ with"),
 ("build", "3 documentOfBytes_ok: there is some text", F.HERE, D, "∃ text : String, text.toUTF8 = bytes ∧ document text = .ok d", "∃ text : String, document text = .ok d", D, "exact ⟨_, rfl, h⟩", "exact ⟨_, h⟩"),
 ("build", "4 runs_iff_body: one direction only", F.HERE, R, "Runs P none x k o ↔ Ends P none (bodyStart P x e k) o := by", "Runs P none x k o → Ends P none (bodyStart P x e k) o := by",
  R, "  rw [Runs, ends_iff, ends_iff, run_go h₁, run_go h₂]\n", "  rw [Runs, ends_iff, ends_iff, run_go h₁, run_go h₂]; exact id\n", R, "(runs_iff_body hd hb hk).1 h", "runs_iff_body hd hb hk h"),
 ("build", "4 finished_enters_body: the unit of work is forgotten", F.HERE, R, "    1 ≤ k.W ∧ Ends P none (bodyStart P x e k) o := by", "    Ends P none (bodyStart P x e k) o := by", R, "  exact ⟨hk, (runs_iff_body hd hb hk).1 h⟩", "  exact (runs_iff_body hd hb hk).1 h"),
]
sys.exit(F.main())
