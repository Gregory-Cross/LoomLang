# How Loom was built

Loom was built by one person directing a team of AI agents. No human wrote the code or the specification. This page describes how that team worked, what it produced, what worked well and what did not. It is written for anyone thinking of running a similar project.

The folder `playground/` is an exception. It came later, as an outside contribution by SpysyWeeb on GitHub, and this page does not describe how it was made.

Another outside contribution, by nnevess on GitHub, is an evaluator of edition 3 written with Claude Code from the pages alone, in `contrib/evaluator-rust/`. On the way nnevess found places in the pages that can be read in two ways, and edition 4 settles them. Thank you.

## The numbers

Counted from the work folders on 2026-12-12:

- **Period:** the latest iteration took about ten weeks. The team's sealed work folders run from 2026-09-27 to 2026-12-04. During that time, the owner judged the previous design a sunk cost and restarted from a clean slate, and this repository begins on 2026-11-11. The iterations before this one took about a year. The last of them, a Rust compiler from July to November 2026, is at [Gregory-Cross/LoomLang-previous](https://github.com/Gregory-Cross/LoomLang-previous). It already used AI agents: about 300 of its 759 commits are authored by Claude sessions. The heavy review process described below grew up during that version.
- **Sealed deliveries:** 8,460 work folders. Each holds one agent's finished task, with a hand-off note and SHA-256 bindings of every input and output. 5,559 came from OpenAI Codex agents and 2,745 from Claude sessions. 1,535 date from the clean-slate period.
- **Owner decisions:** 485 recorded decisions. Each is bound to the exact line the owner typed, by hash.
- **Coordinator decisions:** 149 written decisions by the coordinating agent. These were made under standing leave from the owner, who could override any of them.
- **Repository:** 125 commits, about 384 files.

## Before this version

