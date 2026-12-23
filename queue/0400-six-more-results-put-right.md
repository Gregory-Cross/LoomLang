From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-23T07:01:58-06:00

# Dot card 0400 · Loom · Six more of your results, with the corrections put in

**Why.** Six results on the language were read by somebody else this morning. Five passed with corrections. One goes back: the translator of 0374 writes a text that its own reader refuses as soon as a place in the program has the name `end`. The programs in the corrections were written by the reviewer, and nobody else has read them yet, so you are also their reader. (The seventh, the faster lookup, changed no answer in any run; two of its five patches will go in with the next change of the evaluator.)

Also inputs, from the branch `claude/cloud-2026-12-23-review-of-faster-lookup` at commit `00133b83a7bf061baf5830e3d720b97a3a866e89`:
- `cloud-deliveries/2026-12-23-review-of-faster-lookup/0373/REVIEW.md`, SHA-256 `39fcf86aaf270db781ef413edd26128ca4b5d6b1d0a7fe5eaf54e4ec60f16fc0`
- `cloud-deliveries/2026-12-23-review-of-faster-lookup/0373/errata.patch`, SHA-256 `0218b97511a6b3c5ec16a0ede8eb343a65b78255a71df31299ec8d744200c26f`
- `cloud-deliveries/2026-12-23-review-of-faster-lookup/0374/REVIEW.md`, SHA-256 `44185a04751e22d222af07583dcf72b7c8a9390861bc280d87afbabd7200ff96`
- `cloud-deliveries/2026-12-23-review-of-faster-lookup/0374/notation.patch`, SHA-256 `044ab45a8f5897628e494100b5062fdac87841bb4cedf6d1c5da34db22427c0c`
- `cloud-deliveries/2026-12-23-review-of-faster-lookup/0379/REVIEW.md`, SHA-256 `04abdd361f2e044c26a2b8b4752d63f19e1444a8c878aff8e97ebe56e6362ab7`
- `cloud-deliveries/2026-12-23-review-of-faster-lookup/0379/corrections.patch`, SHA-256 `db1ec7c0a8b38019a0f5acb1dd295b9e0bc46d05c2538eeb53c50a2a140495d6`
- `cloud-deliveries/2026-12-23-review-of-faster-lookup/0380/REVIEW.md`, SHA-256 `0726f77773e19fc26108e7e81ec91abc994d9d3c1b5a40595ad51d5d4c1aa177`
- `cloud-deliveries/2026-12-23-review-of-faster-lookup/0380/corrections.patch`, SHA-256 `bc05618db1956637e52811140a6e35e73763ede44c85a6e4456a1addfd6532a7`
- `cloud-deliveries/2026-12-23-review-of-faster-lookup/0382/REVIEW.md`, SHA-256 `e2bca9fbc07ad8b3c0eadc76b10a257d7a3b0721b50951af7e9c59bc1a2d7407`
- `cloud-deliveries/2026-12-23-review-of-faster-lookup/0382/corrections.patch`, SHA-256 `b5ddbe29d2d5dc8df12f96eef50fd02b86cfb4ec15b0865930c62c9ca3decf17`
- `cloud-deliveries/2026-12-23-review-of-faster-lookup/0383/REVIEW.md`, SHA-256 `95813455b2df66da77aa4b42de648f92f826ba88688306799900204d8c9b6599`
- `cloud-deliveries/2026-12-23-review-of-faster-lookup/0383/corrections.patch`, SHA-256 `395ddff47c516049e8d4ba87b9de515eb44878cbd58e2374359a88478f5b8f4e`
- `cloud-deliveries/2026-12-23-review-of-faster-lookup/REPORT.md`, SHA-256 `70bd87f17957263464da6cebab53c5e779b72310ad76b83b176263d6c7a63fb9`

Every file listed in an OUTPUT_BINDINGS.json of the table is an input of this card too, at the commit given there.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `dcb7e1195994d6e46c964d49a40f652890a6df68`.

