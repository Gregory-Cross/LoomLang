# The freeze of edition 4

Edition 4 is frozen since 2026-12-24 19:30 -0600, with the bytes of commit `e2c7b8b8788e181c22b5c64bac4867cfd2c03094`.

*Freeze*: from now on these bytes are the edition. *Git name*: the name that Git gives to the bytes of a file or folder. The SHA-256 of a folder is that of its list: for each file, in the order of the paths, its SHA-256, two spaces, its path in the folder and LF.

## What is frozen

| What | Path | SHA-256 | Git name | On main |
|---|---|---|---|---|
| page | `compiler/m2/editions/E4/EDITION.md` | `f7514f6f3b91c88a05c4272e160fa9e4676fe785ad1bd18631bfe9a24766274d` | `db21a98c4d5208a5d071e652609359da8e100d17` | stays |
| members of the records | `compiler/m2/editions/E4/MEMBERS.md` | `2c9dc07434fed3eef837f999719e2cc0a856a87ee6a36f8d074f9cba4a61f41c` | `42d2f78cd0f2077d491c5a0554dff893b123740e` | stays |
| steps of a division | `compiler/m2/editions/E4/DIVISION-PRICE.md` | `b037d68cc28232921b4eff1937ea87c1c7099efb8ccab8e71981be33b8570e46` | `6a4623d27b4b7d973ebef3ad47e840706e4555da` | stays |
| descriptor | `compiler/m2/editions/E4/descriptor.json` | `f710a34be9c0699142fc6ef76c5bbe5489d4e0761cda597ba5ef549be6b6fc59` | `59448212a0c24afb0bf9540447f2d0b8957d1bc4` | stays |
| digest of the descriptor, for the tools | `compiler/m2/editions/E4/checks.json` | `c350124aac464d1b6e79d8e7b21ab585c3f330826fde8ec68bda5c3dcb4f654f` | `8cb1aabd6f3b1320ec317156f54a32754c1038b6` | stays |
| test set with its runner | `compiler/m2/editions/E4/tests` | `a2f170585f0d93fc9e4875fd8e8916111aa6133dab09cfd12c173514743a254b` | `155f2abd112093da05b58b89b1af51bbba02e35d` | stays |
| evaluator's sources | `reference/ocaml/src` | `dfbff51c65fb47a33b616f902954b9539c65a8483f620fe55e9572cc7f1d2133` | `69f7669eff35ded6fcc4e37736fccef2441f197a` | goes on |
| evaluator's build and suites | `reference/ocaml/run.py` | `56fb46c9aa5292b8c6e4c10a9b66a1625f58af60569d0233fb18b851f6e9c6bb` | `a938b681fef44937c58106c9082a98166df8ad99` | goes on |
| evaluator, regular image | `regular/evaluator.exe` | `be310fa7e4a5754533e0f9f2072e23e6ff34a9554095c838a86a39287f95a255` | `af5bdf8fd782ccc0b0e4ac7ae80bc56b6bfb0253` | not in Git |
| evaluator, probe image | `probe/evaluator.exe` | `5997740913320a1214af92e01c15669ad84a539fc2d897e259224a684a30f4e0` | `1d59435d507942b6355edcfe7bcbfe726eb6bc65` | not in Git |

- **Edition 3 is part of it.** The page is read together with edition 3's page and descriptor, which are frozen in `compiler/m2/editions/E3/FREEZE.md`, and with the bytes of `reference/ocaml/PROGRAM-INPUT.md` that were frozen there. `git cat-file blob c1f40aeb40467b6e77f950908966bce31647fa67` prints them.
- **Test set:** 895 documents. Edition 3's set belongs to it for the 25 inherited rows.
- **Not part of it:** WORDS.md, which explains and states no rule; the Lean text in `reference/lean/E4`, which overrules nothing; and the pages in `docs/spec/evaluator` that the page names as the origin of a rule. They hold for a4-pair in nothing.

