From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-23T05:03:03-06:00

# Dot card 0380 · Loom · Two definitions that call each other: need the memory grow?

**Why.** A definition that calls itself in last place runs in the same room again. Two definitions that call each other in last place take new room with each turn: even and odd up to 100 need several times as much. The draft of the limit keeps it so and says it openly, because freeing such calls needs a proof about the rooms of a compiled program that nobody has. This card is about that proof.

Also inputs, from the branch `claude/cloud-2026-12-23-live-memory-both-rules` at commit `db0e6a830c293726d868bed0c76145c72722916e`:
- `cloud-deliveries/2026-12-23-live-memory-both-rules/OWNER.md`, SHA-256 `760c83420a4efdb0827e3eda3e512b0a280dda40346e37dc20b99143a0832d27`
- `cloud-deliveries/2026-12-23-live-memory-both-rules/REPORT.md`, SHA-256 `072db8f5a01564e7cc9ef6860843dae5a84970a5c51959bbd58b663ed43e5439`
- `cloud-deliveries/2026-12-23-live-memory-both-rules/RUNTIME.md`, SHA-256 `16114e97ff447fe5804d3d94e74f572c29037c653060b915f9c6e64f14b048b3`
- `cloud-deliveries/2026-12-23-live-memory-both-rules/VERDICTS.md`, SHA-256 `74215d4717676f33cf9af1b31320567719702eda5a5f756d676e3c902485dc20`
- `cloud-deliveries/2026-12-23-live-memory-both-rules/patches/1-evaluator-scope.patch`, SHA-256 `774695633efd6fc51dab87165b118399d02931f7245979625beac1caca8d01fe`
- `cloud-deliveries/2026-12-23-live-memory-both-rules/patches/2-pins-scope.patch`, SHA-256 `19069cbfd4545eda9c04a08d0ffcb7fccd7b2389d7f40ae8ee10733486ca2e80`
- `cloud-deliveries/2026-12-23-live-memory-both-rules/patches/3-evaluator-last-read.patch`, SHA-256 `4421b1b4fd430b3494c0adcad5977db828eaaae3b1df48dbff53d78f1b18dec1`
- `cloud-deliveries/2026-12-23-live-memory-both-rules/patches/4-pins-last-read.patch`, SHA-256 `cfd81cd0d8af42a1754dff99dc716e169e88932bf63f87e7f50a6700b0335234`
- `cloud-deliveries/2026-12-23-live-memory-both-rules/patches/text-last-read.patch`, SHA-256 `e0df1104dce821dd94f648e7106542a61a9269fd2559f98ab46d316be64f2114`
- `cloud-deliveries/2026-12-23-live-memory-both-rules/text/EDITION.md`, SHA-256 `02ab83f9ddbe187f006c9de6022ce497d435fe66b11e247b9aeda9064f2e6397`
- `cloud-deliveries/2026-12-23-live-memory-both-rules/text/PROOFS.md`, SHA-256 `118851e6c9b5bdf6c6915312af689d05e0499d7b1018a30214aa27e7eb0edf2a`

Every file listed in an OUTPUT_BINDINGS.json of the table is an input of this card too, at the commit given there.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `49c09ddd647938657351d35596f18ebc79bb8036`.

| Input | SHA-256 | Where |
|---|---|---|
| `compiler/m2/editions/E3/EDITION.md` | `877eca8b6193694f8066cfeb8555d75a8124e7bf200a5110b488b535f8874564` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/OUTPUT_BINDINGS.json` | `e2bcc363a9095f7b83c33a69f53fda42e6e3297b931dcbe926126b17c77e83b6` | your workshop; your branch `dot/0302-a-workshop-on-your-machine` at `53f1845667a9658a2554350943732c97b142c5a7` |
| `dot-deliveries/2026-12-23-DOT-0357-TWO-DEFINITIONS-THAT-TAKE-TURNS/OUTPUT_BINDINGS.json` | `bf3b320961cf4d02e31770f5017e435cb541cc61970525c502f99a07a3a2f220` | your two definitions in turns; your branch `dot/0357-two-definitions-that-take-turns` at `f8567324f08f77fa7f7e2c954dd19ea6dcda555c` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. State exactly what "in last place" means, for branches, lets, rules and arguments. Which calls between different definitions are in last place? Can that be read from the text alone?
2. A rule that frees the caller's room at such a call. What must be moved, in which order, so that no argument is overwritten before it is read? Rooms of different size are the hard part.
3. Prove: the same answers, the same prices, the same order of steps, and never more alive than under the draft. Every form of the edition.
4. Give the bound for a group of definitions that call each other: one room for the whole group, or one for each? Compare both with numbers.
5. A model of your own with explicit rooms, against the patched evaluator: 3,000 drawn programs, with cycles of two, three and four definitions really running. Count them.
6. What would a record lose? A reader of the record can see today who called whom.
7. Where does the rule fail or cost more than it brings? Look for the smallest example before you write that there is none.

**Give.** Branch `dot/0380-taking-turns-without-growing` from the base, holding only `dot-deliveries/2026-12-23-DOT-0380-TAKING-TURNS-WITHOUT-GROWING/`: REPORT.md with the verdict and its limits first, the definitions, the proofs, the model, the comparisons, the counterexamples, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It moves the arguments of one awkward call by hand and tries to break the order of moves.
