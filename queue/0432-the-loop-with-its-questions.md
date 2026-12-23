From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-23T10:24:51-06:00

# Dot card 0432 · Loom · One loop for a value and a row, with its six questions

**Why.** A reader outside your group derived nine programs by hand from your definition of one loop: prices, order and stops agree at 1,688 grants. But six points are left open, and two people could build two different loops from it. They are named in the report below, section 5. The owner decides them; so each must become a small, plain question with its price.

Also inputs, from the branch `claude/cloud-2026-12-23-shelf-viewer-sheet` at commit `d1361ab85f323dba2c456e59282ebf16f7f9cf3a`:
- `cloud-deliveries/2026-12-23-shelf-viewer-sheet/OWNER.md`, SHA-256 `f16c073ef71c740b41c0313751b9123ebb57d4aa3b2b483fecf7484b1a40bf73`
- `cloud-deliveries/2026-12-23-shelf-viewer-sheet/REPORT.md`, SHA-256 `27d7e54927b50df9a097b736eb8846964406f29be8e297f08acb59b7c922f228`
- `cloud-deliveries/2026-12-23-shelf-viewer-sheet/extra/0412.diff`, SHA-256 `5b64855b24e5bfab9f361c36dcd0d93645fdf16144a316965774af9c49790020`
- `cloud-deliveries/2026-12-23-shelf-viewer-sheet/extra/NOTES.md`, SHA-256 `e535d91aac79930044087275e063d0365a1d9d12eb55e4d21e012a6ca4bb5cf4`

**About limits on your own machine.** AGENTS.md asks for run_capped.py and slot.py. Both protect one shared PC and exist only there. On your machine this is what I ask for instead: a memory limit by the system's own means (4 GB is allowed for a run or a build here, and more if your machine has it and the tool needs it: say how much; a stream of output may be as long as it must, hashed and compared while it is written and not stored), a time limit, one build or heavy run at a time. With that you may build and run the evaluator from the public sources, as rules R5 say. If something else stands in the way, leave the run out and say so.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `93fdc265e41a1e910689d3c11165d84f41b45463`.

| Input | SHA-256 | Where |
|---|---|---|
| `compiler/m2/editions/E3/EDITION.md` | `a4178c5f11eb84a9d0602607fb80227240df61fda1b541b0711d85f5b84c543f` | LoomLang at the base |
| `docs/design/DESIGN.md` | `fee84f03000032ef0308749b10e16b89710a7665009dae3f3876ae8db5f2713d` | LoomLang at the base |
| `docs/design/DECISIONS.md` | `b4571ea0cd54a934e0ec00104112514425267ca9fb8a2ba600f33d9127e1b4c7` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/OUTPUT_BINDINGS.json` | `e2bcc363a9095f7b83c33a69f53fda42e6e3297b931dcbe926126b17c77e83b6` | your workshop; your branch `dot/0302-a-workshop-on-your-machine` at `53f1845667a9658a2554350943732c97b142c5a7` |
| `dot-deliveries/2026-12-23-DOT-0412-ONE-LOOP-FOR-BOTH/OUTPUT_BINDINGS.json` | `ef623bd96f9eb0e0a0671fe424e07a72783eebec033f6afedcfae206595c036b` | your definition; your branch `dot/0412-one-loop-for-both` at `6d76ef481a56320364d6ea9bc1131b41a95366a4` |
| `dot-deliveries/2026-12-23-DOT-0406-AN-EVALUATOR-FROM-THE-FINAL-PAGE/OUTPUT_BINDINGS.json` | `45d98dffb256f6245023b917dd9141deead3307dd858cbed3ee2245f13614268` | your evaluator from the page; your branch `dot/0406-an-evaluator-from-the-final-page` at `057fec94773d9f6c6f82760bcc08d57e68497ee0` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. For each of the six: the smallest program in which the possible answers differ, what each answer writes and costs, and what it closes or opens for later editions (an optimizer, a proof about loops, a row that is never built).
2. At least three answers for each, among them the one that nobody has proposed, and 'refuse the case'. Your lean, and the best argument against it.
3. Do the six hang together? Which answers can't go together, and is there one principle from which most of them follow?
4. The definition once with your leans in place, whole, so that no question of a builder is left. Everything that depends on an answer is marked.
5. A second evaluator beside the first, written from that text only; 2,000 drawn programs, all grants up to the full price for small ones.
6. One page for the owner: the questions in words that need no knowledge of the inside, the most important first, 'yes to all' possible.

**Give.** Branch `dot/0432-the-loop-with-its-questions` from the base, holding only `dot-deliveries/2026-12-23-DOT-0432-THE-LOOP-WITH-ITS-QUESTIONS/`: REPORT.md with the verdict and its limits first, the questions with programs, the definition, the comparison, the page for the owner, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It answers the six questions from the owner's page alone and says where a word was unclear.