## What it means from now on

- **stays:** no byte of these changes on main. Another meaning or price is a new edition. Any other change, also a note, needs the owner's yes and a new record of the freeze, in a new file. This file never changes.
- **goes on:** later editions change these files. For edition 4 the bytes of the commit above count, and every later evaluator must still pass the test sets of editions 3 and 4.
- A program of edition 4 keeps its answer, price and record. If the page and the evaluator differ somewhere, stop and report it. Neither silently wins.
- Editions 1 to 3 are as before. No start of theirs changes.

## What it doesn't claim

- That compiled programs are correct or safe in memory. The compiled side of the seven operations isn't part of this freeze. Nor is it promised that a compiled program hands over a call in last place, or how deep its stack goes: the page only allows it.
- That a build forms numbers of every length. The evaluator's limit of 8,000,000 digits is its own and no rule.
- That the test set shows everything. What it can't show stands in its README.
- That a price measures time, that every program was tested, or that Loom is fully accepted.

## What it rests on

The owner's answers `owner-record-2026-12-24-freeze-of-edition-4.json` (SHA-256 `6a3ada2fb0a8b6b990a63a7959750630aed0a92c6cb2ede14e2f9c477a50a2e6`), `owner-record-2026-12-23-five-choices-of-edition-4.json` (SHA-256 `5654bc34e79ca06543045b0add560a2f2dab381f660ed9931f5afdf6d66296f3`), `owner-record-2026-12-23-judging-rules-and-eight-cloud-sessions.json` (SHA-256 `09ec3f6b213dc13868d9c5ba8ee45233e2909224164d62556dc77206b30b5cff`), `owner-record-2026-12-23-both-price-changes-and-pages.json` (SHA-256 `498cec4b787b4391bbfa2b355224e315404d9266c49e87a78eb43e4b2bce520e`), `owner-record-2026-12-23-refused-review-and-last-place-in-edition-4.json` (SHA-256 `8aaa663459a5707c3ce3c1894338ca2fa5e36879928c5ebafc8717bdc538ad26`), `owner-record-2026-12-23-what-a-run-record-is.json` (SHA-256 `fa4fc1075fe131bdb7871ea8b83715634dc8e2e74bb1de8512e18ae41f7d3895`), `owner-record-2026-12-23-four-judging-points-and-shift-of-zero.json` (SHA-256 `ebaa4c80df370860878c767917177126e35769e98c480aa59ad034c37925b209`), `owner-record-2026-12-23-shelf-proofs-faster-evaluator-and-member-l.json` (SHA-256 `118fc80c6b1ae06a2e1e99eefd7bfda9bc37f81f60eb46f98c3c17a030343807`), `owner-record-2026-12-24-five-yes-proofs-edition-4-exits-and-checker.json` (SHA-256 `4100540fe40eb6cce7d0a5d1917cd3dd0566394a208333c4b20a0e140920014a`), `owner-record-2026-12-24-page-words-of-edition-4.json` (SHA-256 `d79768cb6dc7adf452d65c52d56fcd3ec0a84412913e13eb1e0c8283f6d76461`), `owner-record-2026-12-24-two-half-sentences-and-memory-limit-to-edition-5.json` (SHA-256 `d01e1ae0732b0c8c6ef8fa17e5e3029c06e7ac6ea188946244b5ce99f58438f7`). They cover six things.

