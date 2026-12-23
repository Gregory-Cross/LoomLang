From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-23T02:48:19-06:00

# Dot card 0355 · Loom · A newcomer walks in again, with everything at hand

**Why.** In your first walk all three readers stopped before they had run anything. Since then you have written the missing pages: how to build on Linux, what the messages mean, the edition on one page. Do they really carry somebody from the first page to a program of their own?

Every file listed in an OUTPUT_BINDINGS.json of the table is an input of this card too, at the commit given there.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `3240bc189346a71dad3962dae1191fb6033a4ff8`.

| Input | SHA-256 | Where |
|---|---|---|
| `README.md` | `7faa7669fb762871df50e1fb1e6893ce9e42e55a8a439cd590c136568424b67e` | LoomLang at the base |
| `AGENTS.md` | `e2985af63b2e2055e488d3be759a2cb704e6270002bc79f541841a0dc4e7549b` | LoomLang at the base |
| `reference/ocaml/README.md` | `628d2e37af6b13911c7bce1abf7887e6c05702fcf55c709c63d50da14db54764` | LoomLang at the base |
| `reference/ocaml/PROGRAM-INPUT.md` | `ae9d5b00ad76f139cf2ae1a28123f1632970e90a87126241be5600ee95826167` | LoomLang at the base |
| `compiler/m2/editions/E3/EDITION.md` | `877eca8b6193694f8066cfeb8555d75a8124e7bf200a5110b488b535f8874564` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/OUTPUT_BINDINGS.json` | `e2bcc363a9095f7b83c33a69f53fda42e6e3297b931dcbe926126b17c77e83b6` | your workshop; your branch `dot/0302-a-workshop-on-your-machine` at `53f1845667a9658a2554350943732c97b142c5a7` |
| `dot-deliveries/2026-12-23-DOT-0343-A-NEWCOMER-WALKS-IN/OUTPUT_BINDINGS.json` | `720ee2573856597c149b15de457848bcae69c75bae91baf42a0510b16ae9aca0` | the first walk; your branch `dot/0343-a-newcomer-walks-in` at `731fbe8e26acbf997939d2e2d7327d839c6a3b4b` |
| `dot-deliveries/2026-12-23-DOT-0345-RUNNING-IT-ON-LINUX-IN-TEN-MINUTES/OUTPUT_BINDINGS.json` | `cf5c9457193ce567799b9e7ded21df745e0806fabf5af65fa373f774ff98487b` | the evaluator on Linux in ten minutes; your branch `dot/0345-running-it-on-linux-in-ten-minutes` at `da06fb977aedcc9814370a958e781bb1f1e6d6c8` |
| `dot-deliveries/2026-12-23-DOT-0350-WHAT-THE-MESSAGES-SAY/OUTPUT_BINDINGS.json` | `8891b4b3831b31284e5109e49249350a136c1cc14737b571eb3e7afc8954cfb8` | what the messages say; your branch `dot/0350-what-the-messages-say` at `7fe3d4286746255a29b85961711f71f3dc18584e` |
| `dot-deliveries/2026-12-23-DOT-0351-EDITION-3-ON-ONE-PAGE/OUTPUT_BINDINGS.json` | `5a0d5265abb73d57b8725283b2066ff8ae029a1e94a0456f5d14ec8778afecc2` | edition 3 on one page; your branch `dot/0351-edition-3-on-one-page` at `8f73733d528968e89f34a37862e66cdf33442ecf` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. Three private readers who know nothing of the earlier work: a programmer, a mathematician, a sceptic who wants to know what is proved. Each gets the README of the repository as your patch of the first walk proposes it, and the new pages as links from it, nothing else.
2. Each has a goal set before the start: run the first example; change it; write a small program of their own and say its price before running it; bring about a refusal on purpose; say in three sentences what is proved and what isn't.
3. Write down where each stops, what they guess wrongly, which page they open next and how long each stage takes. Don't help. After a stop, give the smallest hint, write it down and go on.
4. Correct the pages, then walk once more with three fresh readers. Did the same stops go away? Which are new?
5. One patch for the README and the final pages, each as short as it can be. What on the README can go?
6. A list: what stops a newcomer that no page can cure, but only a change of the program?

**Give.** Branch `dot/0355-a-newcomer-walks-in-again` from the base, holding only `dot-deliveries/2026-12-23-DOT-0355-A-NEWCOMER-WALKS-IN-AGAIN/`: REPORT.md with the verdict and its limits first, the two walks as they happened, the patch, the pages, the list, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It walks once itself, before it reads your findings.
