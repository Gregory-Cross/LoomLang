# Ideas worth taking

## What this page is

Loom is an unfinished research language and compiler. Its design lives in one long document, [DESIGN.md](../design/DESIGN.md). This page picks out ten ideas from that design that seem useful on their own, and explains them for readers who have not met Loom's vocabulary or the mathematics behind it. Its long companion, [Design and specification, explained](DESIGN-EXPLAINED.md), goes through the whole design in order, then the specification and the code that runs.

Keep four things in mind while reading.

- **Loom is unfinished.** A reference evaluator runs, and a first native-compiler slice compiles five tiny test programs. Most of what follows exists only on paper.
- **The design isn't proved.** The two main theorems that it relies on are still owed (DESIGN.md, §14). What has been proved since is about the written rules of editions 3 and 4 and about small programs that run by them ([what a proved program is](../start/PROVED.md)), not about the ideas on this page.
- **There is no chosen surface syntax.** The reference evaluator reads programs as JSON graphs, and the milestone B driver reads a small provisional notation. Every code snippet on this page is invented for illustration and has never run, unless the text says otherwise.
- **Every statement in DESIGN.md carries a standing tag**: decided, proposed or open. *Decided* means settled for the design as it stands, though a decision "may be provisional, concern only a direction, or still await a test" (D:17). *Proposed* means a candidate awaiting adoption. *Open* means not settled. Each idea below gives the standing of its parts as the design tags them.

A citation such as D:1430 means line 1430 of DESIGN.md. Where this page simplifies, it says so.

Some of these ideas exist elsewhere in some form. Where a related idea is well known, this page names it. That is to help you place the idea, not a claim that Loom was first.

## The ten ideas in brief

