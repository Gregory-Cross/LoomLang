From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-23T03:43:15-06:00

# Dot card 0364 · Loom · Our neighbours, on one page for readers

**Why.** Your study of what others have done is careful and too dense for a visitor. Somebody who hears of this project asks at once: isn't that what this or that already does? One honest page should answer.

Also inputs, from the branch `claude/cloud-2026-12-23-review-of-eight-results` at commit `8c5322c7b3feda8a6a6913b07db8fd822c69f1bc`:
- `cloud-deliveries/2026-12-23-review-of-eight-results/0349/0349-corrections.patch`, SHA-256 `ff89b2411600bda04c44ea10e4cc62af4d0cc7c089fa6abcbe018af026bca225`
- `cloud-deliveries/2026-12-23-review-of-eight-results/0349/EXPECTED.md`, SHA-256 `3682e6a8c6d09d64f3e1c2b7eac5fc47fd5d53507efd43f3665b9ca370c0ab13`
- `cloud-deliveries/2026-12-23-review-of-eight-results/0349/RESULTS.md`, SHA-256 `8f83c2d9b0b816a8c69a07b2216f8af9152cf1dea9547143feccbd98aaa97085`
- `cloud-deliveries/2026-12-23-review-of-eight-results/0349/REVIEW.md`, SHA-256 `6ba8a486f5cd0114a83a1ea8480e279393daa359174c0ad194eeced97726bdf7`
- `cloud-deliveries/2026-12-23-review-of-eight-results/REPORT.md`, SHA-256 `c42c5bbd35d3191554ee18052bcf9efe7bde4b18f5380237a1c2470dd0679909`

Every file listed in an OUTPUT_BINDINGS.json of the table is an input of this card too, at the commit given there.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `3208040f034c5e68302cc7f29de4a9c4fd25dd5a`.

| Input | SHA-256 | Where |
|---|---|---|
| `README.md` | `7faa7669fb762871df50e1fb1e6893ce9e42e55a8a439cd590c136568424b67e` | LoomLang at the base |
| `compiler/m2/editions/E3/EDITION.md` | `877eca8b6193694f8066cfeb8555d75a8124e7bf200a5110b488b535f8874564` | LoomLang at the base |
| `dot-deliveries/2026-12-23-DOT-0349-WHAT-OTHERS-HAVE-DONE/OUTPUT_BINDINGS.json` | `aeaa3521cf9372b6ca34f1fccd1b05d36697e2cd7b86b88793377afcdb1823c4` | what others have done; your branch `dot/0349-what-others-have-done` at `a07cd051b2e84e4eec5fa11de9d921e973562f77` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. The corrections of the review put in first.
2. One page, at most 70 lines, for a reader who has programmed but knows none of these fields. For at most seven neighbours: what it does in two sentences, what we have in common, what is different, when a reader should take the neighbour and not us.
3. Never say that something is new or better. Each sentence about somebody else's work rests on a source that you opened, given as a link with the date; what you couldn't open stays out.
4. The five things that we could take over, now as three small proposals: what would change, what would it cost, how would we notice that it was worth it?
5. Give the page to two private readers, one of them a sceptic: which sentence do they not believe, which don't they understand? Change it.

**Give.** Branch `dot/0364-our-neighbours-on-one-page` from the base, holding only `dot-deliveries/2026-12-23-DOT-0364-OUR-NEIGHBOURS-ON-ONE-PAGE/`: REPORT.md with the verdict and its limits first, the page, the sources, the proposals, the readers' remarks, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It opens every source on the page and compares the sentence with it.
