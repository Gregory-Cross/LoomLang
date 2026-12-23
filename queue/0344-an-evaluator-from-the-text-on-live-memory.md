From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-23T02:03:14-06:00

# Dot card 0344 · Loom · An evaluator from a new text: the limit on live memory

**Why.** The edition after edition 3 gets a third limit: how much may be alive at one moment. A text for it exists, and its corrected form has had no fresh reader. If a program written from the text alone agrees with the reference, the text says enough.

Also inputs, public branch `claude/cloud-2026-12-23-limit-on-live-memory` at commit `9c00687243c488e8f996f56f21b7dde300a44c1e`:
- `cloud-deliveries/2026-12-23-limit-on-live-memory/text/EDITION.md` SHA-256 `1627c140305227668b05d5e31a4f4d70dedbd27a368aa13d243269c0b37f7e4b`

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `3240bc189346a71dad3962dae1191fb6033a4ff8`.

| Input | SHA-256 | Where |
|---|---|---|

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. Read only this text, nothing else of the project and no other file of that branch. Write down each place that can be read in two ways, before you write any code, with the reading that you choose.
2. An evaluator in Python from the text: starts in, record of the events out, with the amount alive at each formation and at each call. At most what the text demands.
3. Thirty small starts of your own with the expected numbers worked out by hand first: each kind of event, a jump, a call that waits, equal values, a refusal by each limit and by two at once, a stop.
4. Three programs where the largest amount alive is much smaller than all that is ever formed, and one where it isn't. Is the number what a programmer would expect?
5. Try to break the text: a program that keeps much and pays nothing, a number that depends on the order of evaluation where the text doesn't fix it, a limit that a larger limit would not pass.
6. The ten sentences that you would change, with your wording.

**Give.** Branch `dot/0344-an-evaluator-from-the-text-on-live-memory` from the base, holding only `dot-deliveries/2026-12-23-DOT-0344-AN-EVALUATOR-FROM-THE-TEXT-ON-LIVE-MEMORY/`: REPORT.md with the verdict and its limits first, the list of doubts, the evaluator, the starts, the sentences, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It runs your thirty starts on the patched reference evaluator, which you haven't seen.
