From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-22T20:00:08-06:00

# Dot card 0291 · Loom · Checking the values of a document without comparing all pairs

**Why.** Before a run starts, the values that come with the document are checked: labels, handles and contents must be right and not repeated where the pages forbid it. The present check compares pairs, so whoever writes a document with n values can force about n²/2 comparisons before anything is paid.

**Goal.** A check in about n·log n comparisons that accepts and refuses exactly the same documents, for the same reason.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `7bae139e15a710fc57c1136afbb8a795c8b267cc`.

| Input | SHA-256 | Where |
|---|---|---|
| `reference/ocaml/PROGRAM-INPUT.md` | `ad1a70bc9a7b887b583dec29830566cbed652d54198be8071c4c0c1d25316abd` | LoomLang at the base |
| `compiler/m2/editions/E3/EDITION.md` | `86eab0fefe8dcb4738a4edbc3575dc9e821619812e55c6415a08e6a9b2d48685` | LoomLang at the base |
| `compiler/m2/runtime/a1.h` | `3419332e24c808da6fb13d9f24c2227513692fdf593aeeb9ae49356dbaf553b8` | LoomLang at the base |
| `compiler/m2/runtime/a1_runtime.c` | `c2b975a18f069ac5b5fb5aa4da07689e554c1b3cdab2879e56f5384c2d67251f` | LoomLang at the base |
| `compiler/m2/runtime/a1_records.c` | `08a19e378ff0214216cbbb4424e75e9edfc4295671ea1ab0c03737295edfd4b4` | LoomLang at the base |
| `compiler/m2/runtime/a1_nat.c` | `a7b07880d2c5f7db76d2a85bab48f07f25325869a2ee5259df676060c84a643f` | LoomLang at the base |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. What is checked, from the pages and the C text: each condition, where, in which order, and which fault is reported if there are several.
2. The worst document for the present check: its family and the count.
3. An order on numbers, tuples and tagged values that is zero exactly for equal contents, with shared parts, and with a bound on its own cost; long equal prefixes are the danger. Prove both.
4. The new check: sorting, or a balanced tree, or another way; at least two, one chosen with reasons. The same first fault as before must be reported: how?
5. The memory it needs, and what happens when there is none.
6. The C text in the style of the files, with its proof, and a model in Python that compares old and new check on all documents with up to four small values and on 10,000 random ones with planted faults.
7. The number of comparisons for n = 10, 1,000 and 100,000, old and new.

**Give.** Branch `dot/0291-checking-an-offer-quickly` from the base, holding only `dot-deliveries/2026-12-22-DOT-0291-CHECKING-AN-OFFER-QUICKLY/`: REPORT.md with the verdict and its limits first, the conditions, the proofs, the C text, the model and its log, the counts, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It compiles the text and compares old and new on its own documents.
