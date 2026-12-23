From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-22T22:20:51-06:00

# Dot card 0311 · Loom · Your first Loom program: a page for newcomers

**Why.** People who find Loom ask how to begin. The repository has rules and proofs, but no page that takes a reader from nothing to a running program in half an hour.

Every file listed in an OUTPUT_BINDINGS.json of the table is an input of this card too, at the commit given there.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `724fd4f12a90571677c37e7b324894c4d02a4260`.

| Input | SHA-256 | Where |
|---|---|---|
| `README.md` | `07c11f6b90e7a631af5248758264bfcb13a9dd5a43b50ab8a39327d5def24d59` | LoomLang at the base |
| `reference/ocaml/README.md` | `628d2e37af6b13911c7bce1abf7887e6c05702fcf55c709c63d50da14db54764` | LoomLang at the base |
| `reference/ocaml/PROGRAM-INPUT.md` | `720e3eff58218c4d8f16a2dd2a48c354ead819cf1a557a25ee48aaa6b5701588` | LoomLang at the base |
| `compiler/m2/editions/E3/EDITION.md` | `86eab0fefe8dcb4738a4edbc3575dc9e821619812e55c6415a08e6a9b2d48685` | LoomLang at the base |
| `docs/about/DESIGN-EXPLAINED.md` | `602037f5742a0745fd7a04277ca4308cafb85372915db1e7bfa07110c5d8747b` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/OUTPUT_BINDINGS.json` | `e2bcc363a9095f7b83c33a69f53fda42e6e3297b931dcbe926126b17c77e83b6` | your workshop; your branch `dot/0302-a-workshop-on-your-machine` at `53f1845667a9658a2554350943732c97b142c5a7` |
| `dot-deliveries/2026-12-22-DOT-0300-TEN-TASKS-FOR-NEWCOMERS/OUTPUT_BINDINGS.json` | `e30d5287e264d0fdc9515f6d593dcaac900b50805cdd866da46aad5d39cb4806` | your ten tasks; your branch `dot/0300-ten-tasks-for-newcomers` at `53036e48f8ba4ae1b7ca55f209ebc65a42f8419c` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. FIRST-PROGRAM.md, at most 250 lines, for somebody who can program or do mathematics but has never seen Loom. In this order: what a run of Loom gives that others don't (an exact price and a record that can be checked); building the evaluator on Linux and on Windows; the smallest start document, line by line; running it; reading its record; changing it so that it runs out of work, and seeing what is reported.
2. Then three programs that grow: adding a list of numbers, a function defined by rules, and a small search whose answer checks itself. Each with the whole start document as a file, the command, and the answer.
3. Every command and every shown output comes from a real run on your machine; a script makes the page's outputs again and says whether they still agree. What you could not run, such as the Windows build, is marked in the page.
4. Plain words, short sentences. Each Loom word is explained where it first appears. No promise that the repository doesn't keep: say what doesn't work yet.
5. The names of formed values will soon change (the k-th value formed will be called value k). Keep the places that show them few, and list them.
6. Let two fresh readers follow the page with nothing else in hand, and write down where each got stuck; mend the page after each. If you can't start fresh readers, say so and leave this NOT RUN.

**Give.** Branch `dot/0311-your-first-loom-program` from the base, holding only `dot-deliveries/2026-12-22-DOT-0311-YOUR-FIRST-LOOM-PROGRAM/`: REPORT.md with the verdict and its limits first, the page, its programs as files, the script, the notes of the readers, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It follows the page on another machine, word by word, and stops at the first place where something doesn't work as written.
