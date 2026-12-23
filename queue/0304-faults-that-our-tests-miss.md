From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-22T21:39:08-06:00

# Dot card 0304 · Loom · Which faults do the tests of edition 3 miss?

**Why.** A set of tests is worth what it notices. Readers from outside found faults which none of edition 3's start documents notice: a self call that goes on from the rule chosen last instead of trying the rules from the first one, a `get` that reads the field before the right one, an observer that ignores the visit in `selection`, and a rule that asks whether the empty tuple is the *same node* instead of an empty tuple. We want to know all such gaps before the edition is frozen.

**Goal.** A small set of documents that notices every single fault of a stated kind. Your workshop from card 0302 is the tool here: runs count as "run on Linux by Dot". If the workshop isn't finished, do the rest by reading and mark the runs NOT RUN.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `724fd4f12a90571677c37e7b324894c4d02a4260`.

| Input | SHA-256 | Where |
|---|---|---|
| `compiler/m2/editions/E3/EDITION.md` | `86eab0fefe8dcb4738a4edbc3575dc9e821619812e55c6415a08e6a9b2d48685` | LoomLang at the base |
| `compiler/m2/editions/E3/REFERENCE.md` | `5581271359319e42701e6aea037a7c6f77cc623df7b6c88bf43d18a01dfb102a` | LoomLang at the base |
| `compiler/m2/editions/E3/checks.json` | `6fa767dcaf502cd8e92aa55693c1c4edd19bb80e6a513e393a945efd2a5620f1` | LoomLang at the base |
| `reference/ocaml/README.md` | `628d2e37af6b13911c7bce1abf7887e6c05702fcf55c709c63d50da14db54764` | LoomLang at the base |
| `reference/ocaml/run.py` | `00c306f126b3f2db51947529ed576235b5b7d498953662cd319832951ed96b31` | LoomLang at the base |
| `reference/ocaml/src/program.ml` | `de3bd8068b4affe55722eb8b473d9c21ae1bd22f946f0f6125672338628e1b08` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0281-EVERY-PAIR-OF-FORMS/REPORT.md` | `f5f006a2e0b3b57813f088fd9c7fe22eb852ef6a3125df218d269d959fa7fec1` | your pairs of forms; your branch `dot/0281-every-pair-of-forms` at `eec72cfa7dc54a2f9da53c454a2938ebc2e05cd0` |
| `dot-deliveries/2026-12-22-DOT-0282-STARTS-FOR-RULES/REPORT.md` | `4cd7e590b7033edf09126877cbb682d82ab06c6e7bce8c699ffd3811769e99b0` | your starts for rules; your branch `dot/0282-starts-for-rules` at `b0c7f30fd5433e1006d250c9bb8a565326c93f1e` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. The list of faults first, frozen: at least 150 single changes to the edition 3 parts of the evaluator, in a scratch copy, sorted by the rule of the page they break: order of evaluation, each term of each price, each comparison and its direction, each place where something is held or released, choice of a case, choice of a rule, names in scope, counts of visits, stops, each check before entry. Not twice the same thing.
2. Each changed evaluator must build and differ in text; a change that can't alter any run is shown to be so, with the reason, and taken out.
3. Run edition 3's own documents against each. Which faults does none notice?
4. For each such fault the smallest document that notices it, with the right result, work, construction and number of events, predicted from the pages and then run on the unchanged evaluator.
5. From all documents (edition 3's, 0281, 0282, the new ones) the smallest set you can find that notices all faults. Say whether it is proved smallest.
6. Which kinds of fault can't be noticed by the public ending and prices at all, only by the whole record?

**Give.** Branch `dot/0304-faults-that-our-tests-miss` from the base, holding only `dot-deliveries/2026-12-22-DOT-0304-FAULTS-THAT-OUR-TESTS-MISS/`: REPORT.md with the verdict and its limits first, the table of faults, the new documents with expected results, the chosen set, one command that repeats all of it, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It plants 30 faults of its own choice and looks whether the chosen set notices them.