1. **[Facts are claims, and status is read, never stored.](#1-facts-are-claims-and-status-is-read-never-stored)** Keep evidence append-only, and work out "does this hold?" only when asked: yes, no, unknown or conflict.
2. **[No types: five facets.](#2-no-types-five-facets)** Describe meaning, effects, usage, representation and evidence separately. In the proposed account, a representation can change without changing the meaning, but it can add entries to the artefact's manifest.
3. **[A manifest for every term.](#3-a-manifest-for-every-term)** Every piece of code lists what it does, what it assumes and what it trusts, and every build prints that list.
4. **[The plain path always runs.](#4-the-plain-path-always-runs)** Every program has a slow, simple way to run. An optimization must justify itself where it is used, or the slow path stays.
5. **[Gauge and loss.](#5-gauge-and-loss-what-a-cheaper-representation-must-remember)** A cache or cheaper representation is correct if no question the client can ask tells merged inputs apart. It is worth having only for a stated workload.
6. **[The lock.](#6-the-lock-every-observable-choice-is-recorded)** Record every compiler choice a user could observe, kept apart from choices that only affect speed, so that a rebuild gives the same program.
7. **[A tiny trusted base, built twice.](#7-a-tiny-trusted-base-built-twice)** Trust one small evaluator, built in two independent ways. A timeout means "unknown", never "no".
8. **[Cost is part of the meaning.](#8-cost-is-part-of-the-meaning)** Each step is paid for from explicit budgets, and running out is a defined, reportable outcome.
9. **[No silent defaults that change which programs are legal.](#9-no-silent-defaults-that-change-which-programs-are-legal)** If a default would change what compiles without changing what you read, require the choice to be written down.
10. **[Every slice runs end to end.](#10-every-slice-runs-end-to-end)** Build thin, complete paths from source to machine code, each with checks an outsider can run, including checks that must fail.

## Words you'll meet

Loom does not use the word "type". What other languages put into that one word is split into several. The terms below are in roughly the order the ideas need them.

**Sort.** A named kind of value: the integers, the booleans, byte strings. It is the closest thing to what other languages call a type, but it says only what the values are, not how they are stored or what may be done with them.

**Theory.** A vocabulary of sorts, operations, laws and rules for computing (D:124). "Monoid" is a theory with one sort, one combining operation and one law. The integers, a mutable store, a logic, an instruction set and a file format are theories too. Roughly, a theory is an interface plus the promises its implementations must keep.

**Law.** A statement a theory asserts, such as `(a·b)·c = a·(b·c)`. A law is a promise, not a check. Whether a particular implementation keeps it is a separate question.

**Model and carrier.** A model gives a theory a concrete meaning: each sort becomes an actual set of values, its *carrier*, and each operation an actual function. The Monoid theory with the integers as carrier and addition as the operation is one model; strings with concatenation are another. DESIGN.md uses both words in their usual mathematical sense and gives such a structure as an interpretation of its theory (D:228).

**Interpretation.** A translation of one theory into another that keeps sorts lined up (D:270). An instance of what other languages call a typeclass or trait, a fold, an effect handler and a compiler stage are all interpretations (D:277). Each law of the source theory becomes a claim at the interpretation, needing its own evidence (D:273).

**Claim.** A statement about something in Loom's store, with its scope, its evidence and what it depends on (D:120). Every fact Loom knows is a claim.

**Evidence.** What settles a claim: a derivation (a proof), a run record (this program, on this input, under this build and budget, gave this output), or a counterexample (D:856).

**Status.** The answer to "does this claim hold here?": *yes*, *no*, *unknown* or *conflict*. It is worked out from the evidence when asked, and never stored (D:726-730).

**Facet.** One of five separate views of a term: meaning, effects, usage, representation and evidence (D:385). Each answers one of the questions that "type" usually answers all at once.

**Effect.** What running code does besides returning a value: printing, reading input, asking for a choice. In Loom an effect is, roughly, an operation that receives the rest of the computation as its last argument, so whoever answers the effect decides how the program continues (D:140, proposed).

**Manifest.** The list of what a term leans on: the effects it may perform, what it assumes, and what it trusts (D:282). Think of a bill of materials that lists assumptions as well as libraries.

**Representation.** A way of standing in for the values of a sort with something cheaper or more convenient: a machine word for small integers, a parity bit for a counter, a polynomial for a graph (D:345). The meaning stays the same. The representation changes how values are held and computed.

**Name and tracker.** Inside a representation, the stand-in for a value is its *name*. For each operation a client can use, a *tracker* does that operation's work on names instead of values (D:347-350). If integers are held as 64-bit words, the words are names, and checked machine addition is the tracker for `+`.

**Gauge and loss.** Two words from Loom's [front page](../design/FRONT-PAGE.md), not from DESIGN.md itself, for the two ways names and values can fail to match one to one. *Gauge* is the freedom to pick among several names for the same value without changing any answer. *Loss* is what a name forgets when several values share it.

**Reference evaluator and reference run.** The reference evaluator is a small, exact interpreter that fixes what a program does. The reference run is the step-by-step run it defines, call by value, arguments left to right (D:1128). Compiled programs must agree with it (D:1139). The repository's reference evaluator is in `reference/ocaml`.

**Optimizer.** The compiler's optional faster paths (D:33). The optimizer is not trusted, and every program can run without it (D:2274).

**Lock.** A file a build writes to record the choices it made, so a rebuild can replay them without searching again (D:1526). It is like `Cargo.lock`, but it records compiler choices as well as versions.

**Fuel; the work and construction budgets.** Fuel is a step budget handed to a run. When it runs out, the run stops at a defined point instead of crashing. The newer "paired" design splits the budget in two: *work*, which pays for steps of computation, and *construction*, which pays for new data the run builds (D:1888).

**Use-once.** A sort whose values may be neither copied nor dropped. A run that returns must have consumed each such value, or handed it on (D:144, D:182). Think of a ticket that must be used: it may not be photocopied or thrown away.

**SRE.** The Structural Representation Explorer: the planned component that builds, checks and combines representations (D:2274). It is not trusted. Anything it finds becomes a claim that a small checking program must settle (D:2281).

**SkeinLab.** A research client of the SRE that uses the same machinery to look for questions, laws and mathematical connections in hard problems (D:32, D:2357). It is a separate metaprogram, not part of the compiler (D:2274). When the SRE and SkeinLab enter the plan is still open (D:2259).

## The ideas

### 1. Facts are claims, and status is read, never stored

**The problem.** Most tools store a verdict: a dashboard says "passing", a database row has `verified = true`. Each verdict was right when written. Then something it depended on changed, and nothing updated it. Two tools can also hold opposite verdicts about one fact, and whichever is read last wins without anyone noticing.

**Loom's idea.** Programs, theorems and compiled artefacts live in one content-addressed store (D:856). Every fact about them is a claim with a statement, a scope, evidence, assumptions and a manifest (D:711). "Evidence is never changed or removed" (D:726). Status is a *reading*: a function of the statement, the place where it is used, the budget, and the current state of the store (D:728).

The reading follows fixed rules (D:745-753). In simplified form:

- Each piece of evidence is read with its assumptions replaced by what is known at the place of use. If any assumption reads *no*, that piece gives nothing. If any reads *unknown*, the piece gives *unknown* and names what is missing.
- One piece giving *yes* and another giving *no* make a *conflict*. A conflict licenses nothing. Its message shows both pieces of evidence and does not guess which is at fault (D:730).
- A chain of support that loops back to its own claim gives no support. "P if Q" and "Q if P" alone leave both *unknown* (D:753).

No claim carries a confidence score (D:828). And "kinds are not ranks": proved for every input, computed for one object, held on a tested set, and estimated are different statements, not points on one scale (D:784).

**A worked example.** The same law, interpreted at two places. The notation is illustrative.

```
claim assoc_at_int : ∀ x y z : ℤ.   (x + y) + z = x + (y + z)
claim assoc_at_f64 : ∀ x y z : f64. (x + y) + z = x + (y + z)
```

The first can read *yes*, for example because its statement is a declared law of the integers (D:1785). The second reads *no*, by a counterexample the design uses (D:2228): with x = 2^53, y = 1 and z = −2^53, the integer sums are both 1, but in 64-bit floating point with round-to-nearest, (x + y) + z = 0 while x + (y + z) = 1.

Now a conflict, from D:731. Build 1 uses evidence for a claim P to license an optimization. Later, evidence against P is added. Nothing is edited. The first piece of evidence keeps its hash, build 1 still replays exactly as before, and the next build reads P as *conflict* and refuses to use it.

**Why it matters.** No stale flags. Old builds stay reproducible. A contradiction becomes visible instead of being settled by whichever tool ran last. And "we did not finish checking" is never mistaken for "this is false".

**In the design.** All decided: one store and claims (D:120, D:711, D:856); status as a reading, and conflict licensing nothing (D:726-731, with the test of its records owed); the reading rules (D:745-753); no confidence (D:828); kinds are not ranks (D:784).

**Borrowing it without Loom.** Keep evidence (test runs, reviews, benchmark results) append-only, each with the hashes of what it depended on. Compute "is this OK?" when someone asks, from the evidence and the current dependencies. Give *unknown* and *conflict* their own states, and refuse to act on a conflict. Loom's cache rule is worth copying too: cache a check under the exact questions it asked, including those answered "nothing there", and reuse it only while every answer is unchanged (D:862, decided).

**Similar ideas elsewhere.** Event sourcing derives state from an append-only log. Truth maintenance systems track which beliefs rest on which justifications. Belnap's four-valued logic (true, false, neither, both) lines up with *yes*, *no*, *unknown* and *conflict*.

### 2. No types: five facets

**The problem.** In most languages one annotation does several jobs at once. A 64-bit unsigned integer type says which values exist (0 to 2^64 − 1), how they are stored (eight bytes), and that they may be copied freely. A file-handle type says the value is an open file and, in some languages, that it may not be copied; what reading from it does to the outside world is usually not in the type at all. Changing one job drags the others along: you cannot switch to a bigger number without changing what the program means. An optimizer has to guess which parts of a type are promises and which are accidents of layout.

**Loom's idea.** Loom keeps these jobs apart as five *facets* (D:385):

- **Meaning**: the sort, its theory, and what a model makes of it.
- **Effects**: what running does, shown in the manifest.
- **Usage**: whether a value may be copied or dropped.
- **Representation**: how a value is laid out and computed.
- **Evidence**: what is known about it, and what that rests on.

A theory can stand in three positions to a term. The term is stated in it (its meaning), leans on it (its manifest), or is represented in it. "The compiler may change one without disturbing the others" (D:380). Whether a value may be copied belongs to its theory; what a permitted copy costs belongs to its representation (D:380).

The facets are views, not independent dials: choosing a representation adds entries to the artefact's manifest, for example. "Without disturbing" means the meaning and its manifest are kept (D:393, proposed).

**A worked example.** This is the design's own sample, in invented syntax (D:428-444):

```
theory Monoid
  sort M
  op   (·) : M, M → M
  law  assoc : (a·b)·c = a·(b·c)

interpret Monoid in ℤ with M = ℤ, (·) = (+)          -- assoc: a claim at this instance

represent ℤ in Machine.Word64 + Big as I64              -- cheaper names for integers
  names   Small w, z where z = signed w
  names   Big b, z   where z = b
  reaches (+) = add_checked, (·) = mul_checked
```

Read it facet by facet. *Meaning*: the mathematical integers, exact, with no overflow. *Representation*: a machine word when the integer fits, a big number otherwise, with `add_checked` and `mul_checked` as trackers; changing this changes speed, not meaning. *Evidence*: associativity at the integers is a claim to settle (D:273). *Effects*: none. *Usage*: integers may be copied and dropped freely, while a file handle would be declared use-once.

**Why it matters.** You can pick a faster layout without touching what programs mean, and reason about copying without knowing the layout. Effects and evidence get their own place instead of being bolted on.

**In the design.** Using "facets" for what "type" used to cover: decided (D:385). The five-way account itself: proposed (D:385, D:34). "The count stays five": decided (D:385). The three positions: decided (D:380). Time, identity and "distinction" were considered as a sixth facet and not adopted (D:390-395).

**Borrowing it without Loom.** When designing an annotation system, a schema language or an API, list the jobs each annotation does and ask which could vary independently. Keep "what this value means" apart from "how it is laid out", so that a layout change made for speed cannot change behaviour.

**Similar ideas elsewhere.** Abstract data types separate interface from representation. Effect systems, as in Koka, give effects their own place in a signature. Linear and affine types handle usage. Refinement types, as in Liquid Haskell, attach checked predicates.

### 3. A manifest for every term

**The problem.** Lockfiles and software bills of materials list libraries. They do not list "assumes this loop ends", "trusts this unverified checker", "assumes the C compiler's output is right" or "may write to standard output". Those are often what matters when something goes wrong.

**Loom's idea.** Every term has a manifest: what it leans on (D:282). Entries come from three sources (D:283-285), in simplified form:

1. **What it can reach**: declared operations, effects and laws reachable through its arguments and through the definitions it calls. A definition whose recursion has no evidence that it ends is an entry, "possible non-termination".
2. **What it assumes, by name**: every claim it rests on that will never be settled, such as an assumed sort membership, a tracking claim with no evidence, or the claim that a run ends when a use relies on that and it is assumed. "A program may run without assuming it ends" (D:284).
3. **What its evidence rests on**: the build that ran, the checker and what that checker assumes, the laws a proof used.

One account holds effects, possible non-termination, open choices, axioms, unverified tools and the target machine, and each entry records whether the term does, assumes or trusts it (D:293). A permission is a bound on the manifest. The *meaning manifest* covers the term as written; the *artefact manifest* adds what the chosen representations lean on, and choosing a representation never changes the meaning manifest (D:288-289).

Named assumptions travel with what depends on them (D:1688). A build may use a guarantee wider than its checks only if it accepts the assumption by name, and the assumption then appears in the manifest of every dependent term. A *strict* build accepts none. A library's acceptance does not pass to its clients.

**A worked example.** An illustrative program and manifest. The manifest's record format is not fixed (D:319).

```
-- illustrative only
def countdown(n) = if n == 0 then out("done") else countdown(n - 1)

meaning manifest of countdown
  out                         does       an effect; acts when run
  possible non-termination    does       countdown calls itself; nothing shows it ends
artefact manifest adds
  lowering                    trusted    the default representation's claim is settled never
  backend (C compiler, assembler, linker)   trusted
  memory stop, stack stop     resource
```

`countdown` does end on every natural number, but slice 1 has no test that shows it, so every definition that calls itself is listed (D:325, proposed). That changes what the manifest prints, not which programs are admitted: the first slice's fixed bound permits one output operation, possible non-termination, memory and stack stops and the failure of a call no rule matches, and no open choice (D:298, decided).

**Why it matters.** "What does this artefact trust?" gets an answer. A strict build can refuse anything that rests on an unproved assumption, and the refusal names it.

**In the design.** Decided: the three sources (D:281-285), the two manifests (D:288-289), one account (D:293; its role and acting-time rule is provisional pending a test, D:294), named assumptions and strict builds (D:1688), and printing the manifest at the end of every slice (D:2181). Slice 1's manifest names the backend, the lowering and the reader of text "because nothing has evidence yet" (D:2190, decided).

**Borrowing it without Loom.** Have your build emit a list of what it takes on trust: `unsafe` blocks, disabled runtime checks, `assume` or `unreachable` hints, skipped tests, exact tool versions, and the input and output capabilities used. Make a "strict" target fail when that list is not empty, and show a library's assumptions in every dependent's list.

**Similar ideas elsewhere.** Lean's `#print axioms` lists the axioms a theorem depends on. Android and browser-extension manifests declare permissions. Safe Haskell marks modules as safe, trustworthy or unsafe.

### 4. The plain path always runs

**The problem.** In many compilers the optimizer is part of correctness. Some bugs appear only at high optimization levels, and undefined behaviour lets the optimizer assume things the programmer never promised. Some features, such as a declarative description of a search, have no runnable version at all, so there is nothing slow and plainly right to compare the fast version with.

**Loom's idea.** Every sort has a default representation: "uniform, boxed, every guard in place" (D:1430). A *guard* is a test run at each evaluation in place of a proof. Every admitted program has a plain plan under these defaults (D:1455). "A missing proof about a representation makes code slower, never stuck" (D:1455). The optimizer is optional, and the plain path runs without it (D:2274).

The optimizer's rules, simplified (D:2410): an optimized run must be one the meaning allows; where the meaning allows one answer, that answer stays; a transformation needs a checked claim; a kind of transformation no rule covers is refused and the plain path kept; a claimed saving names its workload and baseline.

Evidence is read where it is used (D:745), so a change justified at one place is not thereby justified at another. And every problem must come with a definition that runs, "however slowly", which is the reference the fast version is tested against; a problem with nothing to run is refused on purpose (D:2448).

**A worked example.** Illustrative pseudocode, after the design's case at D:1188:

```
-- illustrative
for i in 0 .. n:
  if d != 0 then r[i] = x[i] / d else r[i] = 0
```

An optimizer might want to start `x[i] / d` before the test. The division's manifest shows no effect, so a rule that looked only at manifests would allow the move. But the claim "d is not zero" reads *yes* only inside the branch. Above the test it is not established, so the move needs evidence at the new place or a guard there.

Slice 3's finish line is the same idea at scale (D:2237): a sum over machine words runs with one overflow guard per element, and with none only where the ranges of the inputs are known.

"Always runs" does not mean "never fails" (D:1434). Over a sort with values 0 and 1, the single rule `f(0) = 0` is admitted if the bound permits a possible failure, and `f(1)` then fails cleanly at run time. The manifest says the call *may* fail.

**Why it matters.** There is always something to compare against. A missing proof costs speed, not correctness. A refused optimization leaves a working program behind.

**In the design.** All decided: the default representation (D:1430), admission and the clean failure of an unmatched call (D:1432-1434), an admitted program runs (D:1455), the plain path without the optimizer (D:2274), the optimizer's rules (D:2410), evidence at the new site (D:1188), runnable definitions (D:2448), the slice 3 finish line (D:2237). The optimizer's aim is open (D:2411).

**Borrowing it without Loom.** Keep an unoptimized interpreter or debug build as a reference, and test the optimized build against it on generated inputs. Never let a feature exist only in optimized form. Make each optimization state its precondition and check it where it is applied. When the precondition cannot be shown, fall back to the slow path; do not fail the build.

**Similar ideas elsewhere.** Differential testing of compilers, as with Csmith. The WebAssembly specification's reference interpreter. CompCert proves a C compiler correct; translation validation checks each compilation instead.

### 5. Gauge and loss: what a cheaper representation must remember

**The problem.** Caches, summaries and indexes are cheaper stand-ins. They go wrong in two ways. A stand-in may forget what distinguished two inputs, then answer wrongly a question that needed the difference. Or code may compare stand-ins when it meant to compare values, as with two encodings of the same text. A cache can also be correct and still slower than recomputing, for the workload it actually sees.

**Loom's idea.** A representation has a sort of names, a relation saying which names stand for which values, the list of operations the client can reach, and a tracker for each (D:345-352). The relation may be many-to-many: a name may stand for several values, and a value may have several names (D:354, proposed). The *tracking claim* says that every outcome the trackers produce on names matches an outcome the meaning allows on values (D:516-520, decided).

The front page names the two directions.

- **Gauge** is several names for one value. Any of them is fine as long as every reachable question gives the same answer. If the client can read a name itself, such as its bytes or its hash, that reading is an operation and needs a tracker like any other (D:357, decided).
- **Loss** is several values under one name. That is fine as long as no reachable question or update needs to tell them apart. To show that a name cannot answer a question, give values with that name and no common right answer (D:759, decided). When each value has exactly one right answer, two such values are enough (D:770, decided).

The representation that keeps only the distinctions reachable questions can see is the *coarsest* (D:2336, proposed). But "coarsest is not cheapest": building a name can cost more than asking the original, so the choice needs a workload, meaning how the object arrives and how many questions and updates follow (D:2338, proposed). Loom's report on a representation states the workload, compares costs, and says "no saving" when there is none (D:2342, decided).

**A worked example.** This follows the front page. A client keeps red and blue counters in two trays. It can ask for the total, or add one red counter.

*Gauge.* With two red and one blue, write the total as `3` or as tally marks `|||`. Read the numeral or count the strokes, and the total is 3 either way. After adding a red counter, `4` and `||||` both read as 4. A reader that counted printed characters would break: it gives 1 for `3` and 3 for `|||`.

*Loss.* Keep only the total 3. Both (2 red, 1 blue) and (1 red, 2 blue) have that name. Now add a new update that doubles the red count. The first case gives 2 × 2 + 1 = 5 and the second gives 2 × 1 + 2 = 4. No tracker starting from `3` can give the right new total in both cases, so this pair proves the total alone is too coarse once that update exists.

*Workload.* Charge one unit per read, addition or write. Asking the trays for the total takes two reads and an addition: 3 units per question. Building a cached total costs those 3 plus one write, then 1 read per question. For one question, 3 against 5: the cache loses. For three questions, 9 against 7: it wins.

The design's sharper example (D:692-704, proposed): a counter modulo 6 with updates "add one" and "double" and the question "divisible by 3?" can be kept modulo 3, three states instead of six. Add the question "even?" and 1 and 4 share a name but answer differently; all six states are needed again.

**Why it matters.** It gives a concrete test of a cache's correctness (find two inputs it merges that some reachable question separates) and a concrete test of whether it pays (state the workload, including the one where it saves nothing).

**In the design.** Decided: the representation's parts (D:345-352), reading a name needs a tracker (D:357), the tracking claim (D:516-520), refuting a name and when a pair suffices (D:759, D:770), the report returning a coarsest representation (D:2321), and workload and cost on the report (D:2342). Proposed: names as a many-to-many relation (D:354), that calling a representation coarsest needs its own checked claim (D:2322), asking the compiler for one (D:2329), and coarsest versus cheapest (D:2334-2339). Open: which claim certifies coarsest (D:2323). "Gauge" and "loss" are the front page's explanatory words and carry no standing.

**Borrowing it without Loom.** For each cache or summary, list the operations its clients can perform, including updates you might add later. Search, for example with property-based testing, for two inputs that map to the same key but give different results after some sequence of operations. Then price the cache against a stated workload, and report when it saves nothing.

**Similar ideas elsewhere.** Hoare's abstraction functions for data representations. Abstract interpretation, which maps values into a lattice; DESIGN.md counts such an analysis as a kind of representation (D:360-365). Minimizing a finite automaton merges the states no future input can tell apart, much as the coarsest representation does when every question has one answer.

### 6. The lock: every observable choice is recorded

**The problem.** Compilers and runtimes make choices that change what a program does without changing its source: the iteration order of a hash map, which of several equally good answers a solver returns, which instance or overload is picked. These choices are rarely recorded, so a rebuild with a newer compiler can produce a different program from the same source without anyone being told. Lockfiles pin library versions, not choices like these.

**Loom's idea.** A build writes a lock in two parts, semantic and operational (D:1526). A rebuild replays the lock without searching again.

- The **semantic part** records every choice a client could observe: resolvers (what answers each open choice) and what they read, orders, every observable selection, and every assumption that removes a guard. "Changing it changes the program" (D:1529). A tracker that settles a choice the meaning leaves open also goes here, unless every lawful answer gives the client the same observations (D:315, D:1529).
- The **operational part** records the plan and its representations. Changing it changes nothing a client can see except time, memory and where the program runs out of a resource (D:1532). It also records each evidence reading by hash, with every question put to the store and the hash of its answer, so a rebuild replays the same reading. Reading again later is a new reading, which may give a conflict.

Open choices are explicit in Loom. A program asks for one with the effect `pick`, which takes a set; its one law is that the answer is in the set (D:334). Whatever answers it, the *resolver*, is recorded with what it reads (D:339).

**A worked example.** A term may return 0 or 1 (D:523). One correct implementation always returns 0, another always returns 1. Switching between them changes what the client sees, so the choice belongs in the semantic part.

A larger case: in the design's four-city routing example, at one setting of the weights two tours tie at cost 16, and exact methods can return either route (D:2380). An illustrative program and lock:

```
-- illustrative
def best_route(cities) = pick { r ∈ tours(cities) | cost(r) = min_cost(cities) }

lock, semantic part
  resolver for best_route.pick : first in enumeration order       -- observable
lock, operational part
  plan: tours enumerated by dynamic programming over subsets       -- time and memory only
```

The design asks that such a problem be stated with `pick` over the best answers, not by an order of search; otherwise an algorithm that returns another best answer would be wrong (D:2448).

**Why it matters.** The meaning of a build is reproducible. Reviewers know where the behaviour-changing choices live, and tuning the operational part cannot change what users see.

**In the design.** Decided: the two-part lock and replay (D:1526), the semantic part (D:1529), the operational part and recorded readings (D:1532), `pick` (D:334), resolvers (D:339), indifference (D:315), stating best answers with `pick` (D:2448). Proposed: replay of plans chosen during a run (D:1526), the default resolver and its lock entry (D:339), and that code built during a run chooses only within the operational part (D:1549).

**Borrowing it without Loom.** Sort your compiler and runtime settings into those that can change observable behaviour (seeds, tie-breaks, iteration order, floating-point contraction, a solver's chosen answer) and those that change only speed. Write the first kind to a checked-in file, have CI rebuild from it and compare outputs, and review any change to that file as a behaviour change.

**Similar ideas elsewhere.** `Cargo.lock` and Nix's `flake.lock` pin dependencies. Reproducible-builds work pins toolchains. Test frameworks that record their random seed make failures replayable.

### 7. A tiny trusted base, built twice

**The problem.** A verification tool is only as trustworthy as the code that checks proofs and runs programs. In many systems that code is large: a whole compiler, a solver, a type checker with many extensions. Timeouts are often treated as failures, or quietly as passes, depending on who wrote the script.

**Loom's idea.** "The only trusted machine code is one evaluator, built twice by independent means. It is the total first-order fragment of Loom itself" (D:1588). *First-order* means functions are not passed around as values. *Total* is said of the evaluator, not of the programs it runs: every run ends because a fuel budget bounds its steps (D:1588). Everything else a checking kernel does is an ordinary program run by this evaluator.

The trusted base is a short table (D:1597-1609): the evaluator in two builds, content hashes, fuel, the texts of seven small programs such as the manifest computer and the use-once check, the three rules by which a run becomes evidence, the declarations a build takes as true, the reading of source text, the hardware, and a few more rows. Explicitly not trusted: the elaborator, the planner, every proposer and solver, the compiler passes, the assembler, the SRE, SkeinLab, the optimizer, and AI agents (D:1615).

A run shows only what it shows. A checker's *yes* settles that the checker returned *yes*. The statement itself follows only with a second claim, that the checker is sound for statements of that form (D:1643-1648). The design's case: a checker that accepts everything, run on `0 = 1`, gives a true run record and a false statement (D:1649). An unverified checker can be named in a manifest only if it comes with five things, including a set of deliberately damaged certificates it must refuse (D:1627).

Running out of fuel means *unknown*, never *no* (D:1602).

**A worked example.** Illustrative:

```
-- illustrative
eval(fuel = 10_000,        check_up_to, 1_000_000)  →  out of fuel
    status of "P holds for n < 1,000,000": unknown
eval(fuel = 1_000_000_000, check_up_to, 1_000_000)  →  yes
    settles: "check_up_to returned yes on this input, on build β"
    the statement about P also needs: sound(check_up_to)
```

Trust trades against speed. Replay on the trusted evaluator was measured at 14 to 33 times the cost of a direct check on long flat proofs, so the design also allows faster routes and records in the manifest which one was taken (D:1618-1624).

**Why it matters.** Less trusted code means less to audit, two independent builds catch bugs that belong to one, and a timeout read as *unknown* cannot pass itself off as a refutation.

**In the design.** Decided: one trusted evaluator in two builds (D:1588), the trusted-base table (D:1597-1609, some sub-clauses proposed), out of fuel is *unknown* (D:1602, D:1880), what is not trusted (D:1615), what a run shows (D:1643-1649), what an unverified checker brings (D:1627), the three routes (D:1618-1624). Proposed: the remark that totality is said of the evaluator, not its programs (D:1588), and using Maude, already chosen as a development tool, for the second build (D:1592).

**Borrowing it without Loom.** In CI, make a timeout a third outcome: "unknown at budget X", neither pass nor fail. Keep checkers small and separate from the tools that produce proofs or certificates. Test each checker with mutated inputs it must reject, since agreement on valid inputs says nothing about a checker that accepts everything. Where it matters, run two independent implementations of the core and compare.

**Similar ideas elsewhere.** The LCF approach and the de Bruijn criterion keep proof assistants such as HOL Light, Coq and Lean behind small kernels. Proof-carrying code pairs an untrusted producer with a small checker. SMT solvers answer `unknown` when they give up. Proof assistants often use an explicit fuel argument.

### 8. Cost is part of the meaning

**The problem.** Most language definitions say nothing about resources; running out of time or memory is outside the language. Two correct implementations can then behave differently at a limit, one returning and the other timing out, and nothing says which is right. A sandbox's step limit is usually an implementation detail that changes between versions.

**Loom's idea.** In the reference evaluator, every step is paid for from budgets the caller grants. The paired design has two separate allowances, *work* and *construction* (D:1888). Neither can pay the other's price. Construction is counted in cells: one per binary digit of a number, per byte, per header and per slot (D:1935). A construction is paid on every occurrence, even when an equal value already exists (D:1946).

Running out is an outcome, not a crash. The run stops before the event it cannot pay for, builds nothing for that event, and keeps everything already paid (D:1864, D:1911). The record reports which budget fell short and by how much. If both fall short, work is reported as the primary reason and the construction shortfall is kept too (D:1927).

Budgets are part of interfaces too. By default a caller observes returned values, visible stops, public actions and later readable state; exact meter readings only where a boundary opts in (D:643). Every published function states its work and construction limits in one format, and there is "no implicit unlimited grant, conversion from one axis to the other, or machine-derived default" (D:654). An inner call can only tighten what its caller has left (D:656). By default a replacement must give every caller the same public observations at the same limit; a boundary may opt in to "directional progress", letting a cheaper version finish where the old one stopped, never the reverse (D:667).

Some parts are not settled. That two builds of the reference evaluator agree exactly on every event, price, stop and balance is proposed; whether every optimizer rule must preserve the exact budget verdict across compiled builds is open (D:2418). And a compiled run may stop for a physical resource its manifest names, such as memory, where the reference goes on; that is recorded as a resource stop, never as agreement, and its requests must be an ordered prefix of the reference's (D:1240, D:1260).

**A worked example.** The partial first build has a single fuel number (D:1913). Take `f(x) = add(x, 3)` with input 2. Entering and the two reads cost 3; by that build's price table the addition costs 9. With fuel 12 the run returns 5 with nothing left. With fuel 11 it reaches the addition with 8 left, cannot pay 9, and stops there without spending the 8.

In the paired design (D:1986), `tuple(x, x)` on input 2 spends 3 work, then asks for 7 work and 3 construction. A grant of (10, 3) returns with (0, 0) left. From (9, 2) the tuple step is short by one on each axis, reports work as the primary reason, and leaves both balances untouched.

Finally, why cost reaches callers at all (D:666, proposed). A provider returns the same result either way, but takes 3 steps at one value of a hidden bit and 5 at the other. Under a limit of 3 or 4 steps, one run returns and the other stops. A replacement that always takes 3 steps would change what callers see at a limit of 4, which is why finishing more often needs an explicit opt-in.

**Why it matters.** Resource exhaustion becomes reproducible and testable, and hosts that run untrusted code, including code written by AI agents, can grant exact, portable budgets.

**In the design.** Decided: two allowances, neither paying the other's price (D:1888); construction cells and paying on every occurrence (D:1935, D:1946); nothing built at a failed payment, for primitives (D:1864); work as the primary reason (D:1927); observation at a boundary (D:643); no implicit defaults for limits (D:654); inner calls only tighten (D:656); equal observations by default and directional progress by opt-in (D:667); permitted resource stops (D:1240, D:1260). Proposed: a positive work price for every event (D:1888), most reporting details (D:1927), and exact agreement of reference builds (D:2418). Open: the compiled-builds question (D:2418). The worked figures are the design's illustrations and carry no standing.

**Borrowing it without Loom.** If your system has limits (sandboxes, plugin hosts, smart contracts, agent tool budgets), define each operation's price in the specification, not the implementation. Stop before the step that cannot be paid, and report which budget ran out and by how much. Give every interface stated limits, with no "unlimited" default. When you replace an implementation, test it at the limit, not only with plenty of budget.

**Similar ideas elsewhere.** Ethereum's gas charges every instruction, and running out is a defined outcome all nodes agree on. Wasmtime's fuel meters WebAssembly execution. Cost semantics in programming-language research make resource use part of a program's meaning.

### 9. No silent defaults that change which programs are legal

**The problem.** Some defaults decide which programs the checker accepts. Then a change in one place changes whether code elsewhere compiles, though that code looks the same. Rust's automatic traits are a well-known case: adding one field that is not `Send` to a struct makes the whole struct not `Send`, and downstream code that relied on it breaks.

**Loom's idea.** Where a missing annotation would silently change which programs pass, Loom refuses the declaration and names what is missing.

- A data sort with a constructor that takes a use-once field must itself be declared use-once. If the mark is missing, the declaration is refused, naming the field. The design records the rejected alternative: making the sort use-once silently would also be safe, "but a change to one field would change which client programs are legal without changing the line clients read" (D:148).
- A callback parameter must state how many times the operation calls it, once or any number of times. A signature that states neither is refused, with no default (D:132).
- If two default instances both apply at one place, the program is refused, naming them (D:277).
- A budget is never implicit: no unlimited grant, no conversion between axes, no default derived from the machine (D:654). An unspecified price may not be read as zero (D:1848).

**A worked example.** After the design's case at D:148, in invented syntax:

```
-- illustrative
sort Handle use-once
sort Box    data(Box(Handle))          -- refused: field 1 is use-once; mark Box use-once

def finish(Box(h), tag) = read(h)
let b = Box(x) in pair(finish(b, 0), finish(b, 1))
```

If `Box` could be copied, the last line would read the handle `x` twice. Refusing the declaration makes the author write `use-once` on `Box`, where every client can see it.

Similarly (D:166), if `relay(h) = twice(h)` passes a callback promised to run once to an operation that may call it twice, it is refused. If multiplicity had a default, whether `relay` passes would depend on a choice that appears nowhere in its text.

**Why it matters.** A change that affects legality shows up in a line someone reads, and errors name the missing decision instead of failing far away.

**In the design.** Decided: refusing a data sort that omits the use-once mark instead of marking it silently (D:148), refusing two applicable defaults (D:277), no implicit budgets (D:654). Proposed: the underlying rule that such a sort must be use-once (D:144-146), stated multiplicity with no default (D:132), an unspecified charge is not zero (D:1848).

**Borrowing it without Loom.** Audit the defaults in your language, schema or API. Sort them into those that change behaviour or legality and those that do not. Make the first kind explicit, and write error messages that name the missing choice. Timeouts, limits and concurrency guarantees are common candidates.

**Similar ideas elsewhere.** Python's "explicit is better than implicit" states the principle. Rust's automatic traits are the standard example of the problem this rule avoids.

### 10. Every slice runs end to end

**The problem.** Language projects often build in layers: a parser for the whole language, then a checker, then code generation. Integration problems surface last. A clever optimizer can be finished before anything runs from source to machine code.

**Loom's idea.** The plan has five slices. Each goes from source text to machine code and ends with three checks: the compiled program and the reference run agree on generated inputs, the artefact's manifest is printed, and the two builds of the evaluator agree (D:2181). In slices 1 to 3 every claim is settled by a run.

Each slice has a concrete finish line:

- **Slice 1**, evaluator and store: the evaluator builds agree, compiled programs agree with the reference run, the use-once check agrees with what runs consume, and the manifest names the backend, lowering and reader of text (D:2190).
- **Slice 2**, claims and interpretations: a fold over the integers is split by a law, the same fold over floating point is left alone, and the refusal names the failed law (D:2228).
- **Slice 3**, representations: a representation exact only for what one client reaches is accepted for that client and refused for another (D:2237).
- **Slice 4**, evidence: one guard is removed by a theorem, and the cost of replay is measured (D:2244).
- **Slice 5**, planner and second target: no trusted program changed since slice 4, and a proof arrives and a plan changes with no edit to the source (D:2247).

**A worked example.** Agreement checks include controls that must fail. In a decided case (D:1254), a value should be finished once. One wrong lowering finishes it twice and another never, yet all three runs make the same requests and return the same result. The slice 1 harness must refuse both wrong lowerings, so comparing outputs alone is not enough; the harness must also compare what each run consumed.

The plan's first steps exist in partial form: the repository's first compiler slice compiles five tiny programs whose output matches the reference evaluator byte for byte, marked PARTIAL with open items.

**Why it matters.** Integration risk is paid early. Each slice ends with something an outsider can check, and controls that must fail show the harness is not accepting everything.

**In the design.** Decided: the common frame (D:2181), the finish lines (D:2190, D:2228, D:2237, D:2244, D:2247; one further slice 5 check is proposed), and the wrong-lowering case (D:1254). Proposed: the generation protocol with deliberately wrong lowerings (D:2221). Open: where the SRE enters (D:2259).

**Borrowing it without Loom.** Build a thin path from input to output first, then widen it. Write each stage's finish check before the stage starts, in terms an outsider can run. Include negative controls, such as deliberately broken builds that the harness must reject.

**Similar ideas elsewhere.** The "walking skeleton" and "tracer bullet" practices in software engineering both start with a thin end-to-end system.

## How the ideas fit together

Everything Loom knows is a claim, with status read from evidence (1). Five facets let meaning stay fixed while representation changes (2), and the manifest shows what a term leans on (3). Under default representations every admitted program runs (4); faster paths are representations, and gauge and loss say when one is correct and worth having (5). Observable choices go into the lock, so a rebuild is the same program (6). A small evaluator, built twice, checks the rest (7), and cost is part of what it defines (8). Refusing silent defaults keeps legality visible (9), and end-to-end slices were how all of this was to be tested as it grew (10).

Much remains open, and some of it is fundamental.

- **The two theorems are owed**: that representations compose (D:1709), and that a representation carries through a whole term (D:1735). Finite checks passed many small cases with no wrong outcome observed (D:1730, D:1755), which proves neither.
- **Whether tracking evidence is affordable** for real data structures is open. The settling test the design names: write one mutable hash map as a representation of a finite map in a fixed two weeks and count lines of evidence per line of tracker; above about ten to one, with no route to automation, such representations ship as named manifest entries instead (D:1807).
- **The surface syntax is open** (D:428). Its test: port 2,000 lines of ordinary higher-order code and count annotations (D:1816).
- **The foundation is open**: how the proof checker is built, and which mathematics Loom speaks by default (D:405-406).
- **The use-once check** still owes its comparison with what runs consume on the whole language, including data with use-once fields, effects, and a value consumed once in each of two branches (D:213, D:1801).
- **The SRE's place in the plan** (D:2259), **the optimizer's aim** (D:2411) and **whether compiled builds must keep exact budget verdicts** (D:2418) are all open.

Any of these ideas can be borrowed without the rest. Several of them, such as status read from append-only evidence, a printed manifest of assumptions, a slow path kept as the reference, and timeouts reported as *unknown*, need no new language at all.
