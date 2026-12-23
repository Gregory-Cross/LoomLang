From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-23T01:44:25-06:00

# Dot card 0343 · Loom · A newcomer walks into the repository

**Why.** The repository is public, and people come to it from a link. Nobody of us can see it any more as they do. We want to know where they stop.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `cb15f11581c51b7ef87a05d9788ffefd95e1704a`.

| Input | SHA-256 | Where |
|---|---|---|
| `README.md` | `7faa7669fb762871df50e1fb1e6893ce9e42e55a8a439cd590c136568424b67e` | LoomLang at the base |
| `reference/ocaml/README.md` | `628d2e37af6b13911c7bce1abf7887e6c05702fcf55c709c63d50da14db54764` | LoomLang at the base |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. Take a fresh clone and a clean machine. Start at README.md, as somebody who can program and has ten minutes. Write down, in order, each thing that you open, what you expect and what you find. Don't use what you know from earlier cards; give the walk to private readers who know nothing.
2. Three such readers: a mathematician who wants to see one result, a programmer who wants to run something, a person who asks "why not Lean or Python?". For each: when did they know what this is, when did they first run something, where did they give up?
3. Every command in the two README files, run as it stands. What fails, and with which message?
4. Every link and every named file: does it exist, and does it say what the text promises?
5. Words that are used before they are explained, with the place.
6. The ten changes with the greatest effect, as a patch, the smallest first. No praise, no promise that the project can't keep. What should be cut?

**Give.** Branch `dot/0343-a-newcomer-walks-in` from the base, holding only `dot-deliveries/2026-12-23-DOT-0343-A-NEWCOMER-WALKS-IN/`: REPORT.md with the verdict and its limits first, the three walks, the list of what failed, the patch, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It walks once itself, with the patch in, and says where it stopped.
