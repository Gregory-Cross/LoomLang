# Review of the pages for visitors

**Verdict: PASS WITH NITS.** Reviewed: `newcomers.patch`, SHA-256 `4eb4c0a25c3c59af85764c5bb1aae317e18b702ec10348ff96e0d21ce3c4ee0b`, of dafa665b, on 3208040f.

**For the owner: yes, you can publish now, if `corrections.patch` goes in together with `newcomers.patch`.** Without it, three sentences are untrue and one helper prints an empty message.

## What was wrong (SOURCE: each was run; details in SENTENCES.md)

1. **Front page:** "The run stops when its allowance is used up." A run that uses up exactly its allowance finishes. It stops when the next price isn't covered.
2. **Run it:** a refused run doesn't replace the record. It does, if it is "Refused before the run".
3. **Sheet:** none instead of an answer "costs less". A `get` outside the tuple costs exactly as much as one inside.
4. **The Linux helper:** a loop that never ends, granted 20,000 work or more, ended with `Refused:` and no reason. The page then tells the reader that the file breaks a rule. The page itself advises to raise the grant, so beginners will meet this.
5. **Missing on the sheet:** the entry can't be a definition by rules.
6. **Sounds larger than it is:** "an independent review". The reviewer was another AI agent of the team, and the cold reader could only guess it. "The program that decides what Loom means" leaves out the edition's rules.
7. **Missing on the front page:** that edition 3 has no multiplication, fractions or text. That is where a visitor decides whether it is of use.
8. **Small:** the helpers refused numbers of more than 4,300 digits, with a message about something else, though numbers may have "any size".

## Following the pages

A new Ubuntu 24.04, made for this and holding nothing but the base system: the four packages, the build, the first run, all 13 sets (904 runs), the certificate and the changed record gave what the page prints. My copy was the repository with the patch applied; the literal `git clone` from GitHub can't have the pages yet, so with them it is NOT RUN. In Chromium, from disk: examples 2 and 3 and the three example files. My script made 1,078 checks, all as expected; with a planted fault it fails (`checks/`). Links: 120 on the ten pages concerned, none broken.

NOT RUN: Windows, macOS, Firefox, Safari, Debian.

## The two readers (AI sessions, goals set before; READERS-GOALS.md)

| | Programmer | Has only heard of it |
|---|---|---|
| Goals | all met. Own programs with choice, loop, rules and certificate; every price said beforehand was right | all met |
| Stopped at | own loop refused: site named like a parameter. The page repaired it | `compiler/m2/OPEN-ITEM.md`, "internal bookkeeping", after one screen |
| Believes | "a metered toy evaluator with very careful logging"; nothing proved; a record alone proves little | an honest experiment, nothing to rely on; probably nobody else uses it; the compiler still differs |
| True? | yes, except that "each step has a price" was believed as written | yes. That the reviewer was an AI had to be guessed |
| Missed | a readable syntax, values in the record table, a reason to care | one example that shows why the *record* is worth having |

Both miss the same thing. The certificate example shows that a claim can be checked, which a spreadsheet can do too. It doesn't show what the priced record adds. No sentence can repair that today, because the program that checks a record against its start isn't there. PROPOSED: when it is, make it the first example.

**No real newcomer has tried the pages.** That stays open.

## What the old front page had

| Lost | Who misses it | Done |
|---|---|---|
| A compiled program must agree with the evaluator, and may stop earlier only for a declared resource | anyone who wants to know what the compiler promises | put back, one sentence |
| Link to the previous version from its history, and its dates | readers of the history | put back in "How Loom was built" |
| What `AGENTS.md` and the dot folders are | anyone who sees them in the file list | put back, one line |
| "Exact reference semantics come first, the plain compiler second, and the optimizer last"; "a fit need not be cheaper to be worth finding" | few; both are in DESIGN.md §0.3 or AGENTS.md | left out |
| Front page on gauge and loss; How we specify | few; still linked from the guided tour, the ideas and the specification | left out |
| Invented code sample; the Windows build; rows for M1, A-1a, A-1b | nobody new; each stands on its own page | rightly gone |

**The four older pages.** All changes are true; I built the evaluator on Linux and it gives the recorded output. One old slip beside them, not from this patch: DESIGN-EXPLAINED.md §13.2 says that the suite table lists "all twelve suites". It lists 13.

## The three sentences

1. *"Each step of a run has a price."* Better, and in the patch: "A run pays a fixed price for each operation; only choosing between branches and naming a value are free. It stops when its allowance doesn't cover the next price, and it leaves a record of what was done and what it cost."
2. *"What was added since has only its authors' tests and a comparison with the playground."* "Only" claims to know that nothing else exists. Better, and in the patch: "An early version was reviewed by other AI agents of the team. That review doesn't cover what was added since, which has its authors' tests and agrees with the playground on the runs that were compared."
3. *"…tested, not proved; the tests are in other branches of this repository."* Cut to "The program has been tested, not proved." It stays true whatever happens to the branches. I tested it too: 60 systems, all judged rightly.

## The patch for the names

`after-names.patch` still applies after `corrections.patch`. The box "About to change" is the only place that waits. I haven't seen the owner's record of that decision.