1. The freeze itself.
2. The five decisions of 2026-12-23 on the operations: the steps of `and`, `or`, `xor`; the order quotient, remainder, tuple; a division without room; the range of a refused division; the steps of a short division.
3. The five rules of 2026-12-23 on how a run is judged (E4-e to E4-h): a program that crashes without a word has given no answer; what it wrote before it broke off must be the beginning of the right record; a compiled program at its limit on open calls has given no answer; a refusal must say that it is one, else the run doesn't count; where an older page disagrees with edition 4, edition 4 holds.
4. The prices of 2026-12-23: a long division is priced by one sweep a round, and neither a product nor a division computes a digit twice. This takes the place of the count that was decided on 2026-12-22.
5. The calls in last place, 2026-12-23: a compiled program may hand over a call of another definition; no promise about the stack; edition 3 stays as it is.
6. What the page and MEMBERS say beyond these five rules, each accepted by the owner: a program without room for a line or a result may say so in the record and has given no answer (E4-e); a whole right record with an exit other than 0 has given no answer (E4-f); so has every run with an exit other than 0 and 2, also where a refusal is due (E4-f); a compiled program at its limit on open calls takes neither exit 0 nor exit 2 (E4-e); a refusal of a document that the page admits is a difference (E4-f); a build that lacks an operation takes neither exit 0 nor exit 2 (E4-g); the order in which a limit on open calls, an ordered stop and a refusal come at one event, and what a run shows that is stopped after its last Commit (E4-e). And the price row of zero shifted left, `shl.zero` (E4-b). And that the record of a division doesn't write down the smaller of its two widths, `L`. That the lines of a record don't say which program or input they belong to, so the start document is kept with them (E4-e). And that a compiled program that stops itself at a call writes nothing about rules that it never tried (MEMBERS). The form in which a program says that it refuses, a line on standard error that begins with `refused:` or one of three older words, stands in E4-e and rests on the fourth rule of point 3.

**Thanks** to nnevess, who wrote an evaluator of edition 3 from the pages alone and found places in them that can be read in two ways. Edition 4 settles those of edition 3.

**No script can see who typed the owner's words.** What `compiler/m2/editions/E3/FREEZE.md` says about this holds here too, but no step below checks the records.

## How one person checks it

In the root folder of a whole copy of the repository where `git status --porcelain` prints nothing. The lines are for Windows PowerShell 5.1. `$IMAGES` is the folder with `regular` and `probe`, with slashes and without spaces. The images are Windows programs and aren't in Git: `reference/ocaml/README.md` says how they are built. Without them steps 1 to 4 still work. On Linux write `python3` for `py -3` and `sha256sum` for `Get-FileHash`.

1. `git rev-parse e2c7b8b8788e181c22b5c64bac4867cfd2c03094:compiler/m2/editions/E4/EDITION.md e2c7b8b8788e181c22b5c64bac4867cfd2c03094:compiler/m2/editions/E4/tests` prints the two Git names of the table.
2. `git diff --exit-code e2c7b8b8788e181c22b5c64bac4867cfd2c03094 HEAD -- compiler/m2/editions/E4/EDITION.md compiler/m2/editions/E4/MEMBERS.md compiler/m2/editions/E4/DIVISION-PRICE.md compiler/m2/editions/E4/descriptor.json compiler/m2/editions/E4/checks.json compiler/m2/editions/E4/tests` prints nothing.
3. `Get-FileHash compiler/m2/editions/E4/MEMBERS.md, compiler/m2/editions/E4/DIVISION-PRICE.md, compiler/m2/editions/E4/descriptor.json, compiler/m2/editions/E3/EDITION.md | ForEach-Object Hash` prints the four digests that the page names, in capitals, and the digest in `compiler/m2/editions/E4/checks.json` is the third.
4. `py -3 -B compiler/m2/editions/E4/tests/run.py --check` prints `whole: 895 documents, 509 in the small set`.
5. `py -3 -B compiler/m2/editions/E4/tests/run.py --set large --cmd "$IMAGES/regular/evaluator.exe {key} {observer} program-stdin {bytes}"` ends with `Every run is a match`. So does the same with `probe` for `regular`, and each of the two with `--renamed` after `large`.
6. Step 7 of `compiler/m2/editions/E3/FREEZE.md`: its steps 4 and 5 with these two images and the two SHA-256 of the table above. After each later change of the evaluator: steps 5 and 6 with its images. If an end differs, that evaluator doesn't go in.
