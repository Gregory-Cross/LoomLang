"""words.py ROOT v|x: pages, audit and planted faults of the two patches (run by hand once; the patches are what counts)."""
import re,sys
root,which=sys.argv[1:]; b=root+'/reference/lean/E3-shelf/'
def ed(f,*prs):
    s=open(f,encoding='utf-8').read()
    for o,n in prs: assert s.count(o)==1,(f,o[:60],s.count(o)); s=s.replace(o,n)
    open(f,'w',encoding='utf-8').write(s)
S0='.tuple [.nat n, .tuple (G.map fun r => .tuple (r.map .nat)), .nat d, .nat 0, .tuple [.tuple (choice.map .nat), .tuple (word.map .nat)], .tuple (lower.map fun r => .tuple (r.map .nat))]'
if which=='v':
    ed(root+'/examples/13-code-distance/README.md',("The second input claims d = 4 and is rejected.\n","""The second input claims d = 4 and is rejected.

**How much to allow.** For m rows of n places, let B be the number of binary digits of the largest of 6, n, m, 2^m and d, let q be the number of binary digits of 4B + 4, and let k = (n + 2) · (2^m + 2m + 4). This is always enough:

- work: k · (25B + 20q + 62)
- construction: k · (2B + 7)

It holds for a right certificate and for a wrong one, if all rows have the right length and hold only 0 and 1, with 2^m rows in `lower`. That is [proved](../../reference/lean/E3-shelf/README.md). It says that the run ends with an answer, not that the answer is yes, and nothing about seconds, memory or the length of the record.

For the first input m = 1, n = 3 and d = 3, so B = 3, q = 5 and k = 40. That gives 9480 and 520, a little more than twice what the run pays.
"""))
    ed(b+'README.md',("| 13 | `distanceRun` | [Shelf/Code/Proved.lean](Shelf/Code/Proved.lean) |\n","| 13 | `distanceRun` | [Shelf/Code/Proved.lean](Shelf/Code/Proved.lean) |\n| 13, how much is enough | `CodeAllowance.enough` | [Shelf/Code/Price/Allowance.lean](Shelf/Code/Price/Allowance.lean) |\n"),
     ("there is only one word, and so there is no yes (`least_pos`).\n","""there is only one word, and so there is no yes (`least_pos`).
- How much is enough: let G have m rows of n places, all 0 or 1; let the witness be m and n numbers 0 or 1, and let `lower` hold 2^m rows of n of them. They may say anything, right or wrong. With B = bits(max(6, n, m, 2^m, d)) and k = (n + 2) · (2^m + 2m + 4), an allowance of k · (25B + 20 · bits(4B + 4) + 62) work and k · (2B + 7) construction is enough: a run that nobody interrupts returns an answer (`CodeAllowance.enough`). bits(x) is the number of binary digits of x.
"""))
    ed(b+'Shelf.lean',("import Shelf.Code.Proved\n","import Shelf.Code.Proved\nimport Shelf.Code.Price.Allowance\n"))
    ed(b+'checks/Audit.lean',("`LoomE3.ShelfCode.least_pos,\n","`LoomE3.ShelfCode.least_pos, `LoomE3.CodeAllowance.enough,\n"),
     ("ShelfCode.program.enters none x = x.ok ShelfCode.program := ShelfCode.enters_code x\nend\n",f"""ShelfCode.program.enters none x = x.ok ShelfCode.program := ShelfCode.enters_code x
/-- How much is enough for 13: any numbers 0 and 1 in rows of the right lengths, right evidence or not. -/
example (n m d : Nat) (G lower : List (List Nat)) (choice word : List Nat) (B k : Nat) (hB : B = bits (max 6 (max n (max m (max (2 ^ m) d)))))
    (hk : k = (n + 2) * (2 ^ m + 2 * m + 4)) (hG : G.length = m ∧ ∀ r ∈ G, r.length = n ∧ ∀ x ∈ r, x < 2) (hc : choice.length = m ∧ ∀ x ∈ choice, x < 2)
    (hw : word.length = n ∧ ∀ x ∈ word, x < 2) (hl : lower.length = 2 ^ m ∧ ∀ r ∈ lower, r.length = n ∧ ∀ x ∈ r, x < 2)
    (a : Pair) (hW : k * (25 * B + 20 * bits (4 * B + 4) + 62) ≤ a.W) (hC : k * (2 * B + 7) ≤ a.C) (x : Value)
    (hx : x = {S0}) :
    ∃ o v, Runs ShelfCode.program none x a o ∧ (∀ o', Runs ShelfCode.program none x a o' → o' = o) ∧ o.result = .returned v := by
  subst hk hB hx
  obtain ⟨o, v, h1, h2, h3, _⟩ := CodeAllowance.enough ⟨hG.1, hG.2, hc.1, hc.2, hw.1, hw.2, hl.1, hl.2⟩ (k := a) ⟨hW, hC⟩
  exact ⟨o, v, h1, h2, h3⟩
/-- The numbers on the page of 13. -/
example : CodeAllowance.allowance 3 1 3 = ⟨9480, 520⟩ := by decide
end
"""))
    ed(b+'checks/check.py',('    ("the program of 13 in Lean lets a row hold a 2",','''    ("the allowance of 13 is too small", "Shelf/Code/Price/Allowance.lean", "(2 ^ m + 2 * m + 4)", "(2 ^ m + m + 1)"),
    ("one round too few is counted in 13", "Shelf/Code/Price/PairLoop.lean", "Rounds.splitBill k (loopSeg B n) (roundEnd B)", "Rounds.splitBill (k-1) (loopSeg B n) (roundEnd B)"),
    ("the allowance of 13 is enough for a yes only, all proofs mended", "Shelf/Code/Price/Allowance.lean", "theorem enough", "theorem enough0", """
theorem LoomE3.CodeAllowance.enough {n m d : Nat} {G W : List (List Nat)} {c w : List Nat} (h : LoomE3.CodeAllowance.Formed n m G W c w) {k : LoomE3.Pair}
    (hk : LoomE3.CodeAllowance.allowance n m d ≤ k) (_ : ∃ p, LoomE3.Returns LoomE3.ShelfCode.program (LoomE3.CodeAllowance.mainInput n d G c w W) (.case ⟨"code", 4⟩ 0 .empty) p) :
    ∃ o v, LoomE3.Runs LoomE3.ShelfCode.program none (LoomE3.CodeAllowance.mainInput n d G c w W) k o ∧
      (∀ o', LoomE3.Runs LoomE3.ShelfCode.program none (LoomE3.CodeAllowance.mainInput n d G c w W) k o' → o' = o) ∧
      o.result = .returned v ∧ LoomE3.total o.trace ≤ LoomE3.CodeAllowance.allowance n m d := LoomE3.CodeAllowance.enough0 h hk
"""),
    ("the program of 13 in Lean lets a row hold a 2",'''))
