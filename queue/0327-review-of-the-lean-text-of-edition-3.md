From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-23T00:45:13-06:00

# Dot card 0327 · Loom · Review: edition 3 in Lean, ready for the repository

**Why.** Edition 3 exists as a text in Lean 4 with an evaluator, 1,151 theorems and four checks. The project's owner decided that it goes into the repository as `reference/lean/E3`. Nobody but its author has reviewed this joined text. A theorem is worth as much as its definitions: that is the point of this review.

Also inputs, from the branch `claude/cloud-2026-12-22-lean-text-for-the-repository` at commit `e907dbfa48186d2007b150dc279f3aaf09d43cc2`:
- `cloud-deliveries/2026-12-22-lean-text-for-the-repository/REPORT.md`, SHA-256 `cfb26efd74ac4cbcf367e74e4d3b2e37d3a741f834ae870a4f9be8db523bc988`

Also inputs: all files under `reference/lean/E3/` at that commit.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `e28a039cd2a833427b9fce6cfe2321a429c5151c`.

| Input | SHA-256 | Where |
|---|---|---|
| `compiler/m2/editions/E3/EDITION.md` | `877eca8b6193694f8066cfeb8555d75a8124e7bf200a5110b488b535f8874564` | LoomLang at the base |
| `compiler/m2/editions/E3/descriptor.json` | `e72c0d21614c333e4a4f9c92c7f45d6eea9b1cce69246ea524d5b57d4b45e72e` | LoomLang at the base |
| `reference/ocaml/README.md` | `628d2e37af6b13911c7bce1abf7887e6c05702fcf55c709c63d50da14db54764` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/OUTPUT_BINDINGS.json` | `e2bcc363a9095f7b83c33a69f53fda42e6e3297b931dcbe926126b17c77e83b6` | your workshop; your branch `dot/0302-a-workshop-on-your-machine` at `53f1845667a9658a2554350943732c97b142c5a7` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. Before you open the Lean files, write down from EDITION.md what ten notions must say: a visit, a price of each arithmetic operation, a refusal, a stop, a hold, a match, a rule selection, admission, the k-th formed value, the digits read. Then compare definition by definition.
2. The main theorems in your own words, from the Lean statement alone: `held_cost_paid`, `made_number_paid`, `kth_forming_event`, `one_name_one_value`, `dead_stays_dead`, `core_decides`. Does README.md or THEOREMS.md promise more than one of them says? Is a hypothesis impossible to meet, so that a theorem is empty?
3. Build it on your machine with the pinned Lean, if it can be had there. No `sorry`, no axiom beyond Lean's three, no trusted shortcut hidden in a check?
4. The four checks: plant ten faults of your own in definitions, quotations and expected records. Can one of the commands pass wrongly, for example with an empty list?
5. `e3run` against the reference evaluator on 2,000 starts of your own making, among them programs with rules.
6. CHOICES.md: is a choice listed as settled that the page leaves open, or the other way round?
7. PASS, PASS WITH NITS or RETURN, corrections as a patch.

**Give.** Branch `dot/0327-review-of-the-lean-text-of-edition-3` from the base, holding only `dot-deliveries/2026-12-23-DOT-0327-REVIEW-OF-THE-LEAN-TEXT-OF-EDITION-3/`: REPORT.md with the verdict and its limits first, the notions with their comparison, the theorems in words, the logs, the corrections, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It reads your ten notions and repeats three of the faults.
