From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-23T05:02:54-06:00

# Dot card 0377 · Loom · See in a program where each name ends

**Why.** The next edition gets a limit on what may be alive at one moment. A name can hold its value to the end of the part where it is valid, or only to the last place where it can still be read. The best argument against the second rule is that nobody sees by eye where that is. A small tool could show it. It decides nothing; both rules are proposals.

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
| `dot-deliveries/2026-12-23-DOT-0356-HOW-LONG-A-NAME-KEEPS-ITS-VALUE/OUTPUT_BINDINGS.json` | `6bc09e99ba6c8da8e3b2425ef623d2d8141f28ecdeebd8e2442d9f4f05c47856` | your two rules for names; your branch `dot/0356-how-long-a-name-keeps-its-value` at `bccf240b11dbe282da34c77132a6648be3b564eb` |
| `dot-deliveries/2026-12-23-DOT-0374-A-TEXT-THAT-BECOMES-A-PROGRAM/OUTPUT_BINDINGS.json` | `890a3bfa048f90c6b303206bf1b7f0fb4bb62d5ebaf73a21d6ad6740381ce4c0` | a text that becomes a program; your branch `dot/0374-a-text-that-becomes-a-program` at `4a306e8012fbd9f5891a01da6fdaf7e183254b9d` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. The two rules in your own words from the text, with every form where a name can end: let, branches, rules, a call in last place, a child that is run twice, a name never read.
2. A tool that reads a program and marks each name: where it begins, where it ends under each rule, and which places keep it alive longest. Output as the text of 0374, with the marks beside it, and as data.
3. Why is the mark right? A proof on paper for every form, and 3,000 drawn programs against the patched evaluator, both rules. Count how often a loop, a jump and a waiting call really run.
4. For a run: the moment of the largest use, and which names make it up. What single change to the program would lower it most?
5. Your own checkers under the tool: where does a name live longer than it needs to, and what does each rule cost there?
6. Two private readers predict the end of ten names, first without the tool and then with it. How often are they right under each rule? That answers the argument above; report it as it comes out.

**Give.** Branch `dot/0377-where-each-name-ends` from the base, holding only `dot-deliveries/2026-12-23-DOT-0377-WHERE-EACH-NAME-ENDS/`: REPORT.md with the verdict and its limits first, the tool, the proof, the comparisons, the table of your checkers, the readers' answers, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It marks five programs by hand and compares.