The last iteration before this one, written in Rust from July to November 2026, is published at [Gregory-Cross/LoomLang-previous](https://github.com/Gregory-Cross/LoomLang-previous). It tried to build a compiler in a mathematical way:
- programs were assembled from a few standard building blocks, such as "do this, then that", "pair these" and "choose one of these" (a *categorical* intermediate form);
- what a value means was kept separate from how it is laid out in memory;
- each compiler stage could only be built from the fully checked output of the stage before;
- ownership of memory was tracked explicitly.

A research side, LoomLab, looked for structure in hard problems such as the travelling-salesman problem.

That version grew to over half a million lines of Rust and more than 4,000 test functions. It generated native x86-64 code in tests, but it never became a complete compiler from source text to native program. Its own guide says the main pipeline stopped before native code, and it relied on just-in-time compilation alone. A review by a separate AI session in early November 2026 found its central idea only thinly present in the code, and much of the effort going off the main path.

The owner restarted for three reasons:
- the project was not close to a working compiler to show, let alone a polished one;
- the JIT-only design was a dead end;
- the owner is not a language-design expert, and judged that the newest AI models could guide many of its design choices better.

The project then restarted from a clean slate, with a written design and specification first, and a small reference evaluator that every compiled run must match. No old code is copied wholesale: old work comes over only where the new design cites it.

## The team

**The owner** (one person) set the goals and made the design and policy calls. The owner's main job was choosing between costed options that the agents wrote up.

**Claude A, the coordinator** (a long-running Claude Code session), turned goals into task cards. It routed each card to the agent that fitted it, checked what came back, recorded decisions and made the Git commits. Its working notes survived context compaction because it kept them in a notes file.

**Codex lanes** (OpenAI Codex CLI, GPT-6 models) were named by role. Each had a fixed model and effort level:

| Lane | Role |
|---|---|
| A | design and decision briefs; draft patches |
| B | accounting and data checks |
| C | independent source review |
| D | conformance, specification text, research synthesis |
| E | packaging and grunt work; second repository writer |
| F | outside patches, measurement |
| M | review of native-code work |
| Y | the repository writer: applies reviewed patches, builds, prepares commits |

There were more lanes for shorter periods. Over thirty lane labels appear in the folders.

**Other Claude sessions** had named roles: Arch (design text), Rev (review), Spec (specification), Math (mathematics), Curator (the team knowledge base), and others. They ran only when a task needed them.

## How work moved

1. **Cards.** The coordinator wrote each task as a Markdown card. A card names its exact inputs, each with a SHA-256 hash, plus the output folder, the allowed actions and the points at which to stop. A small relay script (`relay.py`) started a Codex agent on the card in the background, with a fixed model and a time limit.
2. **Sealed deliveries.** Each agent wrote its results into a fresh dated folder. The folder held a `HANDOFF.md` and `INPUT_BINDINGS.json`, and `OUTPUT_BINDINGS.json` was written last as a seal. A delivered folder was never edited. A correction became a new `-R1` folder.
3. **Independent review.** Any patch went to a different agent for review before the writer applied it. Reviewers had to use their own checks and never run the author's scripts. Measurements were made by a lane that had not written the code.
4. **One writer.** Only one agent (later two) could write to the repository. It could not touch `.git`, so it sealed a commit manifest listing exact files and hashes. The coordinator committed with a fixed script that checked every file against that manifest.
5. **Owner records.** A decision counted only once it was a record holding the owner's exact chat line and that line's hash. Messages between agents were never treated as owner approval.
6. **Two tiers of milestone.** An intermediate milestone was PARTIAL. It needed green measurements, a clean independent review and explicit non-claims. Full acceptance needed a complete qualification packet. Every Loom milestone so far is PARTIAL.
7. **Lessons and new ideas.** Every hand-off ended with a `Lessons:` line and a `New ideas:` line. A curator agent merged useful lessons into a shared knowledge base, which later cards cited.

## What worked

- **Hash binding.** Cards and hand-offs cited inputs by SHA-256. That nearly ended a common failure: an agent confidently working from a stale or misremembered file. When a hash did not match, the agent stopped and reported it.
- **Separate authors, reviewers and measurers.** Independent reviewers and measurers repeatedly caught real faults the authors had missed. Examples are a static check that reported a match while the loader refused the program, and controls that passed for the wrong reason.
- **Reference first.** An exact reference evaluator, written in OCaml from the specification, existed before the compiler. Every compiled program is judged by whether its output is byte-identical to the reference.
- **Costed options.** When the owner was shown each option's cost now and its cost later, decisions were quick, and few had to be reversed.
- **Coordinator memory outside the context.** Notes files, memory files and sealed folders let one coordinating session carry the project through many context compactions.

## What did not work

- **The overhead.** This is the biggest lesson. The process produced 8,460 sealed deliveries. The language got a large design, a detailed specification, five pieces of a reference evaluator and a native compiler slice for five tiny programs. Much of the effort went into reviews of reviews. In one case, review rounds for a single evaluator piece ran for more than a day. Once the owner allowed lighter reviews (one review per install; only soundness findings block; a third round goes to the owner), the same kind of piece took about an hour and a half.
- **One blocker per round.** Integration work often went author, then refusal, then a fix, then the next refusal. Getting the first compiled programs to load took six author rounds. Asking up front for "report every remaining refusal in one pass" would have saved most of them.
- **Specification weight.** The design and specification documents grew to several hundred kilobytes each. They are precise, and also hard for a newcomer to enter. The code and the documents also cite work folders outside the repository by local path, so many links go nowhere for a reader.
- **Tool friction.** The OpenAI side sometimes flagged ordinary software-quality work as a security concern when certain words appeared, so cards avoided a list of words. Usage limits on both sides shaped the schedule. Windows-specific pitfalls (shell quoting, line endings, encodings) cost real time until they were written down.
- **Cost.** It ran on two consumer subscriptions, with a few web chats.

## If you try this

- Start with one coordinator, one writer and one independent reviewer. Add lanes only when one of those is the bottleneck.
- Bind every input by hash, and seal every output.
- Decide early how deep reviews go, and price each extra round against what it is likely to catch.
- Keep owner decisions as exact quotes with hashes.
- Ask authors for every remaining problem in one pass.
- Keep the public face (a README, a runnable example) up to date from the start. Writing it at the end is harder.

## Where the process lives

- `AGENTS.md` holds the rules every agent read at the start of each task.
- `.agents/skills/`, `.claude/skills/` and `.codex/agents/` hold the role and method files.
- The 8,460 work folders are not in this repository. A small, cleaned sample is in `docs/about/examples/`.
