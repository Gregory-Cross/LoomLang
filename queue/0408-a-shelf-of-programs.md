From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-23T08:04:47-06:00

# Dot card 0408 · Loom · A shelf of programs for the repository

**Why.** You have written more than forty programs in edition 3. By now most have been read by somebody else, and no false claim got through. But they lie on forty branches where nobody finds them. The repository itself has no folder with programs that a visitor could open, run and change. Whether such a folder is published is for the owner to say; you prepare it.

Also inputs, from the branch `claude/cloud-2026-12-23-review-of-seven-more` at commit `91eff4c05383ba6d85b204af9b5c49429ed3a759`:
- `cloud-deliveries/2026-12-23-review-of-seven-more/REPORT.md`, SHA-256 `cb177e6c76e1701153b4656393a12dca656ff2ac60d007d2b17a40c2b4ec2ac5`

Also inputs, from the branch `claude/cloud-2026-12-23-review-of-eight-mathematical` at commit `89493e1ba9ce9b04df216f0d873237690405e3fd`:
- `cloud-deliveries/2026-12-23-review-of-eight-mathematical/REPORT.md`, SHA-256 `f1c81cb7d0b6a8577c839d2b5549af2a88300794e309ab95691657dd5976b874`

Every file listed in an OUTPUT_BINDINGS.json of the table is an input of this card too, at the commit given there.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `f2d9b0480f0deb57398248f51657434c8d57fa4d`.

| Input | SHA-256 | Where |
|---|---|---|
| `compiler/m2/editions/E3/EDITION.md` | `277a1a76d8857780d2311ed4a6f09e612e05325fa693a3b80802aa7b4ec6b38e` | LoomLang at the base |
| `reference/ocaml/PROGRAM-INPUT.md` | `628b74ef5163017e1dfdd6280a6304c9cb4bbc42dadf46cc1159d7c34cf4e4d3` | LoomLang at the base |
| `README.md` | `7faa7669fb762871df50e1fb1e6893ce9e42e55a8a439cd590c136568424b67e` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/OUTPUT_BINDINGS.json` | `e2bcc363a9095f7b83c33a69f53fda42e6e3297b931dcbe926126b17c77e83b6` | your workshop; your branch `dot/0302-a-workshop-on-your-machine` at `53f1845667a9658a2554350943732c97b142c5a7` |
| `dot-deliveries/2026-12-23-DOT-0393-SEVEN-RESULTS-PUT-RIGHT/OUTPUT_BINDINGS.json` | `2fd24de6b27945ea0b33b54be02f302c5440f571583ab3f9082ca38575d00642` | seven corrected results; your branch `dot/0393-seven-results-put-right` at `d1f34a223209b1221c8305e3dc67dab50c4b7d18` |
| `dot-deliveries/2026-12-23-DOT-0371-A-GALLERY-OF-CHECKERS/OUTPUT_BINDINGS.json` | `767b397361596d4f79b81642a2b06611caddeea248040252ce7e7c7a79de0cc5` | a gallery of checkers; your branch `dot/0371-a-gallery-of-checkers` at `81187ff5725d8dabc773d0f0259aae39ddcff950` |
| `dot-deliveries/2026-12-23-DOT-0375-TEN-EXERCISES-WITH-ANSWERS/OUTPUT_BINDINGS.json` | `b2e12409131bcb0aaf4dbcb3aebaa88af8e0551e47089f249d598cf90cb62a52` | ten exercises; your branch `dot/0375-ten-exercises-with-answers` at `38abe90ff7b94622bed4c586dfca5ab0df9c2635` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. Choose ten to fifteen: only what has been reviewed, with its corrections in. A good shelf goes from very easy to surprising, and shows what the language can do: numbers, trees, rules, a certificate that is easy to check and hard to find. For each one line on why it is there, and for each strong one that you leave out one line on why not.
2. One form for all: the program, one or two inputs, the answer, the price, a page of at most 40 lines. The page says first what an answer means and what it doesn't.
3. One command that runs them all and compares answers and prices; one that runs a single program. Python 3.12, no other library, also on Windows as far as reading can tell.
4. The names of formed values changed this morning. Nothing on the shelf may depend on the old ones.
5. A visitor changes a number in an input: what happens in each of the programs? No answer may mislead.
6. One patch that adds the folder `examples/`, below 1 MB, with nothing private in it, and run in a fresh copy of the repository.

**Give.** Branch `dot/0408-a-shelf-of-programs` from the base, holding only `dot-deliveries/2026-12-23-DOT-0408-A-SHELF-OF-PROGRAMS/`: REPORT.md with the verdict and its limits first, the choice with its reasons, the folder, the patch, the runs, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It opens the folder as a visitor, runs three programs in its head from their pages, and says which page it would rewrite.