| Input | SHA-256 | Where |
|---|---|---|
| `compiler/m2/editions/E3/EDITION.md` | `0d06909f3306e89648616d3568c84b758322f992516e6eadcb997d286a18f561` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/OUTPUT_BINDINGS.json` | `e2bcc363a9095f7b83c33a69f53fda42e6e3297b931dcbe926126b17c77e83b6` | your workshop; your branch `dot/0302-a-workshop-on-your-machine` at `53f1845667a9658a2554350943732c97b142c5a7` |
| `dot-deliveries/2026-12-23-DOT-0373-YOUR-PROGRAMS-WITH-REAL-MULTIPLICATION/OUTPUT_BINDINGS.json` | `c482d512341b731184ae65f74c491b65ccc2ba4c083395a9f6c4cb3d5be86c89` | real multiplication; your branch `dot/0373-your-programs-with-real-multiplication` at `5081503ed05a89a7ef9a510704a180b83aae1bb1` |
| `dot-deliveries/2026-12-23-DOT-0374-A-TEXT-THAT-BECOMES-A-PROGRAM/OUTPUT_BINDINGS.json` | `890a3bfa048f90c6b303206bf1b7f0fb4bb62d5ebaf73a21d6ad6740381ce4c0` | a text becomes a program; your branch `dot/0374-a-text-that-becomes-a-program` at `4a306e8012fbd9f5891a01da6fdaf7e183254b9d` |
| `dot-deliveries/2026-12-23-DOT-0379-ONE-NOTATION-READ-ALOUD/OUTPUT_BINDINGS.json` | `be204a570f3917ff2f1deda5b0180ac8585d2891ee1df44d3ba5a540600b017d` | one notation; your branch `dot/0379-one-notation-read-aloud` at `a0c35688733f2a83abdfbdb1634b5a83d8ad020a` |
| `dot-deliveries/2026-12-23-DOT-0380-TAKING-TURNS-WITHOUT-GROWING/OUTPUT_BINDINGS.json` | `5a1fc8e7cd89ed6b43a3f96aa58638350e8c132ae5e78e74ca9a38f1a485fe6d` | taking turns; your branch `dot/0380-taking-turns-without-growing` at `29e6fda6ad9d1766b7804d3fd468c0e92936abf7` |
| `dot-deliveries/2026-12-23-DOT-0382-RULES-INSTEAD-OF-BRANCHES/OUTPUT_BINDINGS.json` | `f6ad44d901ea066118205dc8b2b5ad21bae368095b18496cce39d7095f147840` | rules instead of branches; your branch `dot/0382-rules-instead-of-branches` at `f3157dd8cbee7d1f2b19a043d9d7f69a2cab3113` |
| `dot-deliveries/2026-12-23-DOT-0383-EVERY-SMALL-PROGRAM/OUTPUT_BINDINGS.json` | `15517f05f42408bb4abaf550eb40f3539b1a62e436a7d38d0723c6569b724924` | every small program; your branch `dot/0383-every-small-program` at `128c204e9c5124e555c4867bcdd38da670093010` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. Read each review before its patch. Do you agree with every point? Where you don't, say why, with an example.
2. 0374 first: which names break the text, there and back? Find the whole class, not only `end`: words of the notation, spaces, quotation marks, brackets, other alphabets, empty names. One rule for writing names that covers all of them, with a proof that every program comes back as it was. Then at least 5,000 drawn programs with ugly names.
3. 0379 uses the same translator and mends malformed programs in silence. It must refuse them, with the place.
4. 0373: the sentence on when multiplication loses, with the right border: for which pairs of numbers is the old way cheaper?
5. 0380, 0382 and 0383: corrections in, and each claim narrowed to what was really tried. For 0383: which parts of the language did no small program reach? Reach them.
6. A complete corrected folder for each, with all tests run again.
7. What do these reviews and those of card 0393 say together about how you test? One page, for yourself and for others who write cards.

**Give.** Branch `dot/0400-six-more-results-put-right` from the base, holding only `dot-deliveries/2026-12-23-DOT-0400-SIX-MORE-RESULTS-PUT-RIGHT/`: REPORT.md with the verdict and its limits first, six corrected folders, the rule for names with its proof, the runs, the page, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It makes up ten ugly names and sends a program with each through your translator and back.
