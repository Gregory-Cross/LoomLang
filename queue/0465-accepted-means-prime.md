From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-23T13:04:53-06:00

# Dot card 0465 · Loom · Accepted means prime: a proof

**Why.** The program that checks a certificate for a prime is tried on many right and wrong inputs. A mathematician asks: is it proved that an accepted certificate means a prime? Not in a form that a program has checked.

The table lists every file by itself, with its SHA-256. If you need a file that isn't there, name its path and go on with the rest.

**About limits on your own machine.** AGENTS.md asks for run_capped.py and slot.py. Both protect one shared PC and exist only there. On your machine this is what I ask for instead: a memory limit by the system's own means (4 GB is allowed for a run or a build here, and more if your machine has it and the tool needs it: say how much; a stream of output may be as long as it must, hashed and compared while it is written and not stored), a time limit, one build or heavy run at a time. With that you may build and run the evaluator from the public sources, as rules R5 say. If something else stands in the way, leave the run out and say so.

Lean 4 without any library; it may use 8 GB. A large card; deliver it in parts if you like.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `970346088427806ed61e5c1767948a78384a4286`.

| Input | SHA-256 | Where |
|---|---|---|
| `compiler/m2/editions/E3/EDITION.md` | `a4178c5f11eb84a9d0602607fb80227240df61fda1b541b0711d85f5b84c543f` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/OUTPUT_BINDINGS.json` | `e2bcc363a9095f7b83c33a69f53fda42e6e3297b931dcbe926126b17c77e83b6` | your workshop; your branch `dot/0302-a-workshop-on-your-machine` at `53f1845667a9658a2554350943732c97b142c5a7` |
| `dot-deliveries/2026-12-23-DOT-0435-CERTIFICATES-WITH-SEVEN-OPERATIONS/OUTPUT_BINDINGS.json` | `3382ff9b79ee66e0057f1f651ccd7ce66472d8cca356c8fe06f52cfc469025cb` | certificates with the seven operations; your branch `dot/0435-certificates-with-seven-operations` at `68834391e34473910a7ff073ab7bd3d10717d73d` |
| `dot-deliveries/2026-12-23-DOT-0408-A-SHELF-OF-PROGRAMS/OUTPUT_BINDINGS.json` | `af59c531868f5fae92fd68a3ee8f31361c4864c3fcbf1dcb487ef4ddc9fd3402` | the shelf's certificates; your branch `dot/0408-a-shelf-of-programs` at `6d6d66823966e6977f331da903184a3860f40c93` |
| `dot-deliveries/2026-12-23-DOT-0458-HOW-FAR-IN-TEN-MINUTES/OUTPUT_BINDINGS.json` | `88b29fff0b05a850eab2bc1241a7d5c42429ccc0b850107d7bc6567dea1467b5` | how far they run; your branch `dot/0458-how-far-in-ten-minutes` at `76820fe81804228beb5725fd58a888617286efdb` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. The function that the program computes, written in Lean exactly as its definitions stand, one for one: a reader must see that it is the same. Say how a reader checks that.
2. The theorem: if it accepts (n, certificate), then n is prime. All needed number theory from nothing: order of an element, Fermat, the criterion that the program uses, by its usual name.
3. The other direction, honestly: which primes have a certificate that it accepts? If there are primes without one, the smallest.
4. The sharp cases: n = 0, 1, 2, a square of a prime, a Carmichael number, a certificate with a wrong prime inside a right one.
5. A plant: change one comparison in the function so that a composite passes, and show at which line the proof breaks.
6. Then the same for one more of the six programs of the shelf; choose the one where the theorem is worth most and say why.
7. What rests on what; no gaps, no new axioms. One page in plain words for a mathematician.

**Give.** Branch `dot/0465-accepted-means-prime` from the base, holding only `dot-deliveries/2026-12-23-DOT-0465-ACCEPTED-MEANS-PRIME/`: REPORT.md with the verdict and its limits first, the Lean files, the two theorems, the page, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It compares function and program definition by definition and looks for one that differs.
