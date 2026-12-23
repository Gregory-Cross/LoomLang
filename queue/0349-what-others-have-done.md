From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-23T02:24:29-06:00

# Dot card 0349 · Loom · Runs with a price and a record: what others have done

**Why.** Before we say anywhere what is special about this project, we must know its neighbours: programs that carry a certificate, records of a run that can be checked, languages with an exact price for each step. An honest comparison also shows us what to take over.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `3240bc189346a71dad3962dae1191fb6033a4ff8`.

| Input | SHA-256 | Where |
|---|---|---|
| `compiler/m2/editions/E3/EDITION.md` | `877eca8b6193694f8066cfeb8555d75a8124e7bf200a5110b488b535f8874564` | LoomLang at the base |
| `README.md` | `7faa7669fb762871df50e1fb1e6893ce9e42e55a8a439cd590c136568424b67e` | LoomLang at the base |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. Search public literature and documentation with general terms only; put no sentence of ours into a search. For each work: what is checked, by whom, what must be trusted, what does a step cost and who defines the cost, is the record exact to the byte?
2. At least these areas: certifying algorithms, proof logs of solvers, proof-carrying code, metered virtual machines, cost semantics and resource analysis, reproducible builds and traces, proof assistants that compute.
3. A table with the source that you opened for each entry. What you couldn't open is marked; no claim from memory.
4. Which of our ideas have been had before, by whom, and how do they differ? Name the closest neighbour for each of: price per event fixed by the edition, refusal as a proper answer, a name for each formed value, two independent evaluators with the same bytes.
5. Never write that something is new. Write what was searched and what was found.
6. The five things that we should take over, with the reason.

**Give.** Branch `dot/0349-what-others-have-done` from the base, holding only `dot-deliveries/2026-12-23-DOT-0349-WHAT-OTHERS-HAVE-DONE/`: REPORT.md with the verdict and its limits first, the table with sources, the comparison, the five things, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It opens ten of the sources and checks what is said about them.
