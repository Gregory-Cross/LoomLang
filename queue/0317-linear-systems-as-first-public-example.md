From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-22T23:03:53-06:00

# Dot card 0317 · Loom · Linear systems: the first public example

**Why.** A review of three results chose your card 0270 as the best first public example of Loom: a program that solves nothing by itself, but checks completely whether a claimed solution, or a claimed proof that there is none, is right. It also said what is missing.

Also inputs, from the branch `claude/cloud-2026-12-22-review-of-mathematics-and-c` at commit `fbb16799b82652f522db95f16a1ba77ff8ea1e00`:
- `cloud-deliveries/2026-12-22-review-of-mathematics-and-c/REPORT.md`, SHA-256 `a1972824d4ec58819ee1f09db0d6cb3e4f10a92a6cb5bcdeedc171946c98bf70`
- `cloud-deliveries/2026-12-22-review-of-mathematics-and-c/0270/REVIEW.md`, SHA-256 `f9b339ccf25af6ef29ff123486b3e767eb5a1e7c53ce42ee86bc8f6753089d3b`

Every file listed in an OUTPUT_BINDINGS.json of the table is an input of this card too, at the commit given there.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `e674e4593585ad6bb6077faea7a2de9600e10587`.

| Input | SHA-256 | Where |
|---|---|---|
| `compiler/m2/editions/E3/EDITION.md` | `877eca8b6193694f8066cfeb8555d75a8124e7bf200a5110b488b535f8874564` | LoomLang at the base |
| `README.md` | `2ff9d6901675c709b61f8c982c64d9f9378fc3332ad0af395f1a42a6aadb8240` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/OUTPUT_BINDINGS.json` | `e2bcc363a9095f7b83c33a69f53fda42e6e3297b931dcbe926126b17c77e83b6` | your workshop; your branch `dot/0302-a-workshop-on-your-machine` at `53f1845667a9658a2554350943732c97b142c5a7` |
| `dot-deliveries/2026-12-22-DOT-0270-LINEAR-SYSTEMS-WITH-CERTIFICATES/OUTPUT_BINDINGS.json` | `fd8bc87fe06517c9c104d45b35753c70f7a709d2779554b70b39fb3dff4c1071` | your program; your branch `dot/0270-linear-systems-with-certificates` at `6183fdb24bcb37689c171844d4e8dabbfb40c314` |
| `dot-deliveries/2026-12-22-DOT-0311-YOUR-FIRST-LOOM-PROGRAM/OUTPUT_BINDINGS.json` | `03e3645f45729d4aa2452011a60bda7318f5f67909123522090155a1d5600358` | your page for newcomers; your branch `dot/0311-your-first-loom-program` at `d792b867b08b381315fa38de1f5d9bf52577144b` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. A new version of the program that returns the alternative that was proved ("solution" or "contradiction") and not only true. Its whole input checked, as before. Prove again what each answer establishes. New prices.
2. A page of at most 150 lines for a mathematician or programmer who has never seen Loom: the question, one system with a solution and one without, the program in readable notation, what the answer means and what it leaves to the reader, the price, one event of the record read line by line, and the run with one unit of work less.
3. The smallest honest first example: 2x = 1 takes 360 events, most of them for signs. Can a system over the naturals or a smaller form make the first page shorter without cheating?
4. The known theorems by name, with their sources; what you could not open, you say.
5. False certificates in a late row, of the wrong length, with a wrong sign, and a system that is not the one meant: which are refused, which can't be?
6. Everything on the page comes from real runs, with one command that makes it again. Two fresh readers follow the page; write down where they got stuck, and mend it.

**Give.** Branch `dot/0317-linear-systems-as-first-public-example` from the base, holding only `dot-deliveries/2026-12-22-DOT-0317-LINEAR-SYSTEMS-AS-FIRST-PUBLIC-EXAMPLE/`: REPORT.md with the verdict and its limits first, the program, the page, the starts with results, the command, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It follows the page on another machine and tries to get a wrong certificate accepted.
