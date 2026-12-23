From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-22T19:41:48-06:00

# Dot card 0284 · Loom · A new operation: the width of a number

**Why.** Sets held in a number are only useful if a program can walk through them. For that it needs the place of the highest or the lowest one-bit. The pages have no operation for either.

**Goal.** One page for the operation `width`, in the form of the other pages, complete enough to be built from.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `7bae139e15a710fc57c1136afbb8a795c8b267cc`.

| Input | SHA-256 | Where |
|---|---|---|
| `compiler/m2/editions/E3/EDITION.md` | `86eab0fefe8dcb4738a4edbc3575dc9e821619812e55c6415a08e6a9b2d48685` | LoomLang at the base |
| `compiler/m2/editions/E3/REFERENCE.md` | `5581271359319e42701e6aea037a7c6f77cc623df7b6c88bf43d18a01dfb102a` | LoomLang at the base |
| `reference/ocaml/PROGRAM-INPUT.md` | `ad1a70bc9a7b887b583dec29830566cbed652d54198be8071c4c0c1d25316abd` | LoomLang at the base |
| `docs/spec/evaluator/ADD.md` | `f1caaf8afb8e50858e33e9dc5077e15e83c500a24493d0843ef6d059a42bff82` | LoomLang at the base |
| `docs/spec/evaluator/COMPARE.md` | `1ad442cfd9ea8f76452108cf16ce13cf6a74949bd4bc121132cd1d8786c4599e` | LoomLang at the base |
| `docs/spec/evaluator/LENGTH.md` | `ce0cd437f6846db3ef4988d87f531c8f7b9895190f17b1b0c7609c8d802648d2` | LoomLang at the base |
| `docs/spec/evaluator/BITWISE.md` | `46c426a3e0d9301847876d6723901bcc7a0af13f8cf3197ef3caafb31303aeec` | LoomLang at the base |
| `docs/spec/evaluator/SHIFT.md` | `f420ea46239842f979a3ee08e04fdd8e6800b9f92083a6e9351644136a9e7b07` | LoomLang at the base |
| `docs/spec/evaluator/DIVMOD.md` | `796291e7fb9da66f85f03c3fe984bd17438eadd691000890b98d73b9a328b1fd` | LoomLang at the base |
| `compiler/m2/runtime/a1_nat.c` | `a7b07880d2c5f7db76d2a85bab48f07f25325869a2ee5259df676060c84a643f` | LoomLang at the base |
| `compiler/m2/runtime/a1_nat.h` | `381afb5213319da6090d0dc65baa7988ee2bcf5b3c591bef2bfc3575182b323a` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0273-GRAPHS-AS-NUMBERS/REPORT.md` | `621c889ef9f0782614220c560e2a4be43d11288a2ee1d89681c0d5204b167a78` | your comparison of ways to take a vertex out of a set; your branch `dot/0273-graphs-as-numbers` at `e7a636ddee6b498afb0a7aeceff000c5446fe52d` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. The definition; the value at zero; why the width and not the place of the highest bit.
2. The price in both kinds, what is paid before the operation reads anything, and why the price is fair. Can the price be known from the header alone?
3. All endings, with the lines of the record in the form of the page LENGTH.
4. The lowest one-bit from width and the operations of the pages BITWISE and SHIFT: the shortest way with its price. Is a second operation worth it? At least three answers with cost now and later.
5. How a program walks through a set of k members among n: the price as a formula, beside a list of members; from which density on is the number cheaper? A reviewer found that in the clique search the average set has about two members: what follows for that program?
6. The C function with its proof, and the statement in Lean form.
7. Thirty cases with expected results, prices and endings, among them 0, 1, powers of two and their neighbours, and widths at the edges of a word.

**Give.** Branch `dot/0284-width-of-a-number` from the base, holding only `dot-deliveries/2026-12-22-DOT-0284-WIDTH-OF-A-NUMBER/`: REPORT.md with the verdict and its limits first, the page as one file, the cases, the C text, the answer to point 5, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It checks the page against the others and recomputes the cases.