else:
    ed(root+'/examples/09-shortest-walk/README.md',("Try the first input with the distance 3 in the question","""**How much to allow.** For a graph with n points and m edges and a `path` of p edges, let M be the largest number in question and certificate, signs left off. Let B be the number of binary digits of the largest of 6, m and (p + 3) · M, let q be the number of binary digits of 4B + 4, and let k = 9m + 3n + 2p + 10. This is always enough:

- work: k · (25B + 18q + 55)
- construction: k · (2B + 6)

It holds for a right certificate and for a wrong one, also if the path names an edge that isn't there, as long as `S`, `T` and `P` have n numbers each. That is [proved](../../reference/lean/E3-shelf/README.md). It says that the run ends with an answer, not that the answer is yes, and nothing about seconds, memory or the length of the record.

For the first input n = 2, m = 1, p = 1 and M = 2, so B = 4 (the largest number is 8), q = 5 and k = 27. That gives 6615 and 378, less than twice what the run pays.

Try the first input with the distance 3 in the question"""))
    ed(b+'README.md',("[Shelf/Walk/NegativeSound.lean](Shelf/Walk/NegativeSound.lean) |\n","[Shelf/Walk/NegativeSound.lean](Shelf/Walk/NegativeSound.lean) |\n| 09, how much is enough | `WalkAllowance.enough` | [Shelf/Walk/Price/Allowance.lean](Shelf/Walk/Price/Allowance.lean) |\n"),
     ("exactly one of the three kinds has a certificate that the program accepts (`graphTrichotomy`).\n","""exactly one of the three kinds has a certificate that the program accepts (`graphTrichotomy`).
- How much is enough: let the graph be as in the line before, with m edges. In a certificate ⟨0, S, T, P, path⟩ let S, T and P have n entries, in ⟨1, S⟩ let S have n; for ⟨2, v, pre, cycle, post⟩ nothing more is asked. The certificate may say anything, right or wrong. Let p be the length of `path`, or 0, or that of pre, cycle and post together, and let no number in the input be larger than M. With B = bits(max(6, m, (p + 3) · M)) and k = 9m + 3n + 2p + 10, an allowance of k · (25B + 18 · bits(4B + 4) + 55) work and k · (2B + 6) construction is enough: a run that nobody interrupts returns an answer (`WalkAllowance.enough`). bits(x) is the number of binary digits of x.
"""))
    ed(b+'Shelf.lean',("import Shelf.Proved\n","import Shelf.Proved\nimport Shelf.Walk.Price.Allowance\n"))
    enc='.tuple [.nat n, .nat s, .nat t, .tuple (G.map fun e => .tuple [.nat e.u, .nat e.v, .tuple [.nat e.a, .nat e.b]]), c]'
    ed(b+'checks/Audit.lean',("`LoomE3.ShelfProved.enters_noPath, `LoomE3.ShelfProved.enters_negative,\n","`LoomE3.ShelfProved.enters_noPath, `LoomE3.ShelfProved.enters_negative,\n    `LoomE3.WalkAllowance.enough,\n"),
     ("(encodeCert q (negativeCert v pre cyc post)) unboundedResult p) := ⟨.rfl, .rfl, .rfl⟩\nend\n",f"""(encodeCert q (negativeCert v pre cyc post)) unboundedResult p) := ⟨.rfl, .rfl, .rfl⟩
/-- How much is enough for 09: any certificate of one of the three forms, right or not, with p edges named in it and no number above M. -/
example (n m p M s t : Nat) (G : List Edges.Edge) (c x : Value) (B k : Nat) (hB : B = bits (max 6 (max m ((p + 3) * M)))) (hk : k = 9 * m + 3 * n + 2 * p + 10)
    (hs : 1 ≤ s ∧ s ≤ n) (ht : 1 ≤ t ∧ t ≤ n) (hn : 1 ≤ n ∧ n ≤ M) (hm : G.length = m)
    (hG : ∀ e ∈ G, 1 ≤ e.u ∧ e.u ≤ n ∧ 1 ≤ e.v ∧ e.v ≤ n ∧ e.a ≤ M ∧ e.b ≤ M ∧ (e.a = 0 ∨ e.b = 0)) (hx : x = {enc})
    (hc : (∃ (S T : List Nat) (P : List (Nat × Nat)) (path : List Nat), S.length = n ∧ T.length = n ∧ P.length = n ∧ (∀ i ∈ S, i ≤ M) ∧ (∀ i ∈ T, i ≤ M) ∧
          (∀ i ∈ P, i.1 ≤ M ∧ i.2 ≤ M) ∧ (∀ i ∈ path, i ≤ M) ∧ p = path.length ∧
          c = .tuple [.nat 0, .tuple (S.map .nat), .tuple (T.map .nat), .tuple (P.map fun i => .tuple [.nat i.1, .nat i.2]), .tuple (path.map .nat)]) ∨
        (∃ S : List Nat, S.length = n ∧ (∀ i ∈ S, i ≤ M) ∧ p = 0 ∧ c = .tuple [.nat 1, .tuple (S.map .nat)]) ∨
        (∃ (v : Nat) (pre cyc post : List Nat), v ≤ M ∧ (∀ i ∈ pre, i ≤ M) ∧ (∀ i ∈ cyc, i ≤ M) ∧ (∀ i ∈ post, i ≤ M) ∧ p = pre.length + cyc.length + post.length ∧
          c = .tuple [.nat 2, .nat v, .tuple (pre.map .nat), .tuple (cyc.map .nat), .tuple (post.map .nat)]))
    (a : Pair) (hW : k * (25 * B + 18 * bits (4 * B + 4) + 55) ≤ a.W) (hC : k * (2 * B + 6) ≤ a.C) :
    ∃ o v, Runs program none x a o ∧ (∀ o', Runs program none x a o' → o' = o) ∧ o.result = .returned v := by
  have f : WalkAllowance.Formed n M c p := by
    rcases hc with ⟨S, T, P, path, h1, h2, h3, h4, h5, h6, h7, rfl, rfl⟩ | ⟨S, h1, h2, rfl, rfl⟩ | ⟨v, pre, cyc, post, h1, h2, h3, h4, rfl, rfl⟩
    · exact .distance S T P path ⟨h1, h2, h3, h4, h5, h6, h7⟩
    · exact .noWalk S ⟨h1, h2⟩
    · exact .noLeast v pre cyc post ⟨h1, h2, h3, h4⟩
  subst hk hB hx hm
  obtain ⟨o, v, h1, h2, h3, _⟩ := WalkAllowance.enough hn.2 ⟨hn.1, hs.1, hs.2, ht.1, ht.2, hG⟩ f (k := a) ⟨hW, hC⟩
  exact ⟨o, v, h1, h2, h3⟩
/-- The numbers on the page of 09. -/
example : WalkAllowance.allowance 2 1 1 2 = ⟨6615, 378⟩ := by decide
end
"""))
    ed(b+'checks/check.py',('''    ("a definition's false example is called true",''','''    ("the allowance of 09 is too small", "Shelf/Walk/Price/Allowance.lean", "let k := 9 * m + 3 * n + 2 * p + 10", "let k := 9 * m + 3 * n + p + 10"),
    ("the end of a loop is free in 09", "Shelf/Walk/Price/Arrays.lean", "def arrEnd (B:Nat):Pair:=bill B 3 1 0 0 0 0 0 0", "def arrEnd (B:Nat):Pair:=bill B 3 0 0 0 0 0 0 0"),
    ("the allowance of 09 is enough for a yes only, all proofs mended", "Shelf/Walk/Price/Allowance.lean", "theorem enough", "theorem enough0", """
open LoomE3 LoomE3.WalkAllowance LoomE3.ShortestShelf in
theorem LoomE3.WalkAllowance.enough {n M s t p : Nat} {G : List Edges.Edge} {c : Value} (hM : n ≤ M) (hG : graphForm n M s t G) (hc : Formed n M c p) {k : Pair}
    (hk : allowance n G.length p M ≤ k) (_ : ∃ a b q, Returns program (entryInput n s t G c) (.case ⟨"shortest", 1⟩ 0 (.tuple [.nat a, .nat b])) q) :
    ∃ o v, Runs program none (entryInput n s t G c) k o ∧ (∀ o', Runs program none (entryInput n s t G c) k o' → o' = o) ∧
      o.result = .returned v ∧ total o.trace ≤ allowance n G.length p M := enough0 hM hG hc hk
"""),
    ("a definition's false example is called true",'''))
