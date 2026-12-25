# Loom's design and specification, explained

## About this page

Loom is an unfinished research language and compiler. Its design is one long document, [DESIGN.md](../design/DESIGN.md), about 520 KB of dense, carefully hedged text. Its specification is about 120 further files under [docs/spec](../spec/README.md). Neither was written to be read from start to finish by a newcomer.

This page is a guided tour of both. It is written in two layers.

- **The main text** assumes you can program but have not studied type theory, semantics or formal verification. Every technical word is explained when it first appears.
- **Paragraphs marked "Finer point"** are for readers who know programming-language theory, compilers or formal methods. They give the precise statement, the subtle case, the alternative the design rejected, or the nearest well-known idea. Skip them freely.

[Ideas worth taking](IDEAS.md) is the short companion: ten ideas from the design that can be borrowed on their own. This page goes through the whole design in order, then through the specification and the code that runs today.

**How to read the claims on this page.**

- **Every statement in DESIGN.md carries a standing tag**, and this page reports it. *Decided* means settled for the design as it stands, though a decision "may be provisional, concern only a direction, or still await a test" (D:17). *Proposed* means a candidate awaiting adoption. A *working rule* is a provisional rule at its stated scope; its test may be owed, unnamed, already run within a bound, or a prerequisite to relying on it (D:19). *Open* means not settled. Decided does not mean proved: "Nothing is proved in Loom" (D:1705).
- **Worked examples come in two kinds.** In the design, an example that begins "Case:" belongs to the design and has its tag's standing. One that begins "Illustration:" is there only to make a rule checkable and carries no standing (D:25). This page says which is which. Some examples are this page's own; those are marked *(this page's example)*.
- **Citations.** D:1430 means line 1430 of DESIGN.md. DECISIONS:117 means line 117 of [DECISIONS.md](../design/DECISIONS.md). Paths such as `evaluator/ADD.md:12` are relative to `docs/spec/`.
- **Syntax.** Loom has no chosen surface syntax: "no final written form is chosen" (DECISIONS:118). The reference evaluator reads programs as JSON graphs, and the milestone B driver reads a small provisional notation such as `def main[x] = add[x, 3]` (compiler/READER.md:11-21). Code in Loom-like notation on this page is invented for illustration and has never run, unless the text says otherwise.
- **This page explains, and DESIGN.md decides.** Where this page simplifies, it says so. Where it and DESIGN.md differ, DESIGN.md wins.

## Contents

1. [The project in one page](#1-the-project-in-one-page)
2. [Saying things: theories, terms, effects and choices](#2-saying-things-theories-terms-effects-and-choices)
3. [Using a value exactly once](#3-using-a-value-exactly-once)
4. [Five facets instead of types](#4-five-facets-instead-of-types)
5. [The manifest: what a term leans on](#5-the-manifest-what-a-term-leans-on)
6. [Representations and the tracking claim](#6-representations-and-the-tracking-claim)
7. [Knowing things: claims, evidence and the store](#7-knowing-things-claims-evidence-and-the-store)
8. [From text to a run](#8-from-text-to-a-run)
9. [The path that always runs, and the lock](#9-the-path-that-always-runs-and-the-lock)
10. [Trust and proof](#10-trust-and-proof)
11. [The evaluator and its two budgets](#11-the-evaluator-and-its-two-budgets)
12. [The specification as written](#12-the-specification-as-written)
13. [What runs today](#13-what-runs-today)
14. [The plan: slices, the SRE, SkeinLab and the optimizer](#14-the-plan-slices-the-sre-skeinlab-and-the-optimizer)
15. [Open problems, for experts](#15-open-problems-for-experts)
16. [Where to read next](#16-where-to-read-next)

## 1. The project in one page

### What Loom is trying to be

Start with the design's own opening (D:9):

> A program, a theorem and a compiled artefact are terms in one store. A claim about any of them has a scope, a status, evidence and dependencies (§1.1). A program can admit several right answers. A compiler that selects one must account for the run that produced it, including outside requests, any value held on failure, and any resource stop. Every admitted runnable definition has a plain execution path. A faster path needs evidence that its replacement is valid at the use site (§§8–11).

Unpacked, that is five commitments.

1. **One store for everything.** Source programs, mathematical statements, proofs, test runs and compiled machine code all live in one graph, addressed by the hash of their content.
2. **Every fact is a claim with evidence.** "This function terminates", "this cache returns the right answers" and "this machine code does what the source says" are all claims. Each carries the evidence behind it. Whether a claim holds is worked out from that evidence when someone asks. It is never a stored flag.
3. **Programs may allow several answers.** "Return any shortest route" is a legitimate program. A compiler that picks one answer must record how it picked, so that a rebuild picks the same one.
4. **A plain way to run always exists.** Every accepted program can run slowly, with every safety check in place, without the optimizer.
5. **Speed must be justified where it is used.** A faster version of some code is allowed only with evidence that it gives answers the original allows, at that place in the program.

The owner's standing instruction is that "Loom's aim is new mathematics and computer science (SkeinLab), not a faster language" (AGENTS.md). So the exact reference semantics and the plain compiler come first, and the optimizer second. The long-term research client, **SkeinLab**, would use the same representation machinery to a different end: fitting hard problems to other structures, such as a geometry, and looking for the mathematical signals and connections a fit reveals (D:32; the design lists embeddings and approximate fits into a geometry among representations, D:367-368). Such a fit need not be cheaper or exact: "A fit can have value in its own right" (D:32, decided). It is not part of the compiler.

### What exists and what does not

| Part | State |
|---|---|
| The design ([DESIGN.md](../design/DESIGN.md)) | Large and detailed. Every item is tagged decided, proposed or open. Its §24 indexes 179 open design questions and 113 tests still owed. |
| The specification ([docs/spec](../spec/README.md)) | Draft rules for the evaluator, written batch by batch, each with fixed test inputs. Most have paper comparisons. Many have partial runs on an outside model or on the reference evaluator, the later ones the author's evidence only. Conformance of the project's own evaluator is NOT RUN (section 12). |
| The partial first build, "milestone B" | A reader, a checker, an evaluator with a fuel meter and a file driver, for first-order definitions over natural numbers with `add`, `sub`, `mul`, tuples and calls (D:39). |
| The reference evaluator ([reference/ocaml](../../reference/ocaml/README.md)) | Runs, in OCaml, under the two budgets of section 11. Covers natural numbers, calls, `let`, tuples and cases, rules, guards, admission, division and comparison. Marked PARTIAL; the independent review covered an earlier edition and 47 fixed starts, and later suites are the author's evidence (section 13). |
| The first native compiler slice ([compiler/m1](../../compiler/m1/README.md)) | Compiles five tiny test programs to Windows x64 executables whose output matches the reference evaluator byte for byte. Marked PARTIAL, with [open items](../../compiler/m1/OPEN-ITEM.md) (section 13). |
| Native compiler, milestone 2 ([compiler/m2 ledger](../../compiler/m2/OPEN-ITEM.md)) | A-1a adds metered addition, subtraction and reads; A-1b adds ordinary calls and `let`. Both exited at PARTIAL for their measured scope (section 13.6). |
| Surface syntax | None chosen. The reference evaluator reads JSON graphs; the milestone B driver reads a provisional notation. |
| Proofs | None of the design. Proofs about the rules of editions 3 and 4 and about programs came later ([reference/lean](../../reference/lean/E3/README.md)). DESIGN.md says: "Nothing is proved in Loom. The proof evidence consists of a toy kernel of 480 lines, its scripts and their runs ... Both theorems remain owed" (D:1705, decided). |
| Slices 2 to 5, the SRE, SkeinLab, the optimizer | On paper only. |

PARTIAL is the project's intermediate milestone bar: the required measurements pass, an independent review finds no open bug in the stated scope, and the receipt says what it does not claim. Inherited nonpasses are kept. Section 13.6 gives the bounds of the evidence and the historical owner exception for M2 A-1a. Nothing in Loom has full acceptance.

### A map of the design

DESIGN.md has six parts, and this page follows them in order.

- **Part I, what is said and what is known** (§§1-5): the constructs (theories, terms, interpretations, manifests, open choices, representations, claims), the record shapes, the tracking claim that makes a representation correct, the rules for reading a claim's status, and the store. This page's sections 2 to 7.
- **Part II, from text to runs** (§§6-12): the compiler's stages, admission (what is accepted), the reference run, concurrency, the path that always runs, the lock, and building code during a run. Sections 8 and 9.
- **Part III, trust and proof** (§§13-14): the small trusted base and the two theorems still owed. Section 10.
- **Part IV, the evaluator** (§§15-18): the small exact interpreter that defines what a run is, including its cost accounting. Section 11.
- **Part V, the plan** (§§19-20): five end-to-end slices, the SRE, SkeinLab and the optimizer. Section 14.
- **Part VI, open matters** (§§21-24): open questions, working rules, what the finite checks established, and the index. Section 15.

> **Finer point.** The design's centre of gravity is unusual. Most language designs start from a type system and add a semantics. Loom starts from a store of claims and an exact, metered reference interpreter. Everything else, including what other languages call typing, is a set of checks whose results are claims in that store. The question the design keeps returning to is not "is this program well-typed?" but "what does this artefact rest on, and is each thing it rests on settled, assumed by name, or trusted?"

## 2. Saying things: theories, terms, effects and choices

DESIGN.md names seven constructs: "theory, term, interpretation, manifest, open choice with its resolver, representation and claim. The first four describe what is said and the last three describe what is known about it" (D:120, decided). This section covers what is said.

### 2.1 Sorts, theories, laws and rules

A **sort** is a named kind of value: the natural numbers, the booleans, byte strings, graphs. It is the closest thing Loom has to a type, but it says only *which values* there are. How they are stored, whether they may be copied and what running code does are kept elsewhere (section 4).

A **theory** is a vocabulary: some sorts, some operation symbols, some **laws** the theory asserts, and some **rules** that compute (D:124, decided). Formally $T = (\mathcal{S}, \mathcal{O}, \mathcal{L}, \mathcal{R})$. The design is deliberately broad about what counts: "The integers, a mutable store, a logic, an instruction set and a file format are all theories" (D:124).

A law is a promise, such as associativity: `(a·b)·c = a·(b·c)`. A rule is a step of computation, such as `add(0, y) = y`. The difference matters. A law is never run. Whether an implementation keeps it is a separate claim that needs evidence.

A sort may be **indexed** by a term, as in "a vector of length $n$" (D:126, decided). For now the first build accepts only *plain* indices: an index may not perform an effect, make a choice, or make or use up a sequence or a use-once value, and its result must be copyable (D:126, decided).

> **Finer point.** A theory is a many-sorted algebraic specification with ordered rewrite rules attached. Relations live among the operations: "a symbol giving one has a statement result" (D:124). A statement is itself a term, of the statement sort $\mathsf{St}_\ell$ of some logic $\ell$, and "a logic is a theory" (D:152, decided). So $R(x, y)$ "is a statement, not a computed truth value; whether it can be decided is a claim" (D:156, decided). The design also bans the word "property": a property of an element is a predicate, a property of a structure is a law at an interpretation or a predicate on interpretations (D:158, decided). This keeps every "property" in a form something can check.

### 2.2 Rules are not equations

A function's rules are tried in the order written, on arguments that have already been computed, and the first rule whose patterns match is the one that runs (D:134, D:1160, decided). Two consequences look small and are not.

The design's own case (D:138, decided): with rules `f(0) = 0` and `f(x) = 1`, reading both rules as equations gives `f(0) = 0` and `f(0) = 1`, so `0 = 1`. Read correctly, the second rule has no instance at 0, because the first rule already took it.

A second case from the same line: `discard(x) = unit`, read as an equation, would make `discard(loop())` equal to `unit`. But Loom is call by value: `discard(loop())` first runs `loop()`, which never returns, so `discard` is never reached.

> **Finer point.** The formal rule (D:136) makes "no earlier rule matches" a premise of using rule $i$. That is why the design keeps a separate notion of a *law* for equational reasoning: a law is asserted by a theory and becomes a claim to be checked, while a rule is operational. A normaliser that rewrites open terms must respect the same order. The design's case (D:1162, decided): with `f(zero) = one` and `f(n) = two`, a normaliser that rewrites `f(x)` to `two` makes `(x -> f(x))(zero)` give `two`, where `f(zero)` gives `one`. A rule applies to an open term only if no earlier rule could match an instance (D:1160, proposed).

### 2.3 Interpretations, and how laws become claims

An **interpretation** translates one theory into another, mapping each sort, constructor, operation and effect to something in the target while keeping the sorts lined up (D:270, decided). This one construct covers a lot. An instance of what other languages call a typeclass or trait, a fold, an effect handler and a compiler stage are all interpretations (D:277).

The important rule is what happens to laws. "Each law $\varphi$ of $T$ becomes a claim with statement $\hat\iota(\varphi)$: the law's statement, with the definitions it uses, carried through the map; never given by the map" (D:273, decided).

In plain words: writing "the integers under `+` are a monoid" proves nothing. It *creates an obligation*, the claim that `(a + b) + c = a + (b + c)` for integers, which needs its own evidence. The same law carried into 64-bit floating point creates a claim that is false. The design keeps the reason for the "never given by the map" clause as a case (D:274): "a map allowed to replace a law symbol directly could map it to true and thereby appear to settle its own obligation."

Proofs carried through an interpretation stay conditional. If a derivation $d$ proves $\psi$ from laws $\varphi_1, \dots, \varphi_n$, then the carried derivation is evidence for the carried $\psi$ *with the carried laws as assumptions* (D:273). An abstract theorem about monoids becomes a theorem about integers only once associativity at the integers is settled.

Choosing which interpretation applies is explicit. An instance is selected "by naming it, or by a default declared for a theory in a scope; two defaults that both apply are a refusal naming them" (D:277, decided).

> **Finer point.** Interpretations are theory morphisms, applied by substitution through the rules of defined symbols (D:270). Unlike typeclass coherence by global uniqueness, instances are named and defaults are declared per scope. As with an ambiguous-instance error, two defaults that both apply are a refusal naming both candidates, and the cache rule of section 7.7 makes a once-unique default that later becomes ambiguous rerun every check that relied on it. Whether an interpretation is "the same thing" as a record with the same carrier, operations and laws is open, with a slice 2 test that writes a monoid both ways (D:229).

### 2.4 Terms live in one content-addressed graph

A **term** is any expression: a program, a proof, a piece of data, a block of machine code. All terms live "in a shared graph with one node per identity" (D:218, decided). "A declared symbol is identified by its declaration, a defined symbol by its content, a term by its structure with binders made nameless" (D:218). Names are metadata, attached for people. Identity comes from content.

This is what lets one store hold programs, theorems and compiled artefacts side by side, and lets a claim point at exactly the thing it is about. Every value the evaluator builds is also a node: equal values other than sequences share one node (a sequence is one node by its name), and the evaluator's `same` tests node identity (D:1846, decided). Section 11 returns to this.

Identity is not permission to reuse. "[T]wo pieces of code being one node is never by that a reason to reuse a run" (D:218, working rule). `pair(work(), work())` runs `work` twice by definition, even though both arguments are one node in the graph (section 8.4).

A term can be handed over as data only by quotation, `quote(e)`, which is "fixed when the text is read. The run does not evaluate inside a quotation ... A value does not carry the term that produced it" (D:223, working rule). The first build refuses quotation altogether (D:223, decided).

> **Finer point.** This is hash-consing at the level of the whole store, with nameless binders (as with de Bruijn indices) and definitions identified by content, close in spirit to Unison's content-addressed code. Two refinements matter. When two hashes agree and both contents are in hand, the contents are compared, and a collision "is a refusal, never a merge". When only the hash is in hand, it is trusted by name that no collision occurred, and "No number is attached" (D:1601, decided). Identity across versions of a theory is open, with a test that changes one declaration in slice 2 and counts the claims that must be settled again (D:2909).

### 2.5 Effects carry the rest of the computation

An **effect** is anything a program does besides return a value: print, ask the host for input, ask for a choice. In most languages effects happen "on the side". In Loom an effect is an ordinary operation whose last argument is the **continuation**, the rest of the computation, which receives the effect's answer (D:140, proposed).

Write `out(b, k)` for "send the bytes `b`, then continue with `k`". The program does not *perform* output so much as hand a request and a "what to do next" to whoever handles it. A **handler** is just a set of rules for the effect, and handlers are interpretations of the effect's theory. Since effects take continuations, the order of effects is written into the term itself (D:140).

The reader of source text makes this so. Text with an effect inside an argument is turned into continuations, left to right (D:924). After that, no argument place of a call holds an effect directly. A *defined* symbol that performs an effect may still stand in an argument place: its effect is in its manifest and happens when that argument runs, left to right. "So two such calls side by side make their requests in the order written, and no build chooses" (D:140).

Slice 1, the first planned end-to-end slice, has one effect: output. "Its output sends bytes and the host replies 'done' carrying nothing" (D:142, decided). And "One request takes one admitted reply" (D:142, proposed).

> **Finer point.** This is the algebraic-effects-and-handlers model (as in Koka, Eff or OCaml 5), written in continuation-passing form in the core. Because the continuation is a bound argument, it has a declared multiplicity (section 3.2), and "Its multiplicity is owed by every interpretation of the effect: a handler is a rule, and clause (b) (§1.14) counts the continuation in it" (D:140). A handler that resumes twice is checked by the same counting rule as any function that calls a once-only callback twice. Two further rules are worth noting. "Different manifest symbols give no exchange" (D:1122, decided): two effects with different names do not commute by default (in algebraic-effect terms the theories are combined by sum, not tensor); swapping them needs a claim about the two at their selected interpretations. And for effects answered by the host, "nothing in the term can be counted and the declared multiplicity decides" (D:142, proposed); the host's compliance is one of "the declarations a build takes as true" (D:1606).

### 2.6 Open choices: `pick` and resolvers

Some programs allow several answers. "Return a shortest tour" may have several shortest tours. Loom states such freedom explicitly, with one effect: **`pick`** of the theory `Open`. It "takes a set $X$ and a continuation, which receives a member. $\mathsf{Open}$ has one law, owed by every resolver: the answer is in $X$. $X \neq \emptyset$ is a claim at each pick" (D:334, decided).

A **resolver** is whatever answers the pick. Formally it is an interpretation of `Open`, and "It may read its ordered parameters and nothing else": the set alone, the set and a seed, or the set and the pick's position in the run. "reading only the set gives one answer wherever the pick stands; reading the position does not" (D:339, decided). With no resolver named, the proposed default answers by the pick's position in the source, and the semantic part of the lock records the resolver and what it reads (D:339, proposed; section 9.5).

The design asks problems with several best answers to be stated with `pick` over the best answers, not by an order of search. Otherwise an algorithm that returns a different, equally good answer would count as wrong (D:2448). Section 14 has the four-city routing example.

Moving a pick past other code is not free. "Exchange is no law of $\mathsf{Open}$" (D:335, decided). The design's two cases (D:336):

- **Case (b):** "a step runs its continuation twice and joins the results; a pick from $\{0, 1\}$ before it gives $\langle 0, 0 \rangle$ or $\langle 1, 1 \rangle$, after it four outcomes."
- **Case (c):** "a step runs its continuation once inside a resolver answering 0; a pick before the step gives 0 or 1, moved inside it gives 0."

> **Finer point.** Under an unresolved pick, a term means its *set* of outcomes over every answer: $\mathrm{Out}(t) = \bigcup_\alpha \mathrm{Out}(t, \alpha)$ (D:1344). Without a further claim, a pick may be exchanged with another step only in that outcome-set reading, and only when neither uses the other's result, the step runs its continuation exactly once, and the move takes the pick neither into nor out of a handler's or resolver's scope (D:335). Any other exchange is a claim about that pair, and the exchange condition still needs its test. A pick leaves the manifest "by indifference" when every lawful answer gives the client the same observations (D:315, decided). Whether a random draw is a seeded pick is open. The design's first test is that "a fair coin against a constant must be refused; against its own negation, accepted with a matching of seeds" (D:340, open), and its Illustration notes that the coin at seed $s$ equals the negated coin at seed $1 - s$. That is probabilistic coupling.

### 2.7 Look-back: when a function sees how its argument was written

Normally a function sees only the *value* of its argument: `f(1 + 2)` and `f(3)` are the same call. A **look-back** sees "the term written at one argument place of one call, as the reader of text made it: outer symbol and parts, variables as variables" (D:234, proposed). It never follows a variable to its binding, never sees how a value was produced, and never sees the plan.

There are two uses. *Unseen* look-back uses the syntax only to choose a faster way to the same answer, as when `map(f, map(g, xs))` is fused into one pass. *Seen* look-back gives answers that depend on the syntax, like a function that asks whether its argument is a variable. For now, clients may rely on seen look-back only through explicit quotation at the call (D:244, decided).

Both are riskier than they look, and the design records the reasons as worked examples.

- **Fusion changes which failure you see.** Case (D:241): `xs` holds 0 then 1; $g(0) = 0$; $g(1)$ fails with payload $a$; $f(0)$ fails with payload $b \neq a$. "Two passes: $g(1)$ fails first, payload $a$. One pass: $f(g(0)) = f(0)$ fails first, payload $b$." So fusion is a law needing evidence, not a free rewrite.
- **Seeing syntax breaks substitution.** "`(x → is_variable(x))(3)` gives true, while its source-level beta contraction `is_variable(3)` gives false" (D:250, proposed).

> **Finer point.** A directed law such as map fusion may be used only where it is *yes* at the site and the moved code is quiet: "no effect, no open choice, no possible non-termination, no use-once consumption, no use-once result shared, run again or left unmade" (D:238, working rule). Otherwise it needs a two-run claim agreeing on requests, outcome and failure payload, consumption, who holds fresh results and values held at failure. "Calling an operation a functor or natural transformation licenses nothing" (D:238). The proposed order of widening (D:257-265) starts with commutation laws read off the rules of families that "never test an element, compare two elements, make a constant of the element sort, or apply an operation to an element", which is parametricity made operational. Its case shows why a check within one sort is not enough: a family that returns its argument when the element sort has one member, and the empty value otherwise, "does not commute with a map from a one-member sort to a two-member sort" (D:265). Declared look-back by the callee (form F2) is the fexpr problem, and the design keeps it as a working rule until its execution rule is accepted and four named tests pass (D:263).

### 2.8 The sample, line by line

DESIGN.md's sample section (§1.64) is in "invented Loom syntax and has not run" (D:428, open):

```
theory Monoid
  sort M
  op   (·) : M, M → M
  law  assoc : (a·b)·c = a·(b·c)

interpret Monoid in ℤ with M = ℤ, (·) = (+)          -- assoc: a claim at this instance

def total (xs : Seq ℤ) : ℤ = sum xs                     -- no entry from source (i): a function

represent ℤ in Machine.Word64 + Big as I64              -- a holding; a sum of two name sorts
  names   Small w, z where z = signed w
  names   Big b, z   where z = b
  reaches (+) = add_checked, (·) = mul_checked

represent Graph in Poly ℤ as Spectral                   -- not a holding
  names   p, g where p = charpoly (adjacency g)
  reaches edges = − coeff p 2

claim spectral_edges : ∀ g : Graph. edges g = − coeff (charpoly (adjacency g)) 2
```

- `theory Monoid ... law assoc`: one sort, one operation, one law and no rules, so nothing here computes.
- `interpret Monoid in ℤ`: by section 2.3, `assoc` becomes the claim that integer addition is associative, owed and not given.
- `def total`: "Merely being a function contributes no entry from source (i)" of the manifest (D:453, decided). Section 5 explains manifests.
- `represent ℤ in Machine.Word64 + Big`: the mathematical integers are *held* as either a machine word or a big number. `names Small w, z where z = signed w` says a small word stands for its signed value. `reaches (+) = add_checked` says machine addition with an overflow check does the work of `+` on these names. Section 6 explains names and trackers.
- `represent Graph in Poly ℤ as Spectral`: a graph is *named by* its characteristic polynomial, and the number of edges is read off one coefficient. This is not a holding: different graphs can share a characteristic polynomial, so one name stands for many graphs. That is fine for a client who only asks for the number of edges.
- `claim spectral_edges`: the claim that makes the edge tracker correct. Its proof "is still owed" (D:453).

> **Finer point.** The spectral example is the design's point in miniature. A representation need not be a data layout. It can be any structure, here an algebraic invariant, that answers every question the client can reach. The relation between names and values may be many-to-one, and correctness reduces to a claim (the coefficient identity) that a checker or prover must settle. Section 6 states this exactly.

## 3. Using a value exactly once

Some values stand for things that must not be duplicated or forgotten: an open file, a payment, a lock, a network connection, a promise to call someone back. Loom calls their sorts **use-once**. A use-once value may be neither copied nor silently dropped.

### 3.1 Use-once sorts and the data that holds them

A sort is use-once when its theory has no law to copy or to drop its values: "use-once, $\mathrm{uo}(A)$, means $T$ has no law to copy or to drop values of $A$" (D:144, proposed). Usage is a matter of which laws exist, not a special annotation on the value.

If a data sort has a constructor with a use-once field, the data sort must itself be declared use-once (D:144-146, proposed). If the declaration leaves the mark out, Loom refuses it and names the field. "Not taken: making such a sort use-once silently; ... a change to one field would change which client programs are legal without changing the line clients read" (D:148, decided).

The design's case shows what goes wrong without the rule (D:148, proposed): boxes not marked use-once, a rule `finish(Box(h), tag) = read(h)`, `b` bound to `Box(x)`, and the term `pair(finish(b, 0), finish(b, 1))`. "[W]ithout (A-Data) every clause passes and the run reads `x` twice."

### 3.2 Callbacks: once, or any number of times

Many operations take a function argument, a callback. Loom calls it a **bound argument** because it binds variables. Its signature must say how many times the operation calls it: $\mathbf{1}$ (exactly once) or $\boldsymbol{\omega}$ ("any", including zero). "The signature must state it; one that states none is refused, with no default" (D:132, proposed). The reason is the same as before: a default "would change which programs pass the use-once check without changing the line a reader sees".

$\mathbf{1}$ is a duty as well as a cap: "No run calls $b$ twice. A returning scope has called it once, or passed the duty on at a permitted parameter declared $\mathbf{1}$" (D:132). A run that never ends may leave the callback uncalled for ever, and a failed or stopped run keeps every outstanding duty and names what it holds. "None of this needs a proof that the run ends."

The design's case (D:166): `relay(h) = twice(h)`, with `h` declared called once. Without the counting rule it would pass, "and its run calls `h` twice."

> **Finer point.** The continuation of an effect is a bound argument too, so "called once" is the one-shot continuation discipline, enforced by the same counting rule that checks ordinary callbacks (section 2.5). Whether a parameter that is never called should get a third multiplicity, "none", is open, with a test (D:132).

### 3.3 How the check counts

The use-once check does not simulate runs. It counts **sites**, the places in the program text where a value occurs, scope by scope. A scope is "the body of a binder, the right-hand side of a rule, or a whole term" (D:162, decided). The rules, in brief:

- **(a)** A value must have exactly one site in the scope that makes it. Sites are counted along paths in the graph, so "a node reached along two paths gives each of its sites twice" (D:164, working rule). Case: "`g(d, d)`, `d = read(x)`: the node `read(x)` holds `x` at one position and runs twice, so `x` has two sites."
- **(b)** Each rule is its own scope, and a use-once pattern variable has exactly one site in it. "So a case analysis on a use-once value is written as rules taking it as an argument" (D:166, decided).
- **(c)** A function that captures a use-once value from outside becomes a use-once function itself (D:168, working rule).
- **(d)** "A use-once function may stand only where its taker calls it exactly once" (D:170, decided).
- **(e)** Every rule step and every compiler lowering must keep the observations and the consumption of each use-once value; changing either needs a licensing claim. "A value is copied only where its sort has a law to copy it" (D:172, working rule). This clause binds the compiler, not the programmer.

Consuming a use-once value "adds no entry to its manifest" (D:178, decided): usage is not an effect.

What the check promises is split by standing. "No run consumes a use-once value twice" is proposed; "A run that returns has consumed each such value or handed it on" is decided (D:182). It says nothing about endless runs: "`spin(h) = spin(h)` passes every clause without consuming `h`. Eventual consumption requires a separate termination claim" (D:182, proposed).

### 3.4 Stops are not drops

A run can end without returning in three ways: "a failure nothing answers, a stop for a resource, running out of fuel. A stop is no drop: the stopped run holds every use-once value it had not consumed ... and its outcome names them" (D:184, decided). Case (full check; D:184, proposed): "`pair(fail(e), read(x))` passes every clause and its run ends in a failure with `x` never consumed."

Who may pick up what a failed computation held? The design calls the two answers Outcome A and Outcome B. **Outcome B is chosen for now**: "A catcher may not reach into a failed part and take back what it held." It may return only if the failed part held nothing it could not drop, or handed it back openly; "otherwise the failure carries on, the values retained and named in the outcome" (D:188, decided). Outcome A, where a new trusted `take` operation would extract live values from the failed continuation, "is set aside for now" (D:192, decided). Its cost would be a new trusted operation in the reference run, and compiled code that knows the live slots at every failing call. DECISIONS.md lists the events that would reopen the choice, including "real programs show that unplanned failures while holding live values are common" and, at the latest, the slice 2 review (DECISIONS:148-160).

### 3.5 The first slice's narrower rule, and what it gets wrong

Until the full check has passed its test, slice 1 may use a narrower rule: clauses (a) and (b), plus refusing any function that consumes a use-once value from outside (D:209, decided). A proposed branch rule refuses a value made outside an `if` or `case` whose only site is inside one branch (D:209, proposed), because the other branch would drop it.

The check is meant to be sound (that no run consumes a use-once value twice is proposed, D:182, and the census below would test it) and is incomplete on purpose, and the design lists the right programs it is known to refuse: "a value consumed once in each of two branches passed as functions; a value used once and also handed to a function never called" (D:213, decided). The test owed before the full check is trusted is a census. Compare the check with what runs actually consume, over the whole language, "with data holding a use-once field, effects, and a value consumed once in each of two branches" (D:213, open), counting the right ones refused. Its two repeats, with `none` and with joint branch profiles, require zero wrong acceptances (D:213, decided; tests at D:2875-2877).

The narrower rule cannot outlive slice 1: "under it a use-once value cannot be used after an effect, everything after an effect being inside its continuation, and slice 2 brings effects" (D:209, proposed).

### 3.6 One mark now, perhaps two later

Through slice 1 there is one mark, exactly once (D:196, decided). The proposed direction splits it: **no-copy** (at most one site) and **no-drop** (at least one), with use-once meaning both (D:198-207, proposed). A theory could then supply a copy or finish *operation* in place of a law, and it would appear in the manifest. Some things must stay no-drop: "A Task must stay no-drop, or a deadlock can vanish" (D:207, proposed; unbuilt, tests unrun; section 8.6). The owner decides on the split before slice 2's interfaces are drafted (D:2676).

> **Finer point.** In type-theory terms, "use-once" is linear, the proposed split is affine (no-copy) plus relevant (no-drop), and the design locates the distinction in the *absence of laws* in a theory rather than in a modality on types. Three details are worth noticing. First, sites are counted on the graph with sharing taken into account: one node reached along two paths is two values, while one variable reached along two paths is one value with two sites (D:176, proposed). Second, a continuation that holds use-once state is itself use-once "whatever multiplicity the operation declares" (D:593, proposed), so the capturing context, not the effect's declaration, decides. The alternative, a ban by scope used alone, is discouraged: in the design's finite test fixture it "refused 87,196 of 92,176 right terms" (D:596). Third, the design keeps an explicit list of the right programs its check refuses, plus a census plan whose acceptance criterion is zero wrong acceptances with the loss counted.

## 4. Five facets instead of types

In most languages one annotation, the type, does several jobs at once. `u64` says which values exist (0 to $2^{64} - 1$), how they are stored (eight bytes), and that they may be copied freely. Changing one job drags the others along. Loom does not use the word "type". What it used to cover is split into five **facets**, "the dimensions of what that word used to cover" (D:385, decided for the word):

- **Meaning**: the sort, its theory, and what a model makes of it.
- **Effects**: what running does, shown in the manifest.
- **Usage**: whether a value may be copied or dropped.
- **Representation**: how a value is laid out and computed.
- **Evidence**: what is known about it, and what that rests on.

The five-way account is proposed (D:34, D:385). "The count stays five" is decided (D:385).

Theories stand in one of three positions to a term: "the term is stated in it (its meaning), leans on it (its manifest), or is represented in it. The compiler may change one without disturbing the others" (D:380, decided). And: "Whether a value may be copied or dropped belongs to its theory; what a permitted copy costs, to its representation" (D:380).

The facets are views, not independent dials. "[A] facet is a separately usable view ... each with its own check, not a part that can be changed alone" (D:393, proposed). Choosing a representation adds entries to the artefact's manifest, for example. [Ideas worth taking](IDEAS.md#2-no-types-five-facets) works through the integer sample facet by facet.

**The rejected sixth.** Three candidates were weighed. *Time* "is the strongest candidate for a sixth. It appears inside four of the five", and is treated across them (D:390, proposed). *Identity* is likewise treated across the five (proposed). *Distinction*, what a caller may learn across an interface, was not adopted as a facet (D:395, decided). It is a law about every pair of runs, stated in Meaning, with a declared home in the interface's contract and no check of its own.

> **Finer point.** The reason Distinction is not a facet is precise, and it is the information-flow "refinement paradox". Representation correctness matches each run of an implementation to *some* run of the meaning ($\forall\exists$). A guarantee that a secret does not affect what a caller sees is a law about *every pair* of runs ($\forall\forall$). The two "agree only where each run has one outcome" (D:395). The design's illustration: "$\mathrm{Out}(t(0)) = \mathrm{Out}(t(1)) = \{0, 1\}$ matches each run from one secret by some run from the other, while two runs, one from each secret, can return 0 and 1" (D:396). So noninterference cannot be a property each representation checks on its own; it has to be an every-pair law in the meaning, which inclusion then carries to every realization (D:395), so it needs no check of its own in each representation. Section 6.8 returns to this. The case for keeping five rests on the open question of which view specifies what an observer may learn (D:2857).

## 5. The manifest: what a term leans on

Every term has a **manifest**: the list of everything it leans on (D:282, decided). Think of a bill of materials that lists assumptions as well as parts. A **permission** is a bound on the manifest, and a build is refused if the manifest does not fit its bound.

### 5.1 Three sources of entries

Entries come from three sources (D:283-285, decided):

1. **What the term can reach**: "Declared operations, effects and laws reachable from $t$ through its arguments and the rules of defined symbols, less those a selected interpretation replaces." A recursive definition with no evidence that it ends is an entry, "possible non-termination". "Not taken: it is an assumption, settled never." So "may not terminate" is something a program *does*, not something it assumes.
2. **What it assumes, by name**: "every claim $t$ rests on that is settled never", such as an assumed sort membership, an unevidenced tracking claim, or an assumed claim that the run ends. "[A] program may run without assuming it ends" (D:284).
3. **What its evidence rests on**: "the build that ran, a decider or checker with what it assumes, the laws a derivation used" (D:285).

One account holds "effects, possible non-termination, open choices, axioms, unverified tools and the target machine" (D:293, decided). Each entry also records its role, whether the term *does*, *assumes* or *trusts* it, and when it acts: an entry for an effect of the term itself when the term runs or a bound argument is called; an entry for a settled claim at build, at load, once in a run, or at each evaluation (D:294). That role-and-timing rule is "in use" (decided) but "remains provisional pending its test" (D:294, working rule). Its fallback, "every entry counts as acting in the run", is "safe, less exact".

### 5.2 Meaning manifest and artefact manifest

The **meaning manifest** covers the term as written. The **artefact manifest** adds, for each representation the compiler chose, what its trackers and tracking claims lean on (D:288-289, decided). Choosing a representation can add to the artefact manifest but never changes the meaning manifest.

In slice 1 the default representation's tracking claim has no evidence: it is "settled never; hence the root manifest names the lowering and the backend" (D:288, decided). Under the proposed naming rule (D:328), a slice 1 program's root manifest would name the outside C compiler, assembler and linker, each with the hash of the bytes that ran; which compiler, and which bytes a hash covers, are not yet given.

The design's case for keeping the two apart (D:290): "an operation asks for a pure braid. One representation's tracking claim would settle the membership by two laws; a second leaves a test. Without this rule $\mathcal{M}_m$ changes with the representation."

A tool is named exactly: "A name is a name with the hash of the bytes that ran and a recipe rebuilding them to that hash" (D:328, proposed). That covers the reader, elaborator, evaluator, lowering, runtime, C compiler, assembler and linker.

### 5.3 The manifest as a polynomial

When a term can be settled in alternative ways, "alternative routes add, joint requirements multiply" (D:303, decided). The manifest is kept as a shared polynomial term, never expanded. Read in true and false, it answers whether a bound is met.

Read in costs, it gives an upper bound on the cost of settling everything. The design's case (D:311): for $(x + y)(x + z)$, with $x$ costing 5 and $y$, $z$ costing 3 each, "The cost reading picks $y$ and $z$: 6. Settling $x$ once: 5." The cost reading charges each occurrence, so it is only an upper bound when one settlement serves two places. Finding the true cheapest route "is a search (it contains cheapest cover)" (D:310, proposed).

An entry leaves the manifest in two ways (D:315, decided): "By answer: an interpretation supplies the symbol and its claims are yes. By indifference: every lawful answer gives the client the same observations."

### 5.4 The first slice's bound

The slice 1 bound permits "one output operation reached through Ask; possible non-termination; compiled stops for memory and for the stack ... recorded as stopped for a resource, never as agreement. It permits no open choice (`pick`)" (D:298, decided). It admits the failure of a call no rule matches. Every rule-defined symbol that reaches itself again is listed as possible non-termination (an evaluated one only when it is not total by its syntax), which "changes what a manifest prints, not which programs are admitted" (D:325, proposed).

> **Finer point.** One manifest unifies three things usually kept apart: an effect row, an axiom footprint (compare Lean's `#print axioms`), and the trusted computing base. Each entry is typed by role, so a strict build can refuse anything that rests on an assumption, while still running code that merely *does* output. Two finer rules: a membership claim settled by a guard is settled "at each evaluation", "whose failure is then an outcome of the meaning" (D:289); and "Two branches of a run are not routes: what either reaches is required" (D:303, proposed), so a conditional does not make an effect optional in the manifest.

## 6. Representations and the tracking claim

This is the technical heart of the design. Everything a compiler or an optimizer does to make code faster, Loom treats as choosing a **representation**, and every representation comes with one claim that says it is correct.

### 6.1 Names and trackers

A representation replaces the values of a sort with **names**: cheaper or more convenient stand-ins. For each operation the client can reach, a **tracker** does that operation's work on names instead of values (D:344-352, decided).

A familiar example *(this page's example)*: hold the mathematical integers as 64-bit machine words when they fit. The words are names, and checked machine addition is the tracker for `+`. A less familiar one is from the sample: a graph's characteristic polynomial is a name for the graph, and reading one coefficient (the degree-2 coefficient, negated) is the tracker for "how many edges?" (section 2.8; D:446-450; its claim's proof is still owed, D:453).

Formally a representation is $\rho = (N, \mathrm{names}, \Sigma, \{\tilde f\}, \mathit{form}, \mathit{opt})$ (D:345-352, decided):

- $N$ is the sort of names, in some target theory;
- $\mathrm{names}(n, v)$ is "a relation between names and values", stated as a term: "name $n$ stands for value $v$" (D:513);
- $\Sigma$ is the set of operations the client can reach, which at a module boundary each carry a declared manifest bound ("a client relies on the bound only");
- $\tilde f$ is the tracker for each $f$ in $\Sigma$;
- *form* is forward or backward (section 6.3);
- *opt* holds optional resolution and width claims where one name stands for many values (section 6.6).

The relation may go both ways: "$\mathrm{names}$ is a relation, not a map: a name may stand for several values, a value may have several names" (D:354, proposed).

One subtle rule: "A client's reading of a name's identity, hash, bytes, or the name itself as data is an operation on the hidden sort and needs a tracker like any other" (D:357, decided). If a client could look at the raw name, two names for the same value could give different answers, and the representation would no longer be invisible.

### 6.2 One construct for many jobs

The same construct covers things compilers usually treat as unrelated (D:359-372 and D:375, decided):

| What it is | Target | How names relate to values |
|---|---|---|
| A holding (a data layout) | a machine theory | each name stands for one value |
| An analysis (such as interval analysis) | a lattice or enclosures | each name stands for a set of values |
| An invariant or quotient, an embedding | any theory (for an embedding, or another model) | each value has a name |
| An approximate fit | a geometry | within a distance bound |
| A late choice | any theory | the name stands for a set of values still to be chosen among |
| Code for one term | a machine theory | running the code; "A check for one program is the relation for one pair" |
| A set given by a predicate | a test, an enumeration, a generator, a constraint | each answers some of member, enumerate, count and pick |
| Another algorithm | the same theory | "Equality: the names are the values themselves" |

Two further sentences from the same passage do a lot of work: "A partial holding with a fallback is a total holding into a sum of name sorts; a guard is the case analysis inside a tracker" (D:375, decided). The integer sample (`Word64 + Big`) is exactly this. And "Turning a predicate into an enumeration is solving, done by a proposer under a budget."

> **Finer point.** Compilation itself is a representation in this table: "Code for one term" relates the machine code to the term, and checking one compiled program is the relation at one pair. That puts translation validation, abstract interpretation and data refinement under one definition, with one correctness claim (next).

### 6.3 The tracking claim

The tracking claim says that whatever the trackers produce, the meaning allows (D:516-520, decided):

$$\forall \tilde o \in \mathrm{Out}(\tilde t).\ \exists o \in \mathrm{Out}(t).\ \tilde o \sim o$$

Read it as: "every outcome on names matches a permitted meaning outcome under the stated relation." Here $\mathrm{Out}(t)$ is the set of outcomes the meaning of $t$ allows, $\tilde t$ is $t$ run on names, and $\sim$ is "related": the names relation at hidden sorts, and plain equality at sorts the client can read. "The claim does not say the two have the same outcomes" (D:520).

That last sentence is the important one. When the meaning allows several outcomes, a tracker may produce fewer of them, even just one, but never one outside the set. The design's case (D:523): "$\mathrm{Out}(t) = \{0, 1\}$ is tracked by a tracker that always gives 0, and by one that always gives 1. Changing between them changes what a client sees." That is why such a choice must be recorded in the lock (section 9.5).

Inclusion carries possibilities, not probabilities (D:828, decided): a program that promises a law owes that law as a claim of its own. Conversely, on an infinite carrier an equal law does not give inclusion, so "a program that draws owes both" (D:521, proposed). The design's illustration (D:522) shows the converse: "the meaning draws $x$ uniformly from $[0,1]$ and returns it; a tracker that returns 2 when $x = 0$ and $x$ otherwise has the same law, and 2 is no outcome of the meaning."

### 6.4 Forward and backward

There are two ways to show a tracker is right, and a representation must pick one (D:531-534, decided).

- **Forward, "the world chooses the value"** (D:546-557). A name stands for one or more values, and everything said about the name holds for each of them. "Layouts, analyses, invariants and quotients take this form." The step clause, in words: if $n$ names $v$ and the tracker steps $n$ to $n'$ with observation $\tilde o$, then the meaning can step $v$ to some $w$ with a related observation, and $n'$ names $w$.
- **Backward, "the realiser chooses the value"** (D:559-571). A name stands for values *still to be chosen among*. "An implementation that settles a choice later than its specification takes this form." Every step on names must be explained by some earlier choice. The existence of that earlier value "is discharged by a witness term that a proposer supplies and the kernel checks" (D:564, decided).

"Mixing forms is unsound" (D:532). The design's counterexample (D:534, decided): two sorts $F$ (forward) and $B$ (backward), each with values 0 and 1 and a single name standing for both. `make` gives $\langle 0, 0 \rangle$ or $\langle 1, 1 \rangle$; `test(x, y)` asks whether $x = y$, and its tracker answers false. "Checking the two components under separate quantifiers admits that answer, yet `test(make())` is true in the meaning and false on names." A representation that fits neither form alone may be written as a chain of links, each in one form, and is kept as a chain (D:534, decided).

The design's illustration of a chain (D:534): the meaning's `init()` picks a bit $b$ and holds $(b, 0)$; `inc` adds 1 to the counter $c$; `par` returns $c \bmod 2$; `reveal` returns $b$. The implementation keeps only $c \bmod 2$ and draws $b$ at the first `reveal`. Forward alone fails at `reveal`, because the start fixed the bit and the tracker may draw the other. Backward alone fails at the second `inc`, which comes back to the name `init` gave (the implementation keeps only $c \bmod 2$): that name stands for some $(b, 0)$, and `inc` never gives $c = 0$. A backward link followed by a forward link passes.

**Finite names for endless runs.** A backward name must stand for at least one value, and, "To cover a run without end", for finitely many (D:562, decided). The design's case shows why (D:571): "the meaning picks a natural number, and `tick` counts it down, printing `a` until it prints `stop`. One name $n$ stands for every natural ... and its tracker prints `a` for ever. Without finiteness B0 to B3 all pass, every run of the meaning ends, and the run on names does not." Each finite stretch of the endless run is explained by a large enough starting number, but no single number explains the whole run.

> **Finer point.** These are forward and backward simulations in the sense of data refinement (He, Hoare and Sanders; Lynch and Vaandrager), with the abstraction *relation* rather than function, the image-finiteness condition for backward simulation on infinite runs, and the known fact that each form alone is incomplete while chains of the two suffice. Two Loom-specific clauses are worth noting. B3 makes the hidden sort use-once for the client in backward form, because a copied backward name could settle the deferred choice two ways (D:565; the case at D:597 shows two reads giving $\langle 0, 0\rangle$ or $\langle 1, 1\rangle$ when the returned name is handed on, but all four pairs when the old name is used twice). And a step compares *whole configurations*, including relations among live hidden values (D:574, decided); "No live use-once value is dropped and no state is copied" (D:574, working rule).

### 6.5 State, continuations and effects

The clauses so far are for operations that return. "Five more cover those that may not" (D:615, decided): for operations that take a continuation, fail, run out of a resource, take one-sided steps or do not end. The central rule, B-Cont, says that a tracker applied to a continuation is related to the operation applied to the original continuation if the continuations are related on related inputs. Runs are then compared whole: for each run on names there must be a run of the meaning "with $\mathrm{obs}(\tilde r) = \mathrm{obs}(r)$ in order, then related results or the same failure, and the same consumption of each use-once value. Runs are compared as wholes: related results of $K$ say nothing of how often it ran, or of what it captured". The design adopts this comparison (D:619, decided); the general clause is open (D:621).

The case (D:620): "a handler that resumes twice, or never, is handed the same continuation as one that resumes once, and the three runs print different things." Comparing results alone would miss the difference.

Mutable state is treated as an effect, a store whose handler threads the state. Where the hidden state sits behind such an effect, "the effect's order threads the name, and the client copies a reference, not the name" (D:582). A continuation that captures the store's state is use-once in whichever rule receives it (D:593, proposed), and where nothing can be counted, the declaration decides (D:601-604).

**Failure and resources.** "A failure is an observed result. Where $f$ fails, $\tilde f$ fails, with payloads related as results are ... $\tilde f$ does not return where $f$ fails, and adds no failure of its own except by the resource clause" (D:624, decided). The general resource clause, "the same outcome, or the realiser stops where the meaning does not", is open (D:629). Only slice 1's memory and stack stops are decided (D:630-631), and they are covered in section 8.5.

### 6.6 Lax representations

A **lax** representation answers a question with a set guaranteed to contain the true answer, such as an interval, of stated width. It is still exact inclusion, not approximate correctness: "In a lax representation it may instead mean $o \in \tilde o$, the tracker's answer being a set of stated width" (D:539, decided). Two optional claims go with it: *resolution* (for any value and any $\varepsilon$ there is a name for it of width at most $\varepsilon$) and *width* (a bound on how much each tracker widens its answer). "A representation whose resolution claim is no is refused such a request before it runs" (D:609, decided).

The illustration (D:609): intervals "$[1,2]$ and $[1/2,3/2]$ both have width 1. Their reciprocal images are $[1/2,1]$ and $[2/3,2]$, of widths $1/2$ and $4/3$. More generally, the image of $[a,a+1]$ has width $1/(a(a+1))$, unbounded as $a$ tends to zero from above." So for reciprocal on all positive intervals, no bound that depends on input width alone holds; such a bound "can hold on domains bounded away from zero" (D:609).

### 6.7 Interfaces: what a caller may learn

A **boundary** is an exported interface. What does a caller observe across it? "By default it is public behaviour: the returned values, the visible stops, the public actions, and the state a later call can read. Exact metering, the meter's readings, is observed only where a boundary opts in, one boundary at a time" (D:643, decided).

Budgets appear in every interface in one format. Each limit has a published finite value or default, or the caller must supply it. "$0$ is a valid grant on either axis." "There is no implicit unlimited grant, conversion from one axis to the other, or machine-derived default" (D:654, decided). "An inner call can only tighten the work and construction allowances its caller has left" (D:656, decided). The two axes, work and construction, are explained in section 11.

Hiding the meter does not hide cost. The design's case (D:666, proposed): "a provider whose cost depends on a hidden bit, three steps at one value and five at the other, with the same result at both. Under a limit of three or four steps one run returns and the other stops." So replacing an implementation by a faster one can change what callers see at a limit. The rule (D:667, decided, the owner's choice): "By default a replacement must give equal public observations to every permitted caller at the same fuel limit". A boundary whose callers explicitly opt in to **directional progress** "may let a cheaper version finish where the old one stopped, never the reverse".

**Secrets.** A caller's guarantee about what may be learned, such as *the secret does not affect the output*, is stated as one public law in the boundary's contract, earned "by a direct proof of the law, or by a checked access restriction" (D:672, decided). The law compares every pair of runs from starts the contract relates (its start relation $R$), at each shared choice, under the boundary's observer (D:673-677).

The design's worked boundary (D:691-704, proposed; "the numbers checked by a finite program"): a counter that starts at zero, with updates `tick` (add one) and `double`, and the question `div3`, which "says whether the number is divisible by three". The meaning keeps a number modulo 6. The public law: "two counters whose numbers agree modulo three give the same answers to div3 after any sequence of updates. That law is what lets the provider keep three states in place of six." Now add the question `even`. The numbers 1 and 4 agree modulo 3 but differ in parity, so "no provider of this meaning earns that law", and all six states are needed again.

> **Finer point.** The design separates two kinds of two-run claim and does not let one stand in for the other: "every pair of runs, which inclusion carries (§3.3), or each run of one side by some run of the other, which it does not carry. ... A caller's guarantee across separately compiled boundaries is of the every-pair kind. Representation correctness is of the each-by-some kind" (D:682, decided). Inclusion preserves $\forall\forall$ properties because $\mathrm{obs}_b(\tilde r_1) = \mathrm{obs}_b(r_1) = \mathrm{obs}_b(r_2) = \mathrm{obs}_b(\tilde r_2)$, but not equality of outcome sets ($\forall\exists$ in both directions). The design's case (D:528, decided): $\mathrm{Out}(t(z)) = \{0, 1\}$ for $z \in \{0, 1\}$ is correctly tracked by $\mathrm{Out}(\tilde t(z)) = \{z\}$, a tracker that leaks the secret. Possibilistic noninterference is not preserved by refinement, and Loom builds the fix into the definitions. Whether one theorem can cover both kinds is deferred (D:2783).

### 6.8 Gauge and loss

[The front page](../design/FRONT-PAGE.md) gives two informal words for how names and values fail to match one to one. They are explanatory words with no standing in DESIGN.md.

- **Gauge** is several names for one value. That is harmless as long as every question the client can reach gives the same answer for each of them. This is why reading a name's bytes needs a tracker (section 6.1).
- **Loss** is several values under one name. That is harmless as long as no reachable question or update needs to tell them apart.

To show that a representation has lost too much, exhibit values that share a name and need different answers. A refutation names the representation, the scope, the question and the whole set of admitted answers, and checks that no admitted answer is right for all the values (D:758-765, decided). The design's case: "two braids with one name and traces 0 and 2. The no rests on two runs that give the name, two that give the traces, and the comparison $0 \neq 2$."

When is a pair enough? When each value has one right answer, or when the right answers form intervals of certain kinds (D:767-774, decided). Otherwise a pair may not suffice. The design's case (D:780, proposed): "three disks of radius 1.1 at the corners of a triangle of side 2 meet in pairs and not all three. No pair refutes, and three values do."

[Ideas worth taking](IDEAS.md#5-gauge-and-loss-what-a-cheaper-representation-must-remember) works through the front page's tray example, and section 14 covers "coarsest" and "cheapest" representations.

> **Finer point.** The disks case is Helly's theorem at work: convex sets on a line have Helly number 2, which is why pairs suffice for intervals, and in the plane the number is 3, which the disks show is needed. The design gives sufficient conditions for a pair (one right answer; intervals in an ordered space with finitely many values; closed real intervals with at least one bounded) and leaves other kinds to a checked theorem.

## 7. Knowing things: claims, evidence and the store

### 7.1 The claim record

"Every fact in the store is a claim, and a claim never says more than its statement" (D:711, decided). A claim has these fields (D:712-722):

- **Statement**: what is claimed. "Its scope is part of what it says."
- **Status**: *yes*, *no*, *unknown* or *conflict*. "A reading, not stored."
- **Evidence**: "a derivation; a run record (program, input, output, step bound, the build that ran it); a counterexample, which may be a set of values".
- **Assumptions**: "The claims the evidence used and did not discharge. Evidence with assumptions is a rule."
- **Manifest**: what the evidence leans on (section 5).
- **Settled**: when it is settled: "at build, at load, once in a run, at each evaluation of its site, or never".
- **Notes**: "A note is not evidence, and no licence can cite one."

### 7.2 Status is read, never stored

"Evidence is never changed or removed" (D:726, decided). Status is computed from the evidence when asked, as a function of the statement, the site where it is used, the bound, and the current state of the store (D:728).

Reading one piece of evidence goes in a fixed order (D:745-753, decided). Its assumptions are read first, at the site:

1. if any assumption reads *no*, this evidence gives nothing ("Nothing is named as missing");
2. otherwise, if any reads *conflict*, it gives nothing and the conflict is reported;
3. otherwise, if any reads *unknown*, it gives *unknown*, naming each missing assumption;
4. otherwise it gives *yes* (if it supports the claim) or *no* (if it refutes it).

Several pieces of evidence combine simply: "a yes from one and a no from another is a conflict; a yes with no no is yes; a no with no yes is no; where no piece gives yes or no the reading is unknown."

"A conflict licenses nothing. Its message gives both pieces of evidence with their manifests and does not say which is at fault: something one of them rests on, in its manifest or in the trusted base, is false" (D:730, decided). The design's case (D:731): "evidence for $P$ licenses a plan, and evidence against $P$ arrives later. The hash of the first is unchanged, the old build still replays, and a new build reports the conflict."

**Circular support gives nothing.** "A positive reading needs finite, grounded support." If following a chain of support would revisit the same claim at the same site, under the same bound and store state, "that chain supplies no support from itself. This gives nothing from that route, not a no for the claim" (D:753). The illustration: "with only '$P$ if $Q$' and '$Q$ if $P$' as evidence ... both read unknown; a separate proof of $Q$ then grounds $P$."

"A conclusion that is no, with every other assumption yes, makes the remaining assumption no" (D:756, decided). That is how counterexamples propagate back to assumptions.

> **Finer point.** The four values line up with Belnap's four-valued logic (true, false, neither, both), and the append-only evidence with truth-maintenance systems. Support must be well founded, as in justification-based truth maintenance, so mutually supporting assumptions stay *unknown* rather than bootstrapping each other to *yes*. The departures are deliberate. *Both* is not a usable value: a conflict "licenses nothing" and names no culprit. And the order in step 1-3 matters: an assumption that reads *no* defeats the evidence silently, before any conflict among the others is reported.

### 7.3 Scope, exhaustion and kinds of knowledge

A claim's scope is part of its statement. For a universal claim, a *yes* passes to subsets of its scope and a *no* to supersets; it is the other way round for an existential (D:740, decided). Running every case counts for the whole sort only with a **covering fact**: the sort is declared finite, it is declared as data, or a claim proves the enumeration misses nothing. "Without one the result is a yes for the enumerated set, by name" (D:741, decided).

"Kinds are not ranks" (D:784, decided): "Proved for every input, computed exactly for one object, held on an enumerated set, and estimated differ in statement and in evidence. They are not points on one scale." No claim carries a confidence score (D:828, decided).

An unknown claim with a runtime test becomes a **guard**, settled "at each evaluation of its site". An unknown claim with no test "is settled never, and shows in the manifest" (D:783, decided).

### 7.4 What a run shows, and what a use must assume

A run of a checker settles that the checker returned *yes*. It does not settle the statement the checker was checking. The design's illustration (D:796): "a checker that always returns yes establishes, even on a false $P$, the row 1 fact that it returned yes; $P$ itself needs the checker's soundness."

The table of what a use must assume has four rows. How a use's assumptions are read is a working rule (D:787). Rows 1 and 4 "are approved for the distinction between the checker’s answer and the statement checked" (D:796, decided), and until the foundation of slice 4 names a core, "only rows 1 and 4 are used" (D:800, decided):

| Row | Statement | A use must assume |
|---|---|---|
| 1 | $f(v) = w$ by running it; "That a checker returned yes on $P$" | "The build, and nothing else" |
| 4 | any other claim, including "$P$ itself, where a checker returned yes" | "The laws the manifest names" |

Section 10.3 states this as the rules Eval and Reflect.

### 7.5 Some guards may never be assumed away

Most guards may be removed by a claim assumed by name, if the bound allows it and the assumption goes into the lock. One kind may not. "A machine theory marks the conditions its own model depends on, such as an index inside its array. A claim that discharges one must be yes, or be tested at each evaluation. It may not be settled never, whatever the bound admits: one false assumption there could corrupt the memory that every run record rests on" (D:803, decided).

The first build has one closed list of nine **trusted obligations** that remain as trust "where the available checks do not establish them", such as "Absence of undefined behaviour in printed C" and "Correct translation of printed code to the machine program" (D:805-820, decided, the owner's choice). A testable part of any of them still requires its check (D:820). Each stands in the artefact manifest as trusted. "It is not a yes, and is not an assumption ... It removes no available guard." The design adds that this classification "does not qualify the build or prove memory safety".

### 7.6 Chance

"No claim carries a confidence. Chance may be what a statement is about" (D:828, decided). Randomness is allowed for proposers, resolvers, test generators and samplers "if its program and its seed are recorded. What it returns counts only by the check then run on it. A search that finds nothing reports unknown. A seed fixes one run and is evidence of no law" (D:829, decided).

The only approved probabilistic claim has the form $\Pr_{x \sim \mathcal{D}}[E(x)] \le \delta$, "settled by a derivation that covers every step from the draw to the statement". Using the conclusion drawn from a sample rests on one named assumption, settled never: "that the recorded draw was not a bad one" (D:833, decided). Machine-model conditions may never rest on it. A score, such as a code length, a cost or an estimate, "is a note recorded with its method ... It orders proposals inside a set that exact checks have already fixed" (D:836, decided).

### 7.7 The store and its queries

"The store is one graph, addressed by content. It holds terms, theories, interpretations, representations, claims, evidence, notes and built artefacts" (D:856, decided). Anything may add a term, a proposal or a note. A run record is evidence relative to the build it names "until the evaluator replays it" (D:856, decided), and, until record binding is specified, "a build relies only on runs it made or replayed itself" (D:857, proposed).

**Caching checks, including absences.** "A check is cached under the triple (checking program, $\kappa$, $Q$), where $\kappa$ is the claim and $Q$ records every question the check put to the store with the hash of each answer, including the answer that nothing was there. It is reused only while every question in $Q$ still has the same answer. So a new declaration that makes a once-unique default ambiguous reruns the checks that asked" (D:862, decided, "not run").

**Who may answer what.** Kernel programs answer questions that can *license* a build: a term's manifest, a claim's status at a site, what a term reaches, candidate representations clause by clause, scope membership (D:866-882, decided). Proposers answer questions whose answers license nothing by themselves: the cheapest route ("No. The checks do"), which unknown claims would achieve a goal ("An answer is a proposal"), candidate theories ("A candidate is a note"); and for a value satisfying a predicate, the membership evidence returned with it can license ("The evidence does").

**Explaining a refusal.** When a build is refused, the store can say which unknown claims, if settled, would lift the refusal. It reads off the manifest polynomial. The illustration (D:893): routes $(a, b)$ and $(c, d)$ give $ab + cd$; the wrong expansion $(a + c)(b + d)$ would add the spurious routes $ad$ and $cb$. "A refusal says what would lift it" (D:895).

> **Finer point.** The cache key with negative answers is what incremental build systems call tracking negative dependencies. A check that relied on "there is exactly one default instance" must be invalidated when a second default appears: no term it read was edited, but the store's answer to a question it asked has changed. The lock (section 9.5) records the same query-answer pairs for every evidence reading, so a rebuild replays the same reading, and a later reading at a newer store state is a new reading that may be a conflict. The proposer/kernel split is the LCF discipline applied to every kind of search, from solvers to the SRE, and §5.7-5.8 extend it to hypothesis search: the kept set of hypotheses in a declared language is "one note, with one exact claim", and "A score orders members inside the set and never decides membership" (D:902-913, proposed). That is version-space learning with the version space as the claim.

## 8. From text to a run

### 8.1 Five stages, each ending in claims

A Loom program passes through five stages, "each ending in claims written to the store" (D:922; the design calls this pipeline "retained", and no tag of its own covers the sentence). The manifest is checked against the bound twice: "before representations are chosen and again after" (D:922, decided).

1. **Read**: text becomes a tree and then a graph. "The tree is kept for messages and formatting only. Text with an effect inside an argument becomes continuations, left to right" (D:924).
2. **Mean**: sort membership, laws at interpretations, the use-once check. "A claim that cannot be settled is recorded unknown, with when it could be" (D:925).
3. **Manifest**: compute the meaning manifest and check it against the bound. "A failure here is final" (D:926).
4. **Represent**: choose representations under the bound, reading each licence at its site. "A claim to be settled at evaluation becomes a guard." The artefact manifest is checked against the bound again (D:927).
5. **Emit**: produce bytes, "which the machine theory's own decoder decodes and compares" (D:928).

Three separate links connect source and machine (D:931, decided). Decoding shows that the bytes are the chosen machine program. That the machine program does what the term says is the tracking claim. That the bytes loaded are those bytes is checked at load.

In slice 1 there is no planner. Represent "is the plain path's fixed step ... each sort at its default representation, every guard in place (§10.1). Nothing is chosen, so no licence is read; the default's tracking claim is settled never, hence the lowering and the backend stand in the root manifest by name" (D:942, proposed).

### 8.2 Admission: what is accepted

**Admission** is Loom's checking phase, the part other languages call type checking. Admission accepts or refuses a program (D:949), but the claims it rests on read one of four ways (yes, no, unknown, conflict), not just yes or no.

**Membership by identity, never "no".** When an argument is passed, admission asks whether it is a member of the parameter's sort. In slice 1 the only automatic *yes* is that the two sorts are literally the same node of the graph. "From $A' \not\equiv A$ nothing follows: never no by that" (D:1014). An unknown membership with a test becomes a guard; with no test, the program is refused (D:1016-1017, decided). Assuming a membership by name is refused in slice 1 and switched on only in slice 2, with permission controls (D:1019, decided).

So "a sort at `2 + 2` and the same sort at `4` are two nodes, and the membership is unknown, never no by that" (D:1097, proposed). Index terms are compared as written and never run at admission, because each run "would need fuel and an allowance, and an index term that does not end would need an outcome."

**A membership guard has no slower branch.** "Where its test fails the run fails, and that failure is an effect in the meaning manifest" (D:1016). Guards run after all of a call's arguments are obtained, "membership guards in parameter order, then condition tests in the order written (§7.9), then $f(\vec v)$. The first guard to reject is the rejection reported" (D:1024, decided). Every build prints the guards it inserted, with the call, the test and how the test is charged (D:1022, decided).

**Literals are admitted by a claim, usually settled by running a check.** A literal such as `42` is a member of a sort only by a claim: settled by a run of the sort's literal check, a program in the evaluator's language, within a fixed fuel allowance, or, for a sort declared finite, by the values the sort lists (D:989-995). "A check that runs out of fuel leaves the membership unknown, and the literal is refused" (D:994, decided). In slice 1 that allowance is fixed with the bound, "the same for every host and run, stated apart from execution fuel" (D:997, decided), so the host's execution budget is not this check's fuel limit. That alone does not make whole-program admission identical across hosts: the other admission conditions must also match (D:997, proposed). The design's cases (D:1007, decided): "a literal that says it is a vector of length 4 and holds three numbers. A sort declared finite with $V_A = \{0, 1\}$ and a check that also passes 2." The proposed reading is that the given values decide, so 2 is no literal of that sort (D:1005, proposed).

**Conditions on calls, not subset sorts.** A signature may carry conditions, such as "the divisor is not zero", each a claim at the call. "A statement is not a test" (D:1044). "No sort is made by a condition: the argument keeps its sort, and the claim is about the call" (D:1061, decided). The rejected alternative was a separate parameter sort cut out by a predicate, with a conversion at each call (D:1066). The design's subtle point (D:1063, proposed), with its illustration: "the test $x > 0$ for the condition $x \ge 0$; at $x = 0$ the condition holds and the test rejects." Proving the condition does not prove the test can be removed, because the test's failure is itself observable.

**Arithmetic is ordinary code.** The numbers, bytes and arrays of the standard theories are defined in the evaluator's language, "so no native tool stands in the meaning manifest of arithmetic" (D:1027, proposed). "The label on a result is not evidence. A build that runs a definition by other code than the evaluator owes that the two agree" (D:1029; the paragraph has no tag of its own, and the next tag, at D:1035, is decided). Such definitions may not take or return use-once values. The case (D:1041, decided): "an evaluated definition that puts one incoming value into both fields of a pair. Each field has the right sort and one value has become two."

> **Finer point.** Admission separates generating obligations from discharging them. An obligation generator emits one membership per argument of each application, per rule right-hand side, per bound-argument body and per literal, and "does not settle what it emits" (D:1075, proposed); anyone may run `same` or a literal check and submit the record, and "A build relies only on runs it made or replayed". The statements of slice 1 form a tiny theory of their own, with five constructors (`member`, `literal`, `fits`, `once`, `gives`) and no laws or rules; "Adding a constructor is a change to the theory a build ships and to its hash" (D:1103-1114, proposed). The membership rule is a deliberately weak, purely syntactic conversion, with no definitional equality, made safe by "never no by that": everything it cannot decide becomes a guard or a refusal.

### 8.3 The reference run

"The reference run is a program for the evaluator, called `step`. It is call by value: the arguments of an operation run before it, left to right" (D:1128). Its rules are few (D:1137). G-Ctx steps inside an evaluation context. G-Rule applies the first rule whose patterns match the obtained values. G-Ask handles an operation with a continuation: the run stops with $\mathsf{asked}(f(\vec v), E[k(-)])$, handing the request and the whole saved continuation to whoever answers it.

"This fixes what the reference does. The compiled program must agree with it (§8.10), and each slice checks that agreement on generated inputs (not run)" (D:1139, decided). The "(not run)" is the design's own: the generated-input check is required and has not been run.

The run's state and outcomes, abridged (D:1196-1201; the paired-allowance and primary-axis fields are proposed, D:1203):

```
state   ::= { control; frames; handlers; next activation: a count; next name: a count;
              allowance: meter profile and its remaining grant; consumed: a count for each use-once value }
outcome ::= returned(value) | failed(payload, held) | asked(request, continuation)
          | out of fuel(primary axis, held) | stopped(resource, held)   -- the latter is a permitted compiled stop
```

`held` names the use-once values the run had and did not consume (D:1203). Every report identifies its subject and phase and links to any enclosing run (D:1205, decided). Reports also distinguish a refusal, a stopped build attempt, an ordinary result such as `none`, a failure and fuel exhaustion (D:1205; this sentence follows the tag, and the next tag, at D:1211, is `[proposed]`).

**Answering a request** (D:1216-1223). A host reply is admitted like any other value, before the run resumes, "and one request takes one admitted reply" (decided). Checking a reply transfers no ownership (decided). If the reply is refused, "The run remains $\mathsf{asked}(\mathit{rq}, E)$ ... the host may answer again or end the run" (decided). A request the host never answers "remains recorded as $\mathsf{asked}(\mathit{rq}, E)$, waiting; for comparison it shows neither agreement nor disagreement" (D:1250, decided).

### 8.4 When code may be shared, moved or dropped

The rules for sharing results and moving code are cautious by the owner's choice.

**Reuse.** "An argument runs each time the operation that holds it runs" (D:1142, working rule). An already obtained result may be reused only if the term makes nothing new, has no effect or open choice, consumes nothing use-once ("read from what its run does, not from its free variables: `read(K())` has none, and consumes"), has a copyable result, and neither it nor anything it can call reads or writes a sequence (D:1146-1150, decided). The design's cases (D:1154, working rule): "`pair(work(), work())` with `work` costly is two runs by the definition, and one where the run reuses. `pair(K(), K())` with `K` a producer of a use-once value is never reused: one result would stand at two places." A writer who wants one run of a costly term names it (D:1157, working rule).

**Moving and dropping.** The planner may move, share or drop only **quiet** code: no effect, no open choice, no possible non-termination, no use-once consumption, no sequence access (D:1165-1169, decided). And evidence does not travel with the code: "Evidence that justifies the move, or that lets a guard be left out, is read again at the new site (§4.5, §4.2) and must be yes there." "A claim that is yes because a test passed is yes only for the same values, in a state the test still describes, at places the test comes before on every path" (D:1179-1184; the list has no tag of its own, and the sentence after it, D:1186, is decided).

The design's case (D:1188, decided): "an exact division under a test that its divisor is not zero. Inside the branch the claim on the divisor is yes, and the division's manifest holds no effect. Looking only at the manifest would allow the division to be hoisted above the test, where the divisor may be zero. The full rule requires evidence for the new site or a guard there."

> **Finer point.** "Places the test comes before on every path" is a dominance condition: facts established by a test are flow-sensitive and site-indexed, as in SSA-based optimizers, and an effect summary alone never licenses code motion. Note also that graph identity is "never by that a reason to reuse" (D:1152): hash-consed nodes do not imply common-subexpression elimination.

### 8.5 What a compiled run must agree with

This is the part of the design most often misstated, so this page quotes it.

**Agreement** (D:1230-1234). On one input, a compiled run $r_c$ agrees with the reference run $r_r$ when:

1. **Requests**: "those of $r_c$ are those of $r_r$, in order and with equal observed arguments."
2. **Outcome**: "the same failure with an equal payload, or a result related to the reference's as the tracking claim says, which at an observed sort is equal."
3. **Use**: "$r_c$ consumes each use-once value as $r_r$ does, value for value and activation for activation, except where a claim licenses a change."

The requirement to agree is decided (D:1139). The list itself sits in a paragraph without its own tag, and the next tag, at D:1236, is proposed; so this page cites its standing through D:1139 and D:1240, both decided.

**Where the meaning allows several answers**, "$r_c$ must be one of the reference's runs" (D:1240, decided).

**Resource stops.** "The compiled run may stop for a resource that the manifest names where the reference goes on, and not the reverse" (D:1240, decided). Such a stop is not agreement. At the stop, the compiled run's requests must be the first of the reference's, in order, and "each value $r_c$ consumed $r_r$ consumes, and no more often ... Such a run is recorded as stopped for a resource and never as agreement" (D:1260, decided). In slice 1, memory is a permitted resource for a compiled stop, and the stack is a resource of its own, named in the manifest on the same terms in the first build (D:630-631, decided). "Equal held sets are not required" at such a stop (D:630). The guard that would make a stack stop clean on the C route "is unqualified; an uncontrolled overflow gives no permitted-stop evidence" (D:631).

**Three conclusions** (D:1242-1246; the list has no tag of its own, and the paragraph after it, D:1248, is decided). A comparison of two runs ends in one of three named results:

- **Agreement**: "established only when both runs have returned or ended in corresponding failures and all requirements have been checked".
- **Established mismatch**: "one checked violation of those requirements, or of the applicable stop requirements (§8.12), that no continuation of the unfinished runs could remove. One suffices, even when other parts remain unexamined."
- **Incomplete**: everything else, "with what remains unexamined or unchecked and why. This includes a fuel cut, a host wait, a permitted resource stop, a first-call build stop whose comparison is unfinished, and a match of requests and outcome with use not checked."

"An incomplete comparison never establishes agreement or withdraws an established mismatch" (D:1248).

**Why use counts are part of agreement.** The design's case (D:1254, decided): "a value is finished once by the meaning. One lowering finishes it twice and one never, and neither tells the host. All three runs make the same requests and return the same result. The harness of slice 1 must refuse the two wrong ones, by controls that drop a value and that use one twice." Comparing outputs alone would pass both wrong compilers.

**The watch.** To compare use counts, a compiled program reports them. Its runtime raises events `made(name, activation, what made it)`, `consumed(name, activation)` and `held(name, activation)`, "raised by the runtime entry that does the act, and by nothing else" (D:1274-1279, proposed). "A count of references is none of these events (§10.9)." A compiled program built without the watch has "its use not checked" (D:1279, proposed). The slice 1 harness must refuse deliberately wrong lowerings "that drop a value, consume one twice, make two values in the other order, or change a failed run's held account" (D:1288-1291, proposed). The watch and each unverified checker keep their soundness assumptions in the root manifest, by name, and passing those controls "does not turn those assumptions into proved claims" (D:1293, proposed).

> **Finer point.** Agreement is a three-part trace relation: request traces equal, outcomes related by the tracking relation, and linear-resource usage profiles equal per activation. The resource-stop relaxation is one-directional and *coarser*. At a stop, consumption is compared summed over activations, with $\le$ ($Q_c$ is a prefix of $Q_r$ and $u_c(x) \le u_r(x)$, D:1260). Full agreement needs equality per value per activation (D:1234). The fuel case is different again. "A run cut short by fuel shows no agreement, and no disagreement beyond what its completed prefix has already established" (D:1240). A mismatch is established only when "no continuation of the cut run could remove it". Whether optimizations must preserve the reference meter's exact fuel-bounded verdict across compiled builds is open (D:2418).

### 8.6 Concurrency as a library

Concurrency in Loom is not a primitive. It is a library theory of effects, handled by a scheduler that is an ordinary handler. Keeping these rules as working rules is decided (D:1300). The rules themselves are working rules, and the first build refuses the constructors that would hold functions, so none of it is built (D:974, D:1300, decided).

The theory, verbatim from D:1314-1323:

```
theory Tasks    -- a library theory: declarations and definitions
  sort Task   use-once  data Task(Unit → Unit, held at one)
  sort Wait_A use-once  data Wait_A(A → Unit, held at one)   -- one such sort for each sort A
  sort Ready  use-once  data None | More(Task, Ready)        -- waited on, written out
  effect spawn     : Task → Unit
  effect suspend_A : (Wait_A → Unit, called once) → A
  effect wake_A    : Wait_A, A → Unit    -- the continuation of each effect is declared one
  def yield = suspend_Unit(w -> wake_Unit(w, unit))
```

The scheduler keeps a queue of ready tasks. When it must choose which task runs next, it uses `pick` (section 2.6). "A resolver is a scheduling policy and answers each pick once; a machine's scheduler, later, is a tracker for `pick`" (D:1344, working rule). With `pick` unresolved, a concurrent program means the set of outcomes over every schedule.

Between two picks no other task takes a step. "A task that suspends between a read and a write has made its update in two parts, and the lost update is among its outcomes." The design's case (D:1345, a bounded test, recounted): a shared counter incremented by two tasks has "outcomes $\{1, 2\}$ without the lock, $\{2\}$ with it". The illustration: "two increments from 0 that both suspend between read and write read 0 and 0 and write 1 and 1; run one after the other they reach 2."

**Cells** move a value between holders; they do not lend (D:1356-1373, working rule): `take` empties a cell, `give` fills it, and a second `give` to a full cell fails with "cell full", with both values held. **Channels** move messages, and a value sent is moved (D:1379-1384).

**Deadlock is visible data.** A `Task` and a `Wait` cannot be dropped, "so a wait that is left is in the final state of whatever owns it" (D:1396, working rule). The design's case: "two tasks that each receive first end, on every answer, with both waits in the store handed on and never as an ordinary result, and `discard(Task(b)) = unit` is refused." This is why, if the use-once mark is ever split, `Task` and `Wait` are proposed to carry both marks (D:1405, proposed; section 3.6).

Three claims about a concurrent term are kept apart, "and none gives another" (D:1390): **use** (no use-once value consumed twice), **outcomes** (the set of results over every schedule), and **progress** (no outcome holds a waiting task, every run returns, and under a named resolver a queued task runs within a stated number of picks). The scheduler promises no fairness (D:1347).

> **Finer point.** This is concurrency as algebraic effects with a user-level scheduler, in the style of OCaml 5's effect-based schedulers. The difference is that nondeterminism is a resolvable effect, so a data race becomes a larger outcome set, and race freedom becomes observational determinacy: `pick` "leaves the manifest by indifference" when every schedule gives the same observations (D:1346). Cells resemble linear MVars, except that a give to a full cell fails with "cell full" (D:1370) where `putMVar` would block. Channel protocols (D:1385, open) are sketched in a session-type style. Linearity of waits turns deadlock from a hang into a held value in the final state. The evidence is small and finite: "all 68 schedulers that dropped or doubled an ordinary task are refused and no right one is" (D:1343). The census that would justify the rules on the whole language is owed (D:1300). The task-failure rule is open (D:1402); outcome B of §1.24 is chosen for now (D:1403, decided).

### 8.7 Counting looks at held-out data

A short rule at the end of §9 concerns evaluation discipline, such as looking at a held-out test set. Rather than forbid a second look, "Each run that looks leaves a record, a second run of the same job is another run, and a result carries the number of looks behind it ... Counting closes nothing: a rule that forbids can be added over the same records later" (D:1422, decided as a direction only).

## 9. The path that always runs, and the lock

### 9.1 A default for every sort

"Every sort has a default representation: uniform, boxed, every guard in place" (D:1430, decided). *Boxed* means each value lives in its own heap cell. A *guard* is a runtime test standing in for a proof. The default is slow and plain, and it always exists.

A program is admitted when "(i) each membership is yes, guarded or assumed by name where allowed ...; (ii) every application it can reach has a way to run; (iii) its meaning manifest M fits the bound" (D:1432, decided). A way to run is a matching rule, an evaluated definition, a host implementation, a selected interpretation, or, for a symbol with rules, "the failure of a call no rule matches". Rules not shown to cover every admitted call do not by themselves stop admission. The possible failure is an effect in the manifest ("a call may fail; not: one does"), and the bound decides. "Not taken: refusal at admission unless the rules are shown to cover every case."

The design's case (D:1434, decided): "over a sort of two values, the one rule `f(0) = 0` leaves `f(1)` unmatched. If the bound admits the possible failure, this call fails cleanly."

A failure for no matching rule carries a payload: the function and its arguments at observed sorts, leaving out use-once arguments, which are held rather than copied into the payload (D:1442, decided). A guard's rejection also names the check that rejected (D:1446). The illustration: "for f(a, h, b) with a, b observed and h use-once, I = {1, 3} and the payload is (f, ⟨a, b⟩), with h held."

### 9.2 Slower, never stuck

The invariant (D:1455, decided): "For every admitted P the plain path gives a plan π0 under the default bound, with its machine-model conditions settled as §4.13 requires (§10.11). A missing proof about a representation makes code slower, never stuck; a missing membership or way to run is a refusal, or a failure the manifest names; no assumption supplies a way to run."

The optimizer is therefore optional. When it cannot justify a faster representation, the program keeps the boxed default with every guard. Lack of optimization evidence never refuses a program.

> **Finer point.** The rejected alternative is a compile-time refusal of rules not shown to be exhaustive, as in Rust, Swift or Elm, or in total languages such as Agda and Lean. ML and Haskell compilers only warn and fail at run time, which is close to Loom's choice. Loom's difference is that the possible failure is a named, bounded effect in the manifest. The manifest over-approximates: "may", never "does". A bound that forbids possible failure then refuses the program, which recovers a form of exhaustiveness checking as a permission rather than a language rule. In slice 1 that form is conservative, because coverage is shown only for two shapes of rules (D:1437-1439).

### 9.3 The checked low-level form and the backend

Between an admitted program and any backend sits a small low-level form "of Loom's own, of no backend" (D:1460; the section's only tag, at D:1482, is proposed). Its grammar (D:1462-1472):

```
program ::= entry-id def+
def     ::= def-id block+
block   ::= label args step* end
step    ::= local ":=" rhs | "guard" test
rhs     ::= constant | "entry" name args | "call" def-id args
          | "apply" local args | "make" def-id args | "request" args
end     ::= exit | "goto" label args | "case" local ("->" label args)+
exit    ::= "returned" local | "failed" payload | "stopped" resource
args    ::= "(" local* ")"
```

A `guard` is a test whose failure fails the call; a representation's test, which sends the run elsewhere, is a `case` (D:1476-1477). A checker, itself an evaluator program and not trusted, checks that the form is well made and that it corresponds to the admitted graph: "requests in the source's order, each use-once value's consuming sites the source term's". Its *yes* "alone does not give §8.10 agreement" (D:1482, proposed).

**The backend route.** "For now, generated C is the route to qualify for the first compiled demonstration" (D:35, decided). For the long-term native Windows x64 path: "prefer a simple emitter from the checked low-level form (§10.5). Require independent per-build validation of the final executable bytes against that form, under explicit machine, loader, ABI, runtime and resource contracts. ... Claim only the covered form-to-machine step. The targets come in this order: x86-64 first, Arm next on the same scheme, and GPUs later, for bounded kernels only" (D:35, decided).

On the C route, Loom does not simply trust that the executable is what the C compiler printed. The executable is to be compared with the C compiler's recorded output (D:1488, decided). The proposed check decodes the executable's bytes and compares them, instruction by instruction, with that output, with linker addresses resolved (D:1490-1495, proposed). The procedure is not yet qualified (D:1497). "Matching the recorded machine program does not prove that the lowering preserves the source meaning" (D:1497, proposed). The illustration (D:1499): "two calls with the same opcode but different resolved targets differ at the operand. An opcode match does not establish the required target binding."

DECISIONS.md lists the known limits of the C route: checking generated programs "is finite evidence, not a proof of the whole translation"; "C has no built-in way to pause a computation and resume it later. Slice 2's effects with handlers need it"; C has no guaranteed tail calls (DECISIONS:168-175). Why C was preferred to Cranelift has "No recorded reason" (DECISIONS:636, the register's own inference).

> **Finer point.** The long-term route is per-build translation validation, not a verified compiler in the CompCert style: each executable is checked against the low-level form under a machine contract, and the claim covers only the form-to-machine step. The low-level form is SSA with block parameters, and its checker's judgment (G) is structural. It shows order and consumption sites correspond, not that runs agree.

### 9.4 Boxes, reference counts and the stack

In slice 1 every value is a box, "box = (kind, count, size, contents)", with a reference count for memory management: "a handle copied and both then given up: 1 → 2 → 1 → 0" (D:1505; the section is tagged proposed at D:1507). "The count is memory management only: no observation, and not the consumption of §1.17 and §8.10." Use-once consumption is a separate event, raised by the runtime entry that consumes.

Any allocation may be refused, so every slice 1 artefact manifest carries a memory entry, "from boxing ... not from counting" (D:1507, proposed). "The stack is a resource of its own, named in the manifest on the same terms as memory in the first build" (D:1517, decided). The design's illustration of why observing an overflow is not enough (D:1519): "a generated frame occupies 48 stack units while an enabled helper needs another 32. A capacity of 64 cannot meet the simultaneous demand of 80. ... Simply observing an overflow cannot qualify that stop."

A failed test inside a runtime entry is neither a program failure nor a permitted stop. It is a fault of the build: "In a comparison the fault is never agreement and never a permitted stop" (D:1515, proposed).

### 9.5 The lock

"A build writes a lock L = (L_s, L_o) ... A rebuild replays the lock without searching" (D:1526, decided). The two parts separate choices a user can see from choices that affect only time, memory, and where a run runs out of a resource.

- **The semantic part** "records resolvers with what they read, orders, every selection a client could observe, and every assumption that removes a guard. Changing it changes the program. A representation resting on a claim settled never is such a selection" (D:1529, decided).
- **The operational part** "records the plan π with its representations. Changing it changes nothing a client can see except time, memory, and where the program runs out of a resource" (D:1532, decided). It also records every evidence reading by hash, "each question the reading put to the store with the hash of the answer, 'nothing there' included", the site, the bound and other inputs. "A reading at a later state of the store is a new one and may be a conflict where the old was yes."

The illustration (D:1534): "if a licence depended on the recorded absence of an answer, replay reads that absence. Reading an answer added since the lock was made is a new reading."

In slice 1 the semantic part has one entry: the default representation, resting on a tracking claim settled never, naming the lowering and the backend. It "has no resolver, order, selection among interpretations or assumption, and says so" (D:1537, proposed).

> **Finer point.** Even the plain default is a *semantic* selection in slice 1, because nothing proves it tracks the meaning. Unproved choices that could change observations are exactly what the semantic part exists to pin. A lockfile usually pins versions. This one pins every observable choice, and also the store queries each licence read, including negative answers, so replay is stable as the store grows.

### 9.6 Building during a run

Each part of a program may be built ahead of time (`aot`) or at run time (`jit`): "Both are in the design from the start; aot is the default" (D:1544, decided). A run-time build "chooses only within the lock's operational part. Every selection in the semantic part is fixed by the build's lock before the run (§11.2), so the program is the same program however its parts are built" (D:1549, proposed). "Agreement is with the reference run (§8.10), for every run, whatever mix of code ran" (D:1552, proposed).

Until the end of slice 3 every part is built ahead of time. Slice 2 reads two handwritten records of a successful and a failed build. The fixed first-call build closes slice 3 (DESIGN section 12.4). A failed build stops the run with no spare copy. The stop is recorded and cannot establish agreement. Its resource classification remains open.

> **Finer point.** The per-part choice of `aot` or `jit` forms "a partition matroid with the parts as its blocks. That is the only matroid in this choice: compilation itself is not one" (D:1574, proposed). With a one-off fee for using JIT at all, and an edge cost for neighbouring parts built differently, the greedy part-by-part choice fails. The design's illustration (D:1579): AOT costs 1, 6, 6 and JIT costs 3, 2, 3, so part by part the best is 1 + 2 + 3 = 6. A JIT fee of 8 makes any JIT plan cost at least 14 against 13 for all-AOT. An edge cost of 4 makes mixed plans cost at least 10, and all-JIT, at 3 + 2 + 3 = 8, is best.

## 10. Trust and proof

### 10.1 One trusted evaluator, built twice

"The only trusted machine code is one evaluator, built twice by independent means. It is the total first-order fragment of Loom itself. Everything else a kernel does is a program for it, so a checker is an ordinary program and the ordinary compiler compiles it" (D:1588, decided).

*First-order* means functions are not passed around as values. *Total* is said of the evaluator, not of the programs it runs: every run ends because a fuel budget bounds its steps, and a run that runs out of fuel gives "unknown and never no" (D:1588, proposed; D:1602, decided).

For development, the project owner chose Maude as "an independent second evaluator for development only ... never shipped" (D:1592, decided). Using it for the second build is proposed.

### 10.2 The trusted base

"Only the rows below belong to the trusted base" (D:1595, decided; the table is D:1597-1609):

1. **The evaluator, in two builds.** "Something has to run. Every run record names the build, and the two are compared."
2. **Interning**: equal values are one node, seen by `same` and by memo; a sequence is one node by its name, not by what it holds. "It is how a program sees identity, so no separate loader is needed."
3. **Content hashes as identity.** With both contents in hand, "a collision is a refusal, never a merge". With only the hash in hand, it is trusted by name that no collision occurred. "No number is attached."
4. **Fuel on every run.** "Running out is unknown, never no."
5. **The texts of seven programs**, which "define what a manifest, a use, a run, a clause, a reading of evidence and a derivation are, whatever runs them": the manifest computer, the use-once check, the reference run and the first part of the obligation generator, for sort membership (slice 1); the case split, the reader of evidence at a site and the obligation generator's part for laws (slice 2); its part for tracking clauses (slice 3); and the derivation checker (slice 4). Counting the obligation generator once gives seven. Whether the closure checker is an eighth text is open (D:1603).
6. **The three rules Eval, Close and Reflect**, which "say what a run is evidence of" (section 10.3).
7. **The statements of the tracking claim.**
8. **The declarations a build takes as true**: theories with their covering, use-once and multiplicity declarations, the machine model, the system-call model.
9. **The reading of the source text.** In slice 1 the reader stands in the manifest beside the lowering.
10. **The hardware and the loader of binaries.** "Nothing runs without them."
11. **Each decider, checker or oracle still named in a manifest**, with the assumptions it declares.

Explicitly not trusted: "The elaborator, the planner, every proposer and solver, the passes, the assembler, the SRE, SkeinLab, the optimizer, and agents" (D:1615, decided).

### 10.3 How a run becomes a claim

Three rules turn runs into evidence (D:1631-1636; the three rules and what Reflect establishes are decided, Close's side conditions proposed):

- **Eval**: a run of $f$ on $v$ that returns $w$, on build $\beta$, gives the claim $f(v) = w$, resting on the build.
- **Close**: a run of the trusted closure check on a finite description gives a claim about the system it describes (section 10.4).
- **Reflect**: a run of a checker that accepts a certificate $d$ gives the claim that the checker accepted $d$, resting on the build and the laws $d$ uses (L-Reflect, D:1634), and nothing more. "Its statement needs the checker's soundness for that form, theory and scope" (decided).

"A run of a checking program on a statement φ settles that the program returned yes on φ. φ follows only with a second claim, the program's soundness" (D:1643; the section's tags are decided, D:1648-1649). The case (D:1649, decided): "a checker that accepts everything, run on 0 = 1, gives a true run record and a false statement."

An unverified checker may still be named in a manifest, if it brings five things (D:1627, decided): its definition as a program for the evaluator; the statement of its soundness claim; the claim that it accepts only what that definition accepts (unknown until proved); a recipe that rebuilds it to the same hash; and "a corpus of damaged certificates, made by mutating valid ones, each labelled by replay under the definition as accepted, refused or unknown at the budget; it must refuse every one labelled refused." The reason is stated: "Agreement on valid certificates shows nothing about a checker that accepts everything."

**Three routes, measured.** Replaying a proof on the trusted evaluator is slow. Replay defines evidence, and the second route below is the default for flat work (D:1618, decided). The project owner reported these measurements on generated proofs of two shapes, long lists of clauses and trees (D:1618-1624):

| Route | Cost against a direct check | What the manifest gains |
|---|---|---|
| Replay by the evaluator | "14 to 33 times on long flat proofs, 2.5 to 4.3 times on tree-shaped ones, for a well-built checker" | nothing |
| A checker proved correct once, then compiled | about one | the compile chain and the machine model, less what has tracking evidence |
| An unverified checker | about one | that checker, by name and hash |

"The manifest names the route taken."

> **Finer point.** This is the de Bruijn criterion with an unusual kernel: the only trusted machine code is not a proof checker but an evaluator for a total first-order language. The slice 4 derivation checker is a program it runs, though that program's text is itself in the trusted base (D:1603). Reflection gives only "checker accepted $d$", and a separate soundness claim (L-Sound, D:1645) is needed to reach the statement. The damaged-certificate corpus is mutation testing of checkers, aimed at the one failure mode that agreement on valid inputs cannot reveal.

### 10.4 Close: checking a finite system against its generators

**Close** concludes things about a finite system by checking every step of it against the real operations, not against a table fitted to their answers. "A table fitted to answers is not the operation that gave them: Close on a table concludes about the table" (D:1656, proposed). The case (D:1661): "the table 0 ↦ 0 is closed, the real operation takes 0 to 1, and Close on the table gives x = 0 after every word."

A harder case (D:1666, proposed): braids named by their integer matrices modulo 2. "the six names are closed under the generators, and that they answer parity rests on two laws, for the braids built from the empty braid by the two generators and not for every stored value. The split over all 16 matrices mod 2 fails six cases for each generator, so the relation is cut down to what is reached, with that cut checked, or the wider claim is refused."

The Close program is a proposed trusted text, not yet written. A trial version, one fixed first-order program over a trusted registry and outside the meter of section 11, was run on "eighteen descriptions: five accepted and thirteen refused", including six cases it must refuse, "45 definitions and 352 obligations, with no unknown verdict", with an independent recount agreeing (D:1681, proposed). "Not done: arbitrary descriptions, covers without end, failures as outcomes, a second build."

### 10.5 Named assumptions and strict builds

"A guarantee wider than its checks stands only on a named assumption." "The assumption propagates: it stands in the manifest of every term and export that depends on it, whoever accepted it. A strict build accepts no such assumption and refuses any dependency on one ... A provider's acceptance does not pass to its client" (D:1688, decided).

The design's test case (D:1696, decided): a provider P accepts assumption A for a function `f`. A wrapper W wraps `f` as `g`. "A stands in the manifest of g", and a build of W can rely on `g`'s guarantee only by accepting A by name itself; "a strict client of W refuses g, whatever P's build accepted."

The same rule covers the compiler itself. A guarantee about compiled behaviour that relies on the unsettled tracking of the lowering and backend carries a named assumption; strict clients refuse it, and an ordinary build that uses it must accept the assumption explicitly (D:1698, decided).

### 10.6 What is proved: the two theorems owed

"Nothing is proved in Loom. The proof evidence consists of a toy kernel of 480 lines, its scripts and their runs, and the reviewing scripts and their runs. Both theorems remain owed" (D:1705, decided).

**Theorem 1: representations compose** (D:1709-1716, the statement decided). If $\rho_1$ names the values of a sort $S$ by names $N_1$ over a signature $\Sigma$, and $\rho_2$ names $N_1$ by $N_2$ in the same form, its signature holding every tracker $\rho_1$ uses as the same nodes, then
$$\mathrm{names}_{21}(n_2, v) \iff \exists n_1.\ \mathrm{names}_2(n_2, n_1) \wedge \mathrm{names}_1(n_1, v)$$
is a representation of $S$ in that form over $\Sigma$, with joined assumptions and manifests and its scope where both hold. It is stated only for operations without bound arguments; otherwise "a chain is kept as a chain", as for a forward link followed by a backward one, or the composite's own clauses are checked directly (D:1716, decided).

The design's case of why the theorem stops at bound arguments (D:1718, decided): "three models of two hidden sorts, with one, two and four functions from the first sort to the second, and an operation that asks whether a function is constant. Both links pass. The rebuilt composite relates the meaning's one function to one that is not constant." The evidence so far: "427 same-form pairs passed with no wrong outcome observed; of 97 forward-then-backward pairs, 17 composites passed neither single form, although none gave a wrong observed outcome" (D:1730).

**Theorem 2: a representation carries through a term** (D:1735-1755). If a term reaches hidden sorts only through the signature, then running it with every operation replaced by its tracker gives outcomes the meaning allows, in the chosen form. In the backward form this holds "provided every use-once value passes the check", and only for finite stretches of a run unless each reachable name stands for finitely many values. The evidence: "758 forward first-order systems closed under Close reached no wrong pair. Of them, 593 included a name for several values, a two-hidden-argument operation and a branch on an observation" (D:1755).

> **Finer point.** For finite systems the design writes the two forms as Boolean matrix inequalities, "forward: $R^\top \tilde F \le F R^\top$; backward: $\tilde F R \le R F$" (D:1757-1777, proposed), and computes the greatest passing relation by removal, a greatest-fixpoint computation. Where the start clause is applied matters, and the design's case is worth reading (D:1774-1777): `mk(0) = v0`, `mk(1) = v1`, `read(v0) = 0`, `read(v1) = 1`, and a tracker `read` that gives 1 on `n0` and 0 on `n1`. Starting the removal from every start-value pair removes `(n0, v0)` and `(n1, v1)` and keeps the crossed pairs, so "a tracker that is wrong at its first read passes". Starting from the backward start clause keeps only the straight pairs, removes both, and the tracker is refused. Applying the start clause only after removal gave "six bad relations in 48 cases" (D:1770). A third certificate for bound arguments, relating application and the combinators I, K and S, is a working rule; "Without (b) the certificate can be empty: an empty relation at a function sort passes a check of application alone" (D:1780).

### 10.7 How a law is *yes* before slice 4

Derivations arrive only in slice 4. Before then a law reads *yes* by one of three runs: its statement is the same node as a declared law of the target; every case is run with a covering fact; or a decider named in the manifest says so, with the laws it assumes (D:1785, decided, "not run in this form"). Otherwise it is *no* by a counterexample, or *unknown*. "That a declared law is used by a rewriting program is a use of that program, with its soundness claim, and not a yes by identity of nodes" (D:1791, proposed).

## 11. The evaluator and its two budgets

The evaluator is the small exact interpreter at the bottom of everything. It runs the reference run, the checkers and the trusted texts. This section describes what it runs and how it charges for it.

### 11.1 The language

The evaluator runs a small first-order language. An expression is a variable, a value, a primitive application, a call of a named definition, `let`, a tuple, a case value, a `case` analysis, or a counted loop `for x < e1 from y = e2 do e3` (D:1829-1842). "Definitions are first-order. Core expressions are variables, values, primitive applications, calls, let and the counted loop" (D:1844, decided).

The proposed primitive table (D:1844) covers naturals (`add sub mul divmod compare shift` and bit operations), bytes (`get slice concat hash length`), tuples (`get length`), sets and sequences. Sets wait for a first use, and sequences stay out of the first build. The partial first build runs only `add`, `sub` and `mul` (D:39).

There is no separate recursion construct: a definition that calls itself, or calls a later definition, is not certified total and runs only with fuel. Totality is a syntactic certificate: a definition is total if its body contains at most one loop and it calls only earlier total definitions. "One pass in program order decides it" (D:1878-1880, proposed). And "A checker is any definition run as $\mathrm{eval}(k, f, v)$; the result oof is unknown, never no" (D:1880, decided), where oof means out of fuel.

The counted loop is the plain workhorse. It evaluates its bound and start once, then runs the body with the counter at $0, 1, \dots, n-1$, paying a fee before each turn. "Case: a loop with bound 2 records its counter as 0, then 1" (D:1872, decided).

### 11.2 Values

"The project owner adopted four basic kinds now: an exact natural number, bytes, a tuple and a case" (D:1994, decided). A **tuple** holds values in fixed positions, the product. A **case** `name.j(v)` "is one value marked as case $j$ of a declared choice: the coproduct, as a tuple is the product" (D:1994, proposed). Three choices are built in (D:1998-2004, proposed):

```
order  has 3 cases -- less 0, equal 1, greater 2
truth  has 2 cases -- no 0, yes 1
option has 2 cases -- none 0, some 1
```

Sets wait for the first sketch that needs one. Sequences, Loom's only mutable values, stay out of the first build (D:1994, D:2077, decided).

**Identity is content.** "For $v, w$ not sequences, node(v) = node(w) iff v = w in content (interning)" (D:1846, decided). Equal values share one node, and `same` asks whether two values are one node.

**No primitive fails.** Every listed edge case has a defined answer (D:2035-2052):

| Expression | Result | Standing |
|---|---|---|
| `sub(2, 5)` | 0 | decided; built: milestone B, partial |
| `divmod(7, 0)` | ⟨0, 7⟩ | decided |
| a tuple or byte read out of range | `none` | decided |
| shift right by more than the length | 0 | decided |
| `for x < 0 from y = 7 do ..` | 7, with no turns | decided |
| a primitive given the wrong kind of value | `none` | decided; built for `add`, `sub`, `mul` |

`none` is `option.none` holding the empty tuple. The design is candid about the cost: "A read returning a stored `none` cannot be told by its result from an out-of-range read, so a program that stores `none` checks the length first" (D:2054, decided).

A `case` analysis on a value that is not a case of the analysed choice also gives `none`, and "no branch runs" (D:2008-2014). The illustration (D:2014): "in a `case` over `truth`, the result on `option.none` is `none`. No branch runs, even with an `else` supplied for a missing `truth` alternative." Whether `else` should take such values is open (D:2012).

> **Finer point.** The evaluator has no sorts: "A declaration does not limit what a case holds, since the evaluator has no sorts" (D:2004, proposed). Sorts, memberships and the use-once check all live above it, as claims settled by programs it runs. Its own checks are about names and case numbers only. This is what lets one small, total evaluator serve as the trusted core for a language whose "types" are open-ended.

### 11.3 The meter: pay before acting

Every event a run reaches has a price, and the price is paid *before* the event happens. If the balance cannot cover it, the run stops at that event, builds nothing there, and keeps the balance it had. "If the next event costs $q$ and the balance is less than $q$, the event debits zero and constructs nothing. Prior debits stand" (D:1911, built: milestone B, partial).

The abstract price of a primitive has three parts: what its arguments cost to read, a safe upper bound on the size of what it will build, and its work. "Before it builds anything a primitive works out β, an upper bound on the size of its result and of whatever it needs meanwhile, in a way that cannot itself overflow, and pays it" (D:1886, decided). The case: "`shift(1, 2^64)` has small arguments (1 and 65 bits) and a result of $2^{64}+1$ bits" (D:1886). Without the prepaid bound, a cheap-looking call could exhaust memory before the meter noticed.

The partial first build uses one fuel number and this development price table (D:1900-1909, built: milestone B, partial; the prices are provisional). With $a$ and $b$ the bit lengths of the arguments (0 has bit length 1) and $m = \max(a, b)$. For a tuple of $j$ fields, $s$ is the sum of their argument parts, counting each position even if two hold the same node; a tuple or `none` counts one.

| Event | Arguments | Result | Temporary | Work |
|---|---:|---:|---:|---:|
| Entry, literal, local read, ordinary call | 0 | 0 | 0 | 1 |
| Natural addition | $a+b$ | $m+1$ | 0 | $m$ |
| Truncated subtraction | $a+b$ | $a$ | 0 | $m$ |
| Multiplication | $a+b$ | $a+b$ | 0 | $ab$ |
| Arithmetic on a wrong kind | parts of both | 0 | 0 | 1 |
| Form a tuple, including an intern hit | $s$ | $j+1$ | 0 | 0 |

The design's illustration (D:1913), worked in full. Take `f(x) = add(x, 3)` with input 2.

- Entering, reading `x` and reading the literal `3` cost 1 each: 3 in total.
- Both 2 and 3 have bit length 2, so the addition costs $(2+2) + (2+1) + 0 + 2 = 9$.
- With fuel 12, the run returns 5 with nothing left.
- With fuel 11, it reaches the addition with 8 left, cannot pay 9, "stops there and spends none of that 8".

And `f(x) = tuple(x, x)` on input 2: three units to enter and read twice, then a tuple costing $4 + 3 + 0 + 0 = 7$, "counting both positions". "Fuel 10 returns ⟨2, 2⟩ at zero; fuel 9 stops before construction with 6 left."

### 11.4 Two budgets: work and construction

The newer paired profile uses two allowances where the milestone B profile has one fuel number; the older records keep their meaning. "A run in the paired profile starts with two separate finite natural allowances, one for reference work and one for cumulative construction" (D:1888, decided). *Work* pays for steps, for reading arguments, and for the reserved bounds on result and scratch space. *Construction* pays for new data. "Spend neither if the pair cannot pay. Neither allowance can pay the other's price" (D:1888, decided).

Construction is counted in cells: "one construction cell per binary digit of a number, per byte, per header and per slot" (D:1935, decided). And "A construction pays on every occurrence, even if its content is already interned, happens to equal an operand, or dies at once" (D:1946, decided).

At a shortfall, the record is to say which budget fell short and, where known, by how much (D:1927, proposed). "If both fall short, work is the primary reason and the construction shortfall is retained" (D:1927, decided). An event commits all at once: "A successful event commits the exact pair, value or mutation and mandatory record together" (D:1956, decided). New prices may depend only on validated sizes and on fields already recorded by paid events, and any pass over a value needed to set a price is priced as a separate event first (D:1952, decided, an owner decision). A price row cannot run the primitive for free to learn its price (D:1954, proposed).

The design's illustration in the paired profile (D:1986): "with input 2, the expression tuple(x,x) costs three work units before tuple formation. The tuple row then asks for (7,3). From (10,3) it returns with (0,0). From (9,2) the row sees (6,2), records both deficits of one, reports work first, and leaves both balances in place."

The proposed paired prices are "not measured implementation costs" (D:1970). In DESIGN.md every paired table is tagged proposed, and DESIGN.md records no paired build. The OCaml reference evaluator (PARTIAL; section 13) runs a fragment under separate work and construction grants, with the trial prices of the specification pages (section 12).

> **Finer point.** Three things are subtler than gas metering usually is. First, charging intern hits means an evaluator build's sharing cannot change a price; with the other conditions of D:1896, two conforming builds of the reference evaluator reach the same verdict given sufficient host resources (D:1986, proposed). This is about reference builds, not compiled ones. The cost is that "On an interning hit the debit can exceed the increase in resident cells" (D:1974). Second, the proposed memory ceiling (Claim 1, D:1974) bounds live logical storage by $I + C_0 + B$ (the start, the construction grant, and a bound $B$ on all other storage, such as frames, memo, trail and interner, computed before the run from the program, its starting sizes, the profile and both grants), but "The construction allowance does not bound the call stack: a definition that calls itself and builds nothing holds about $W_0/2$ live activations at $C_0=0$" (D:1984, proposed). Frames scale with the work grant instead. Third, when work is refused before the exact result width is known, the record keeps the construction deficit as a set of possibilities, "sufficient when $\max D = 0$, short when $\min D > 0$, and undetermined otherwise", never an invented number (D:1927). Two conforming builds "use the same rows, event order, size unit, treatment of edges and schedule of the price check. They may use different layouts" (D:1896, proposed).

### 11.5 Three ways to stop

The design keeps three kinds of stop apart (D:1929, proposed):

- **An allowance cut**: work or construction ran out. This is part of the semantics: two conforming builds of the reference evaluator report the same cut, given sufficient host resources (D:1986, proposed).
- **A controlled host stop**: a physical memory or stack guard fired. It "cannot be reported as either allowance cut".
- **An uncontrolled termination**: a crash, a killed process or a missing record. It "cannot be turned into a clean resource stop" and gives a fault or incomplete evidence.

The reference allowances "give identical logical outcomes on equal admitted starts with the same grants, profile, choices and admitted replies, given sufficient host resources" (D:1986, proposed). That is a statement about reference runs. It is not a claim that compiled runs stop at the same point (section 8.5).

### 11.6 Memo, sequences and the trail

**Memo** is a metered feature, not a transparent cache. Only a one-argument, state-free definition may carry a memo mark; "A hit charges 1"; "memo has run lifetime, so both builds spend fuel alike" (D:1915-1917). "A process-wide warm hash table may change actual storage but cannot change the reference hit/miss history, prices or stops" (D:1919, proposed).

**Sequences** are on paper only. A sequence's value is a name, and a state maps the name to its current contents. Writing a position changes what every holder sees, and the length never changes (D:2077, decided). The illustration (D:2115): "if two holders share a sequence containing 4 at position 0, `contents` gives a tuple holding 4. Writing 7 at position 0 through either holder changes a later read through the other to 7. The earlier tuple still holds 4." "The evaluator holds finite sequences, not arrays: a sequence is mathematics, an array a representation of one" (D:1844, decided).

**The trail** is the ordered record of what a run did that matters as evidence: requests and replies, failures, catches, resumptions, which answer met which pick, which use-once values were consumed, "value for value and activation for activation", and for each outside reply its endpoint, version, state and manifest (D:2133-2143, decided). Evidence and action are published at one commit boundary: "A cut before publication leaves both absent. A cut after it retains both" (D:2145, proposed).

Going back to a saved point is deferred, and the design notes it would never refund fuel and never reuse a name (D:2147-2161). Its illustration of write summaries (D:2172): "a position written from 4 to 7 and then from 7 to 4 is summarized as from 4 to 4, so a consumer of the ends sees no change, while the trail still holds two writes."

## 12. The specification as written

DESIGN.md says what Loom should do. The specification turns those sentences into rules exact enough to check an implementation against: one evaluation step per page, its price, the record it must leave, and fixed inputs with the expected record for each. This section covers the pages' form and evidence words, one rule in full, the others in brief, and how two runs are compared.

### 12.1 Where it lives and how much of it stands

The specification is under [docs/spec](../spec/README.md). Its current part is `evaluator/`, 84 files at the time of writing: *rule pages*, most of them for one evaluation step; 22 `CASES-...` pages of fixed inputs; an import register (`evaluator/IMPORTS.md`) and a few record and sampling contracts; an evidence summary (`evaluator/COVERAGE-GAPS.md`); and a long register of receipts (`evaluator/B21-COVERAGE-REGISTER.md`). Older files in threes, RULES, GAPS and COVERAGE, sit beside the folder as history (section 12.8).

**Standing.** The README opens with one word: "**DRAFT.**" (README.md:3). Three facts govern every page.

- **Almost every rule and price is PROPOSED or a trial convention.** A *trial* is one numbered batch of rules tried on fixed inputs under one named price list.
- **A few named pieces are decided**, nearly all orders and principles rather than numbers: check work before construction, report work first when both budgets fall short, commit atomically, charge construction even when the value already exists, return `none` for a wrong kind, the `let` rule, first match. Each page says which of its clauses these are.
- **The pages record the project's own evaluator as NOT RUN**, subject by subject ("The project evaluator is **NOT RUN**", evaluator/CASES-ADD.md:3; evaluator/COVERAGE-GAPS.md:7-31). The project's OCaml reference evaluator does run fixed inputs from some pages, the Add grid among them, under its own PARTIAL and author-only standings (section 13; reference/ocaml/README.md:42-43, :55-61). The spec pages' status lines do not cite that work; the B21 register mentions the OCaml receipt only in a proposed reopening note (evaluator/B21-COVERAGE-REGISTER.md:2423).

**Three labels.** Paragraphs are labelled **SOURCE** (governing text: DESIGN.md quoted word for word, an owner record, or a bound receipt or case table; evaluator/B21-COVERAGE-REGISTER.md:13), **INFERENCE** (a consequence the page derives) or **PROPOSED** (a candidate clause the page adds) (evaluator/COMPARISON.md:5), sometimes two at once (evaluator/SUB.md:22, :50). SOURCE does not mean decided. A quoted DESIGN sentence keeps its own tag, often *proposed*: "The following excerpts retain their local standing" (evaluator/WRONG-KIND.md:32). Where DESIGN gives no tag, the page derives one and says so: "INFERENCE: P-Val stands no stronger than proposed" (evaluator/LITERAL.md:23).

Two traps follow.

- **Short labels are local.** Labels such as L17, R11 or C09 are defined batch by batch (evaluator/IMPORTS.md:22), so this page always names the file with the label.
- **Not every choice is the owner's.** The pages separate the owner's choices, such as the call price (evaluator/CALL.md:17), from revisable trial choices made under the owner's delegation, such as the loop conventions Q0, WD and C1 (evaluator/B21-COVERAGE-REGISTER.md:783), the rejected-result payload RJ1 (evaluator/RESULT.md:12) and program-only choice admission (evaluator/CHOICE.md:46). These are not owner decisions.

**Descriptors.** Each batch names a *descriptor*, which "fixes admitted forms, charged rows, scope and observers for a trial" (evaluator/IMPORTS.md:18), such as `pilot-pair` for addition or `b3-pair` for calls and `let`. A price on a page is the price under its descriptor, not a general tariff.

### 12.2 How a rule page is built

Each rule page states one *event*: one reached evaluation step, at one written place in a definition (a *site*) on one arrival there (a *visit*). The addition page prices only the addition; its operands were computed by earlier events (evaluator/ADD.md:7). Pages define their terms up front, and these parts recur:

1. **A price as a pair.** "Units in a pair are ordered (work, construction)" (evaluator/ENTRY.md:26). The *grant* (W, C) is the pair still available (section 11.4).
2. **A fixed check order.** "Check work first, then measure the exact size of the result, then commit everything together. If both limits fall short, report work as the primary reason and retain the construction shortfall in the record" (DESIGN, quoted at evaluator/ADD.md:38; decided, :28). Pages name the phases: Quote, WorkCheck, a size pass under a work hold, ConstructionCheck, hold, stage, Commit. Where a header gives the exact size, as for a tuple, one PairCheck runs both tests with no size pass (evaluator/TUPLE.md:11).
3. **Hold and commit.** A *hold* reserves credit privately. A *commit* "publishes the result, paired debit and mandatory record together" (evaluator/ADD.md:3).
4. **No rollback.** "The first unpaid event ends the evaluation, and earlier commits stand" (evaluator/ENTRY.md:32).
5. **Two observers.** An *observer* selects which fields a caller may read. The entry trial runs two, separately (evaluator/ENTRY.md:34). The *ordinary* observer sees the returned value or the visible stop, public actions and later-readable state. The *linked trial-exact* observer adds "**only** the debit of the selected event and the available pair" (:34). Add and Sub buy a few more named fields (evaluator/LINKED-EXACT.md:9), and the request, outcome and comparison trials define further observers. This follows DESIGN: "Exact metering, the meter's readings, is observed only where a boundary opts in, one boundary at a time" (D:643). If the selected event never commits, the exact observer reads a debit of (0,0) (evaluator/LINKED-EXACT.md:3-6, "F3, adopted").
6. **A private record.** The evaluator keeps far more than any observer sees. An event's record is its *witness*; what one observer reads is a *projection* (evaluator/CASES-ADD.md:3). Agreement on a public result alone cannot establish how the evaluator accessed private data (evaluator/ENTRY.md:36).
7. **Governing clauses**, quoted from DESIGN with their standing.

The meter itself is sections 11.3 and 11.4.

> **Finer point.** The trials promise inclusion, not equality. They import from a separate formal note the obligation that "Each record of E's executions that a promise reads is a record of the contract's reference at the same start, grant and observer", and choose: "The direction is inclusion only" (evaluator/IMPORTS.md:9, :14). Every emitted record must be one the reference allows; not every allowed record need be emitted. Whether each reached event emitted a record at all is a separate check, *presence* (evaluator/COVERAGE-GAPS.md:3), and reverse coverage stays open (:31). On this page's reading, this is the refinement direction of simulation proofs; the import register does not call it refinement.

### 12.3 The vocabulary of evidence

- **A start** fixes the program, input, limits, initial balances, prior state, schedule and observer (evaluator/ENTRY.md:3). A CASES page lists starts as rows, each with its expected record.
- **Paper comparison**: independent derivations by hand of the expected records, compared. For subtraction, "Two independent paper derivations agreed on 28 starts and 56 selected projections" (evaluator/SUB.md:54).
- **Outside-model run**: an implementation outside the project's own evaluator, written for the trials, runs the fixed starts. One independent check compares its public projections with the expected ones; another validates its private witnesses, on "the same capture" (evaluator/COVERAGE-GAPS.md:11).
- **J, E and X**: "**J** checks a judgment on fixed premises with an independent derivation ... **E** checks an actual outside event emission ... **X** requires independently identified real builds, compiler, host and observations at the slice boundary. Passing a component check cannot establish its composition" (evaluator/B21-COVERAGE-REGISTER.md:12). Paper comparison is J; an outside-model run is E; actual-build and whole-slice checks are listed as open or NOT RUN (evaluator/COVERAGE-GAPS.md:11-29).
- **Row 07 and Row 08**: "In the cumulative trials, Row 07 records the paper comparison and Row 08 records the status of the executable outside check and its controls" (evaluator/IMPORTS.md:34).
- **PARTIAL** is a scoped Row 08 status: outside evidence exists for the named capture, and a listed set of controls is still open. "Row 08 **PARTIAL**. Specific let mutations, wider graph admission (F1), nested-account bounds (F2), physical backing, project execution and whole-slice comparison remain open" (evaluator/COVERAGE-GAPS.md:11). It does not mean "mostly passed". It means "this much, exactly, and here is what is not covered".
- **NOT RUN** "means the named evidence is absent". And: "Included identifies the scope under review, not a pass" (evaluator/B21-COVERAGE-REGISTER.md:13).

**Why an outside model's pass is never the project evaluator conforming.** The outside model is a different program. Its pass shows that the rule text, the expected records and that program agree on those starts, and nothing directly about the evaluator the project will trust. The Add row reports agreement on every selected observation, then adds: "Project evaluator **NOT RUN**. The finite result covers only these starts, schedules, reference prices and observer choices" (evaluator/COVERAGE-GAPS.md:7). General adequacy, labelled O18, "remains open for the project evaluator" (evaluator/COVERAGE-GAPS.md:31).

A design note, itself one author's proposal (section 12.8), names the caution: a record about a model carries a *transfer account*, the argument that carries its result to the subject a rule names, or `none`. "With `none`, the record is a result about the model: it can show a rule's text wrong or its case consistent, and it is no evidence that any subject conforms" (docs/design/HOW-WE-SPECIFY.md:160).

### 12.4 Worked example: addition

`evaluator/ADD.md` is the smallest complete rule: one event, both budgets, all three endings, and an interruption. Its fixed inputs are on `evaluator/CASES-ADD.md`. The page is headed "**PROPOSED · paired reference rule.**" (evaluator/ADD.md:3). Its work-first order, joint-shortage priority, atomic commit and ordinary public default "carry their local decided standing"; "The candidate prices, detailed evidence and precommit cleanup retain their proposed standing" (evaluator/ADD.md:28).

**The price** (evaluator/ADD.md:7; the same row is D:1966):

```
bits(n) = number of binary digits of n, with bits(0) = 1
a = bits(x)   b = bits(y)   m = max(a, b)   p = bits(2(a+b+2))
R = m+1       T = 4p
work          w = a + b + R + T + 2(m+1)
construction  c = bits(x+y)
```

- `a + b` pays for the arguments, whose widths come "from their validated headers": size metadata fixed when each value was made, so no digit is read.
- `R = m+1` reserves room for the result, since two numbers below 2^m sum to less than 2^(m+1). `T = 4p` is temporary workspace.
- `2(m+1)` pays two passes over the result: "The two scans cover size and emission" (evaluator/SUB.md:18, for the matching term).
- `c` is exactly the number of cells in the new number.

Work depends only on widths; construction depends on the value. The evaluator can know w before paying, but cannot know c without reading digits, and it may not read digits until the work price is held.

*Worked numbers* for Case 04, 4 + 2 (this page's arithmetic). 4 is `100` and 2 is `10`, so a = 3, b = 2, m = 3, p = bits(14) = 4, R = 4, T = 16, and w = 3 + 2 + 4 + 16 + 8 = 33. Construction is c = bits(6) = 3. The operands 5 and 3 have the same widths, so also w = 33, but c = bits(8) = 4.

**Three endings** (evaluator/ADD.md:9-11).

1. **Work short (W < w).** Work is the primary stop; nothing is debited. Having paid nothing, the evaluator records only what widths prove: the possible result widths, "S={a+1} for a=b≥2, and S={m,m+1} otherwise"; the possible construction deficits, "D={max(0,s−C) for s in S}"; a status, "sufficient if max D=0, short if min D>0, and undetermined otherwise"; and "the unevaluated expression max(0,bits(x+y)−C), bound to descriptor, row, reached event, both ordered immutable references and effective C", so a later reader can compute the true deficit. "The size pass is unreached".
2. **Work fits, construction short.** "If W≥w, hold work and perform the exact read-only size pass, even at C=0. If C<c, retain the measured c and deficit c−C, release the hold and stop for construction. Both debits are zero."
3. **Both fit.** The evaluator must "reserve the full pair and stage privately", then "atomically commit the natural x+y, its exact paired debit and record", or, at a scheduled interruption before commit, "discard staging and release the hold".

**Single-event controls.** Each row starts fresh with the grant shown. Rows are selected from evaluator/CASES-ADD.md:36-55 and copied exactly, except that "How it ends" spells out the codes W, C and K. A work stop's supplement gives the work deficit, the set D, the status (U undetermined, Sht short) and the bound expression e(x,y,C).

| Case | (x,y) | Grant (W,C) | How it ends | Ordinary sees | Debit | Remaining | Exact supplement |
|---|---|---|---|---|---|---|---|
| 01 | (5,3) | (32,3) | work stop | work | (0,0) | (32,3) | 1, {0,1}, U, e(5,3,3) |
| 02 | (4,2) | (32,3) | work stop | work | (0,0) | (32,3) | 1, {0,1}, U, e(4,2,3) |
| 03 | (5,3) | (33,3) | construction stop | construction | (0,0) | (33,3) | 1 |
| 04 | (4,2) | (33,3) | commit | 6 | (33,3) | (0,0) | — |
| 06 | (4,2) | (33,4) | commit | 6 | (33,3) | (0,1) | — |
| 11 | (3,3) | (28,2) | work stop | work | (0,0) | (28,2) | 1, {1}, Sht, e(3,3,2) |
| 19 | (5,3) | (30,1) | work stop | work | (0,0) | (30,1) | 3, {2,3}, Sht, e(5,3,1) |
| 20 | (5,3) | (33,1) | construction stop | construction | (0,0) | (33,1) | 3 |

What the rows show (arithmetic re-derived by this page):

- **01 and 02: same record, different truth.** Both need 33 work and have 32. Widths 3 and 2 give S = {3, 4}, and at C = 3, D = {0, 1}: undetermined. Cases 03 and 04 give the exact sizes, 4 cells for 8 and 3 for 6, so the true deficit is 1 for (5,3) and 0 for (4,2). Only the bound expression tells them apart: "In 01 and 02 the ordinary stop and the deficit set agree, but the expressions bind different operands" (evaluator/CASES-ADD.md:57).
- **11: knowing is not measuring.** For (3,3), a = b = 2, p = bits(12) = 4, R = 3, T = 16, so w = 2 + 2 + 3 + 16 + 6 = 29, one more than the 28 granted. Equal widths of at least 2 give S = {3}, so D = {1}: short, and certain. Still, "the size pass is unreached even though the width evidence determines a singleton deficit" (:57).
- **03, 04 and 06.** In 03 work fits, so the evaluator holds 33, measures c = 4, finds only 3, and stops for construction with deficit 1. In 04 and 06 both debit exactly (33,3): the grant is a ceiling, not a price, and 06 keeps its spare cell.
- **19 and 20: which budget is named.** At (30,1) work is short by 3 and D = {2, 3}, so construction is short too; the record names work, as the decided rule requires. At (33,1) the size pass runs and construction is short by 4 − 1 = 3. "In 19 and 20 changing work from 30 to 33 changes which axis refuses" (:57).

**Case 21: an interruption after two commits.** The run starts at (90,8) and reaches three additions; the third has a "fixture-interrupt after staging, immediately before commit" (evaluator/CASES-ADD.md:15). Copied from evaluator/CASES-ADD.md:17-21:

| Occurrence | Ordinary result or stop | Event debit | Cumulative prior | Remaining after commit or cleanup |
|---|---|---|---|---|
| prep.one | 1 | (24,1) | (0,0) | (66,7) |
| prep.two | 6 | (33,3) | (24,1) | (33,4) |
| add.site | host(fixture-interrupt) | (0,0) | (57,4) | (33,4) |

Re-derived: 1 + 0 has both widths 1, so m = 1, p = bits(8) = 4, R = 2, T = 16, w = 1 + 1 + 2 + 16 + 4 = 24 and c = bits(1) = 1, leaving (66,7). 4 + 2 costs (33,3), leaving (33,4). Then 5 + 3 needs (33,4), exactly what is left. The size pass measures 4 and stages 8. "At StagedBeforeCommit the live hold is (33,4), so free credit is (0,0). Cleanup discards staging, releases the full hold and preserves the ordered two-event prefix" (evaluator/CASES-ADD.md:23). The cumulative debit stays (24+33, 1+3) = (57,4).

The ordinary observer sees `ControlledHost(fixture-interrupt)` in the stop position. The exact observer sees debit (0,0), remaining (33,4), and the supplement (StagedBeforeCommit, outstanding (33,4), prior committed (57,4)). The last debit and the free credit are "outside the purchased supplement" (evaluator/CASES-ADD.md:26).

A host stop is its own kind of ending: the budget sufficed, so it is no allowance stop, and it leaves no partial value. Earlier commits stand, and a total is not a history: "In 21 reordering the private prefix preserves its total while changing the run" (evaluator/CASES-ADD.md:57).

**What was checked.** An outside-model run: case 21 first, then controls 01 to 20; 21 ordinary and 21 exact projections compared; 46 witnesses validated by an independent decoder; and "The project evaluator is **NOT RUN**" (evaluator/CASES-ADD.md:3). The decoder "rejected all 18 invalid private variants", such as swapped operands, and reported a withheld witness as missing (evaluator/CASES-ADD.md:59). The run predates the page's current wording, and "The wording refresh supplies no new execution of those cases" (evaluator/IMPORTS.md:5).

> **Finer point.** The set S is a small abstract interpretation over sizes: this page's reading, not the pages' term. From widths alone the evaluator over-approximates the result width, maps it through the deficit function, reports a three-valued verdict, and keeps a concrete term bound to the exact operands for whoever can later afford to evaluate it (evaluator/ADD.md:9; the DESIGN excerpts at :44-50). Subtraction needs four rows of S: {1} when a < b; [1, max(1, a−1)] when a = b; [1, a] when a = b+1; {a−1, a} when a ≥ b+2 (evaluator/SUB.md:30-35). The page argues, as INFERENCE, that each row is tight, and concludes that "the work-cut check cannot generally substitute a single guessed width for either of the last two rows" (evaluator/SUB.md:39). It warns its own readers: "Never scan or compare the operand payloads in this branch, even if the reader can see them in the case table" (evaluator/SUB.md:24).

### 12.5 The other core rules, and where they surprise

Prices are proposed or trial unless stated; arithmetic marked as this page's was re-derived from the page's formula. Entering the program and reading a literal or a local each cost (1,0), and "P-Top and the (1,0) trial prices remain PROPOSED" (evaluator/COVERAGE-GAPS.md:10).

**2 − 5 = 0, at full price.** Truncated subtraction has addition's shape with R = a (evaluator/SUB.md:13-16). For 2 − 5 (this page's arithmetic), w = 2 + 3 + 2 + 16 + 8 = 31, and the result 0 still has one digit, so c = 1. Start S04 at grant (31,1) shows "return 0", debit (31,1) (evaluator/SUB.md:69). "A funded return constructs one natural, including when its value is zero" (evaluator/SUB.md:3); even 0 − 0 costs (23,1) (evaluator/SUB.md:71). And: "A reader comparing projections keeps a resource stop distinct from a returned zero" (evaluator/SUB.md:47), where "resource stop" means a work or construction stop.

**Division by zero returns a pair.** "For a natural dividend n and zero divisor, the result is (0,n)" (evaluator/DIVMOD-ZERO.md:7). The instance is decided; the price row is "the selected paired trial row" (:23). Both fields are selected, not built; the event builds only "one tuple header and two slots", so c = 3 and w = a + b + 4 (:7, :15). The starts G01 to G11 run program P01, which divides its input by the literal 0, on input 7 (evaluator/CASES-DIVMOD-COMPARE.md:31, :40, :62, :80): by this page's arithmetic, ⟨0, 7⟩ for (8,3).

**The wrong kind gives `none`.** `add(tuple(), 1)` returns `none` for w = h(left) + h(right) + 1 and c = 0, where h is a natural's width or one for a tuple or `none` (evaluator/WRONG-KIND.md:7-9): (3,0) by this page's arithmetic. "Selecting it constructs neither a tuple, a case nor a natural. The zero here is a construction invoice; the returned value is a case" (evaluator/WRONG-KIND.md:11). The `none` result is decided; the price is proposed (:18).

**A case analysis on a value outside its choice runs nothing.** "If w is not a case of a, the result is the bare none ... Neither a branch nor the else runs" (evaluator/ANALYSIS.md:15). Whether `else` should catch such values is `[open]` and "returns to the project owner before either design or implementation closes" (evaluator/ANALYSIS.md:90). Under the trial's "Reading A", still proposed, the analysis is no event of its own and charges nothing (evaluator/ANALYSIS.md:27; evaluator/COVERAGE-GAPS.md:13).

**`let` runs its initializer once, even when unused.** P-Let is decided (evaluator/LET.md:3). "Initializer evaluation occurs even if the body never refers to the binder" (evaluator/LET.md:5). Binding adds no event (:13); each later read of the name is its own (1,0) read. The old gap E-3 had asked whether `let unused=0; 0` pays one extra debit (GAPS-EVALUATOR.md:69-71); the b3-pair trial charges nothing extra (evaluator/LET.md:13), though the pages say the trials do not close E-3 (evaluator/COVERAGE-GAPS.md:40).

**Arguments run left to right, and a cut stops the rest.** "Each written occurrence runs once, left to right, including repeated arguments" (DESIGN, quoted at evaluator/ARGS.md:43). If an argument runs out of budget, "Subsequent argument positions, the enclosing call event and its body are unreached. No rollback of earlier commits occurs" (evaluator/ARGS.md:5).

**Tuples and cases pay even on an interning hit.** Equal contents share one node, yet "A construction pays on every occurrence, even if its content is already interned" (D:1946, decided). A tuple of j fields whose argument contributions (a natural's width, or one for a tuple or `none`) sum to s quotes (s + j + 1, j + 1) (evaluator/TUPLE.md:11). "A paid tuple formation whose content equals a node already held commits its full quote and returns that node's reference" (evaluator/TUPLE.md:21). *(This page's example.)* `tuple(5, 7)` costs (9,3), and forming it again costs (9,3) again for the same node. A case `name.j(v)` costs (a(v) + 2, 2) (evaluator/CASE.md:25), so `option.1(5)` costs (5,2); "The owner enabled it in `b4-pair` as a trial price revisable before installation" (evaluator/CASE.md:5). Section 11.4 explains why hits are charged.

**An ordinary call costs one work unit: an adopted work rate.** An owner record adopts this work rate at its stated scope: "The owner chose t(k) = 1 work unit for ordinary calls with k ≥ 2 and required the prepayment check below. The existing one-unit unary price is retained, so the work rate is one at every positive arity" (evaluator/CALL.md:17; "adopted by the owner record at its stated scope", :19). Only the work rate is adopted; the zero construction in (1,0) is a trial cost (evaluator/CALL.md:48). Other owner-adopted prices are scoped explicitly to one trial: the function-value prices F-C, W-Env and K-0 are "owner-adopted reference readings for this trial" (evaluator/FUNCTION-APPLICATION.md:54). Like the case row above, they are owner choices for a trial; nearly every other number is proposed or a delegated trial choice.

**First match, and the unmatched call.** A call "selects the least written rule index whose whole head matches. First match is decided" (evaluator/MATCH.md:3). Every call pays its unit before any rule is tried, and under the owner's choice U2 so does a call that will match nothing (evaluator/MATCH.md:17); trying is free (:19). If nothing matches, the run fails; it neither stops for budget nor crashes. "The slice 1 bound admits this possible failure, decided" (evaluator/UNMATCHED.md:3). The outcome `failed(payload, held)` carries the function and its observed arguments, with use-once arguments held instead. It is a public result (:13) and adds no debit (:9).

> **Finer point.** A flat call price needs a guard: a call of arity k stages k bindings for one unit. The owner-required *prepayment check* assigns each argument position "a paid event of that argument's evaluation committed earlier in the same run. The assignment on the pairs (i,j) is injective across the entire run" (evaluator/CALL.md:27). The page's INFERENCE: "Σᵢ kᵢ ≤ N_paid ≤ W_spent ≤ W₀" (evaluator/CALL.md:33). Argument positions over the whole run are bounded by paid events, hence by the work grant. In `g(f(x))`, "the inner quote uses the committed read of x for its argument. The outer quote uses f's own call commit" (evaluator/CALL.md:29).

> **Finer point.** "After resolution a display name never identifies a parameter" (evaluator/ENTRY.md:28). The analysis page shows why with a control: a rule variable bound to `option.1(3)` and an analysis payload binder inside it both "print as `d1.r0.b0`", yet a branch local resolved to the first returns `option.1(3)` and to the second returns `3` (evaluator/ANALYSIS.md:113-118).

### 12.6 Runs, requests and outcomes

A *run* is "a finite or infinite sequence of reference states from one start" (evaluator/ASK.md:3). Its outcome takes one of the five forms quoted at evaluator/OUTCOME.md:9, as in section 8.3. A returned `none` is "an ordinary result, never a failure or refusal" (evaluator/OUTCOME.md:38).

**A request.** "An effect is an operation whose last argument is a bound continuation, so order is written into the term" (S01, proposed; evaluator/ASK.md:13; section 2). The trial quotes (1,0) to publish a request (:23), though DESIGN leaves request charges "unstated" (:13). The step ends as `asked(request, E)`: the request is the port and its data arguments; E is the continuation "together with the frames of every activation that waits on the request's answer" (:3).

**Only the host answers.** A port is "a declared operation whose rules the host supplies" (evaluator/ASK.md:3). Slice 1 has one port: "Its output sends bytes and the host replies “done” carrying nothing" (decided; :13).

**Checking a reply transfers nothing.** "Checking $w$ transfers no ownership of what it carries. Until $w$ is committed its use-once values remain the host's" (S14, decided; evaluator/REPLY.md:11). After a refusal the run stays asked and "the host may answer again or end the run" (S15, decided). Checks draw on a separate finite allowance, not W or C, and "Waiting adds no debit" (:17, :23).

**Resuming has no price yet.** A committed reply transfers ownership "exactly once" (S17, proposed; evaluator/RESUME.md:11), but "No numerical resumption price is specified" (evaluator/RESUME.md:21). The gap is left visible, not filled with an invented number.

**An observation** reduces a run record to ⟨Q, end, u, H, attempts⟩: published requests in order, the end, use counts per (name, activation), holdings, reply attempts (evaluator/OBSERVATION.md:19-25). Meter readings are observed only where a boundary opts in (L23, decided; :9).

**A resource stop**, where a compiled program stops for a resource, such as memory, and the reference goes on (section 8.5), follows decided rules: "$Q_c$ is a prefix of $Q_r$ and $u_c(x) \le u_r(x)$ for every $x$. Such a run is recorded as stopped for a resource and never as agreement" (L17). The stop record names "(a) the resource and its cause, (b) what the program was doing, (c) the artefact manifest entry and applicable bound that permit the stop; and (d) it binds the stop to the run and tracking claim", and "Missing or unchecked evidence of that permission is reported as such, not treated as permission or by itself as proof of a mismatch" (L18; both at evaluator/OBSERVATION.md:9). Rule V8 turns (a) to (d) into one status: *permitted resource stop*, *violation* or *diagnostic only* (:49), at the standing "Memory-pilot rule over the stop-record requirements" (:87).

### 12.7 Comparing two runs: cases C09 and C10

`evaluator/COMPARISON.md` turns the agreement rule and three conclusions of section 8.5 into a procedure. A *comparison* takes the reference observation, the compiled observation and the set F of fields an independent checker's record says were checked (evaluator/OBSERVATION.md:29), and returns agreement, established mismatch or incomplete. "A run is *finished* when it returned or failed; *unfinished* when it waits, was cut, stopped or ended in a fault" (evaluator/COMPARISON.md:3).

- **C1** collects *witnesses*, finite evidence of a violation, in a fixed order. Among them: a differing request, a use-once value consumed twice, differing outcomes, and a resource stop V8 calls a violation. "A fault, a runner signal or a missing record is never itself a witness" (evaluator/COMPARISON.md:21-31).
- **C2**: any witness gives *established mismatch*; otherwise *agreement* needs both runs finished and every needed field checked; otherwise *incomplete* (:33).
- **C3** lists reasons for incomplete, starting with host wait, fuel cut and permitted resource stop (:35-52).

C1 to C5 stand as "Candidate awaiting review" (:76); the decided DESIGN sentences quoted inside keep their standing (:9).

**The fixture** (evaluator/CASES-OUTCOME-COMPARE.md). Program P08 (line 69) makes a use-once token, calls the output port with the input bytes and a continuation, then calls `d4`, which takes the token apart. Start Z20 grants (64,8), and its schedule offers one empty `done` (lines 98, 140). Two manifest inputs differ only in their bound: T0's bound b0 permits memory, T1's bound b1 permits nothing (lines 163-164). The fixture supplies records, not verdicts. The verdicts below are this page's application of the rules (INFERENCE).

**Case C09** (records at lines 241-243 and 259; bundle at 300, with T0):

- The reference publishes one request (port `d5`, occurrence d2.n0 visit 1, argument v0), returns v5, and consumes the token h1 once in activation 4.
- The compiled run publishes the same request, then stops: `["resource","memory","guard0","T0",{"definition":"d0","site":"n6","visit":1}]`. Activation 0 still holds the token. Site n6 is the call to `d4` that would have consumed it.
- The checker checks F = {request, use, origin} and links the compiled guard to a runner record showing a guard branch at d0.n6, resource memory and a preallocated buffer.

Step by step: the requests agree in port, occurrence and argument bytes. V8 (a): the guard link supplies the control evidence. (b): the site is d0.n6, visit 1. (c): memory is in manifest m0 and in bound b0's permitted set, and the stop names T0, so *permitted*. (d): the compiled requests are a prefix of the reference's, use is 0 ≤ 1, and origin was checked. V8 status: *permitted resource stop*. C1 finds no witness: nothing differs, nothing was consumed twice, and the outcome tests need both runs finished. The compiled run is unfinished, so the verdict is **incomplete**, reason *permitted resource stop*.

**Case C10** (lines 244-246 and 260; bundle at 301, with T1) has the same records except that the stop names T1. V8 (c): "If M is present and ρ is missing from M's manifest or from its bound's permitted set: *established denial*, whatever T says" (evaluator/OBSERVATION.md:46). Memory is missing from b1's permitted set, so V8 reports a *violation*, witness C1.7. Verdict: **established mismatch**.

The compiled behaviour is identical; only the bound changed. A permitted stop leaves the comparison open; a forbidden one settles it.

By the same reading, in **C04** (lines 226-228) both runs wait, the compiled request carrying v1 where the reference's carries v0. Neither finished, yet the verdict is *established mismatch*: a published request cannot be unpublished.

> **Finer point.** The page names the shape: "A *safety* property is a set G ⊆ O^∞ that is closed in the prefix topology: every violation has a finite bad prefix" (evaluator/COMPARISON.md:9). A mismatch is a finite bad prefix, so "the verdict never moves from mismatch to incomplete or agreement"; "A later wait, cut, stop or fault adds a reason and leaves the witness" (:56). On this page's reading, this is the three-valued semantics of runtime verification (true, false, inconclusive) over two traces at once, for one start only (:58).

### 12.8 The older files, and a proposed method

**The triads.** Beside `evaluator/` sit nine older areas, each as RULES, GAPS and COVERAGE files: "historical draft files copied byte for byte from sealed review packages" (README.md:3, :29-64).

- **RULES-EVALUATOR.md**, "revision 17", holds "134 rules = 21 working + 113 draft" (lines 1, 31), and "All S cases are NOT RUN" (line 5). EV-114, addition, has standing "DRAFT ... no adoption", a case, and an *excludes* line naming the wrong answers it rules out, starting "Returning none on valid naturals" (lines 1664-1674).
- **GAPS-EVALUATOR.md** keeps 40 gap IDs (line 23), each with what the design leaves unstated, one deciding case, two candidate answers (or, once answered, the chosen policy and what remains) and an owner wait. E-5 takes `add(Tuple(),1)`: "natural 0" is the "Excluded contrary fallback", and "the canonical bare builtin none" the "Chosen default" (lines 89-91).
- **COVERAGE-EVALUATOR.md** maps each rule to its sources and remaining obligations.

The current pages discount the old numbers: "Old N8 examples establish neither a paired price nor a workspace bound"; old `add(1,1)` cost 5 scalar units, and "the trial invoice is (24,2)" (evaluator/COVERAGE-GAPS.md:35).

**Why gaps are kept apart.** A gap is a question the design does not settle, and "Open owner choices stay open in the gap files; decided ones are listed in `docs/design/DECISIONS.md`" (README.md:3). On this page's reading, the split keeps a rule writer's unauthorised answers out of rule files and gives the owner one place to decide from. Current pages keep the habit inline. DESIGN fixes no order between two checks before entry, and the entry page says a start with both faults "would need that order, and this page does not supply it" (evaluator/ENTRY.md:15).

**HOW-WE-SPECIFY.md: one proposal.** This design note proposes a method of specifying. Its status line: "One author's view. Not reviewed or accepted; no owner decision" (docs/design/HOW-WE-SPECIFY.md:14). Its ideas, as proposals:

- **Three kinds of binding item** (lines 31-37): a *defining text*, a program only that text conforms to; a *numbered rule*, which any subject with evidence can satisfy; a *declaration*, taken as true.
- **One case and one excluded outcome per rule**: "One concrete input with the outcome the rule requires, and the nearest wrong outcome it rules out" (line 72). Each rule names its origin; one origin is a **gap**, where "the design does not say, and the specifier had to choose", and "A gap rule can't be approved until a design amendment or an owner decision gives it one of the other three" (lines 77-79).
- **Seeded faults from the rule**: "The fault to seed is the rule's own excluded outcome, made into a wrong subject. It is not a random edit to the code" (line 239).
- **When rules are needed**: for a change that can alter what a run observes, what is admitted, a manifest, a reading of evidence, a format two builds must agree on, or the trusted base. "Anything else goes by test alone" (lines 257-265).
- **Evidence records** with the transfer account of section 12.3; "A compared count of 0 has checked nothing, whatever the command returned" (line 159).
- **Writers kept apart**: cases written "From the rule's text alone", and defining texts by another author "from the approved rules alone" (lines 210-212).

## 13. What runs today

These three parts of the repository run tiny Loom programs and report what each step cost. They differ in what they read, how they charge, what they cover and how much of them has been checked. The table introduces the native path at M1; section 13.6 records its later M2 pieces.

| | Reference evaluator | Milestone B driver | M1 compiler slice |
|---|---|---|---|
| Where | `reference/ocaml/` | `compiler/`, the `loom-b` driver | `compiler/m1/` |
| Reads | in program mode, a *start document*: a resolved program as JSON, with its input, grant and observer | a text file in a provisional notation, with entry, input and fuel as arguments | five resolved programs; at run time, the reference's own start documents |
| Writes | JSON lines: a record per reached event, then one final record | one JSON report | C, a checked Windows executable, and from it a record stream meant to equal the reference's |
| Budget | two allowances, work W and construction C | one fuel number | work only: (1,0) per event, as the reference charges these events |
| Standing | PARTIAL; the independently reviewed scope is narrow (13.6) | `[built: milestone B, partial]` (D:39) | PARTIAL for the bound edition; full qualification is separate (13.6) |

**How they fit the design.** The design defines a run by its evaluator (section 11) and requires a compiled run to agree with the reference run, with one exception: it may stop earlier for a resource its manifest names, and such a run is recorded as a resource stop, never as agreement. A comparison ends in one of three conclusions: agreement, established mismatch, or incomplete (D:1240-1248, D:1260; sections 8.3 and 8.5). The OCaml reference evaluator is the executable reading of that evaluator, as the specification pages spell it out (section 12). M1 is the first compiled code compared with it. Milestone B predates M1: it is the "partial first build" of D:39, whose single-fuel price table appears in section 11.3.

### 13.1 The reference evaluator

Its README says what it is not: "The production compiler is a separate implementation" (`reference/ocaml/README.md:3`). It is an OCaml interpreter that tries to be exactly right about what a program returns and what each step costs. In this page's reading, speed is not a goal.

**What goes in.** In program mode (including the bounded runs in `b13` and the separate `b13-author` controls), one start document per run. The reviewed `baseline` suite uses the earlier graph and obtained fixtures of `GRAPH-INPUT.md`, and `b16` an admission fixture (`reference/ocaml/README.md:7,28-41,65-67`). First, some words (`reference/ocaml/PROGRAM-INPUT.md:11`): a *site* is one occurrence of an expression in a definition, named like `top.body`; a *pool reference* names an entry of the *catalogue*, the finite set of values the document writes (the `pool` member maps references to entries); a *handle* is the name under which the caller offers an input. A *resolved* program "has every name already replaced by what it denotes": a local read names its binder, a call its definition, a literal its pool entry.

The document holds the program, the pool, an admission map from handles to pool entries, the offered handles, the grant, the declared choices, a selected event and context labels (`PROGRAM-INPUT.md:19-31`). A program node is a short JSON array such as `["local", binder]`, `["literal", reference]` or `["call", definition, [site, …]]`. There are also nodes for lets, tuples, cases and case analysis (`:33-41`). The *profile* fixes which operations have prices. Entry and reads are priced in `b2-pair`. Ordinary calls get a price in `b3-pair`, where lets are structural. Tuple and case formation get prices in `b4-pair`. Both `b4-pair` and `b8-pair` support structural case analysis with `admission_mode`. The rule trial belongs to `b4-pair` (`:23-24`, `:49`).

**The budget.** The grant has members `W` and `C`, each an exact natural. "An absent member is an absent limit, not zero" (`:28`). Prices are quoted as a pair (work, construction) (`:76-80`):

| Event | Quote | Check |
|---|---|---|
| Top entry, local read, literal read, supported ordinary call | (1, 0) | WorkCheck |
| Tuple of j fields | (s + j + 1, j + 1), s the sum of the fields' argument contributions | PairCheck |
| Case | (a + 2, 2), a the payload's argument contribution | PairCheck |

"A formation whose content already exists returns the existing reference and still pays in full, except on `a3a-pair` and `a3b-pair`, where every formation makes a new value. The first refusal ends the run; the stop names its own site and visit" (`:85`). These are trials: "For batches 2, 3, 4, 6 and 14 the rules above are the trial rules of the installed evaluator pages. This file adopts nothing" (`:159`).

**Observers.** Each run is made for one *observer*, which decides what the caller may see. "The ordinary observer sees the return or stop" (`reference/ocaml/README.md:7`). The linked exact observer also sees the debit of the event named in `selection` and the balance just after it. "A valid selection without a commit gives (0, 0) and the pair available at the end" (`PROGRAM-INPUT.md:84`).

**What comes out.** A start with exactly one defined refusal yields one `pre-entry` record "before any event or projection" (`:55`). Refusals concern configuration (such as "an absent required grant"), admission (such as "an unadmitted handle") or profile (an operation with no price row) (`:57-61`). An admitted run writes one `private-event` record per reached event (plus structural records in some modes), then one `public-projection`, each "one JSON object on one line with its members in name order" (`:72`). The *projection* is the observer's final record: a returned value, a stop, or, for a definition by rules that no rule matches, a `failure` (`:94`).

**Exit codes.** All of those outcomes exit 0, refusals and stops included (`PROGRAM-INPUT.md:65`; `run.py, run, lines 1227-1230`). A tool error is different. It covers a malformed document, a start with several established pre-entry faults, a start that a tool limit refuses, and a malformed truth value met during a run (`:65-70`; `src/program.mli:16-19`): "A **tool error** exits with code 2 and a diagnostic on stderr", and "Exit 2 voids the entire prefix. Consume a program purchase only after exit 0 and its complete projection or pre-entry report" (`:65`).

**What it covers.** The [suite table](../../reference/ocaml/README.md#suites) lists all thirteen suites. The 47-start `baseline` runs Add and Sub on small graphs. Other suites cover reads, calls, `let`, tuples, cases, rules, guards, admission reports and, in `b8`, division and comparison; `a3b` runs edition 3. [I5](../../reference/ocaml/README.md#text-first-i5-candidate) adds partial B13 coverage with author evidence only. Its 18 certificate purchases and 22 bounded program starts (27 reading variants under two observers) give 72 purchases. The 16 separate author controls add 32. Read the [loop status](../../reference/ocaml/PROGRAM-INPUT.md#b13-and-e1-fueled-runs) even on exit 0. Reading A can leave the answer undecided or hit the 4,004-event cap. Reading B refuses a missing turn price before entry.

**Tool limits.** A document may have at most 64 open arrays or objects, a "provisional tool limit" (`PROGRAM-INPUT.md:15`). With no established pre-entry ground, the tool checks live sites of reached definitions. In `b4-pair` and `b8-pair` it excludes a direct analysis, including one reached by following let bodies, in a field, payload, written call argument or either operand of B8 compare or divmod. This applies even to a paid arm. An enclosing analysis may take the result as its subject. A separate check covers possible unmatched failure in primitive and arithmetic operands and loop bounds, seeds and bodies. No current profile can trigger that second refusal. In a subject, field or payload the original committed failure propagates (`PROGRAM-INPUT.md:67-70`).

> **Finer point.** Values and grants are exact at every size: naturals are "limbs in base 2^30, least significant limb first" (`reference/ocaml/src/nat.ml:3`). The bookkeeping is not: "The implementation still uses machine integers for event counters, activations, commit ordinals and formed references" (`PROGRAM-INPUT.md:84`). One source builds two images: a *probe* image that logs every read of a stored value, and every step that changes what a run keeps, to stderr, and a *regular* image whose stderr carries only a tool error's diagnostic (`reference/ocaml/src/program.mli:21-46`). `run.py` binds both images' stdout to one expected identity per suite (`run.py, run, lines 1254-1266`), so instrumentation that changed the output would be caught. In this page's reading, the regime is golden traces judged by byte identity on a pinned toolchain, not a property-tested interpreter; for the reviewed baseline the goldens were themselves matched against independently derived traces (`README.md:55-59`).

### 13.2 A worked example: five starts of one program

One of the smallest programs in the suites is P1, displayed `top(x) = x`: "a local read whose resolved target is the parameter of `top`" (`evaluator/CASES-ENTRY-READ.md:9`). The display is "for orientation only" (`:5`). The runs below are rows of a specification cases page, not a DESIGN "Case:"; their standing is given after the table.

Start T01, exactly as stored (`reference/ocaml/b2-program-starts.json:2`):

```json
{"batch":"B2","start":"T01","context":{"admission":"A0","admission_map":"i1=nat:5","build":"B0","descriptors":{"canonical":"K0","hash":"H0","profile":"b2-pair"},"export":"b","program":"P1","schedule":"no-external-interruption","scope":"serial-root"},"pool":{"v0":5},"admissions":{"i1":"v0"},"offered":["i1"],"grant":{"W":1,"C":0},"declarations":{},"program":{"entry":"top","definitions":{"top":{"parameters":["p0"],"root":"body","sites":{"body":["local","top.p0"]}}}},"selection":["top","body",1]}
```

The program has one definition, `top`, with parameter `p0` and one site, `body`, which reads `top.p0`. The pool holds `v0` = 5. The caller offers handle `i1`, which the admission map binds to `v0`. The grant is one unit of work and no construction. The selection asks the linked exact observer about the event at `top.body`, first visit. The `context` strings are labels copied into each record.

What happens:

1. **Before the meter starts.** The handle is admitted and the input interned, "before execution, outside the grant" (`evaluator/CASES-ENTRY-READ.md:85`).
2. **Entry.** The top entry requests (1,0). W = 1 covers it, so it commits. The balance is (0,0).
3. **Body.** The local read requests (1,0). W is 0, so the work check fails and the run stops at `top.body`, visit 1. The refused read debits nothing; the entry's debit stands.
4. **What each observer sees.** The ordinary observer sees a work stop. The linked exact observer's selected event never committed, so it gets debit (0,0) and the final balance (0,0).

The other starts change one thing at a time. T03 grants W = 2. T05 grants W = 0. T17 has an empty pool and admission map (`"pool":{},"admissions":{}`). T18 writes `"grant":{"C":0}`, with no `W` at all (`b2-program-starts.json:4,6,18,19`). The cases page records (`evaluator/CASES-ENTRY-READ.md:20,22,24,36,37`; *Commit* is a paid event, *WorkCheck* "a refusal at work preflight", `:16`):

| ID | W,C | Reached events | Committed | Remaining | Ordinary | Linked exact: debit · available |
|---|---|---|---|---|---|---|
| T01 | (1,0) | entry Commit · local WorkCheck | (1,0) | (0,0) | work stop | (0,0) · (0,0) |
| T03 | (2,0) | entry Commit · local Commit | (2,0) | (0,0) | return 5 | (1,0) · (0,0) |
| T05 | (0,0) | entry WorkCheck | (0,0) | (0,0) | work stop | (0,0) · (0,0) |
| T17 | (2,0) | none; admission refusal before entry | — | — | none | none |
| T18 | (not supplied, 0) | none; configuration refusal before entry | — | — | none | none |

T03 returns: the selected read commits, so the linked exact observer sees its debit (1,0) and the balance just after, (0,0). T05 and T18 make the meter's point in one pair: "T18 · T05 separates an absent required limit from W = 0, a valid grant that reaches the entry and is cut there" (`:41`). Zero is a budget. A missing number is a fault in the start, refused before anything runs.

**Where these rows come from.** The page is tagged "SOURCE · finite outside-model conformance" (`:3`). A separate model, not the OCaml evaluator, produced them, and an independent trace comparison "independently derived the private records and both observer views for each admitted start and matched them to the capture" (`:81`). The page marks "Project evaluator execution" NOT RUN (`:87`). The OCaml evaluator now runs the same 18 starts as its `b2` suite (`reference/ocaml/README.md:32`). The README records that run as author evidence only (`:61`); what the later I3b and I4 installs re-measured is not recorded in the repository (section 13.6). Its output is stored only as a SHA-256 and a byte count (`reference/ocaml/run.py:327`).

> **Finer point.** Several conventions here are trials: "P-Top remains PROPOSED, since DESIGN writes no top-entry judgment. The (1,0) prices of `b2-pair` remain candidate prices", and "export `b`'s requirement of both limits" is a PROPOSED trial convention (`evaluator/CASES-ENTRY-READ.md:89`). So T18's refusal rests on a proposed rule. T03 and T04 return the same 5 through a local read and through a literal; "Only their private records separate them" (`:73`). Which refusal wins when one start has both a configuration and an admission fault is open, and NOT RUN (`:43`).

### 13.3 The milestone B driver

Milestone B is "a reader, a checker, an evaluator with a fuel meter and a file driver" for first-order definitions over naturals with `add`, `sub`, `mul`, tuples and calls (D:39, `[built: milestone B, partial]`).

**What goes in.** A text file and arguments (`compiler/DRIVER.md:10`, proposed):

```text
loom-b --program FILE --entry WORD --input NAT --fuel NAT [--max-source-bytes NAT] [--max-value-bytes NAT]
```

The file uses a tiny notation: `def`, a name, bracketed parameters, `=` and one expression (`compiler/READER.md:11-19`). It is a bootstrap notation, not Loom's syntax. The owner's record says the bootstrap reader uses these words "provisionally. The spellings stay the owner's to change; no final written form is chosen" (DECISIONS:118).

**What comes out.** One JSON report on stdout. "A return uses `returned/value.returned` and exit 0 ... A fuel stop uses `out_of_fuel` and exit 2 ... A refusal uses `refused` and exit 3. A tool fault uses `tool_error` and exit 4" (`compiler/DRIVER.md:41`, proposed). So exit 2 means out of fuel here, but a tool error in the reference evaluator.

**The budget.** One fuel number. Each event is billed as four exact parts: arguments A, result reservation R, temporaries T and work W, and "The full charge is `A + R + T + W`" (`compiler/METER.md:9`). Entry, a literal, a local read and a call cost 1 each; arithmetic is priced by the bit lengths of its operands (`:13-21`). "If the balance is short, the operation spends zero and performs no construction or lookup. All earlier debits stand" (`:30`). The owner approved building the meter, but the page says in bold: "**The prices are provisional and have not been adopted by the owner.**" (`:3`).

**An example.** The first fixture, `paper.R-identity`, runs `def main[x]=x` with `--entry main --input 4 --fuel 2`. Its expected report: status `returned`, exit 0, balance `["2","2","0"]`, value 4 (`compiler/fixtures/driver/cases.jsonl:1`). Entry and the read of `x` cost 1 each, so fuel 2 pays exactly. A worked stop: multiplying two sevens is billed "A/R/T/W of 6/6/0/9", 24 in all with entry and two literals, so "At fuel 23 the driver must stop at the multiply ... with 20 left" (`compiler/CONFORMANCE.md:77`).

**What it covers.** The conformance contract is PROPOSED (`compiler/CONFORMANCE.md:3`). It "submits 90 distinct cases to the real CLI" (`:178`), checks arithmetic against a separate decimal oracle that "imports no evaluator code" (`:73`), and requires planted faults, such as a wrong sum, to fail (`:182-204`). "General evaluator soundness, capacity, mutable sequences, use-once values and the wider S-case sweep lie outside these finite comparisons" (`:206`).

> **Finer point.** Milestone B is a separate OCaml program from the reference evaluator; do not merge the two. One has a fuel scalar with an A + R + T + W invoice and reads text; the other has a paired (W, C) grant checked work first and reads resolved JSON. Both price tables are provisional. Milestone B's fixtures hold readable expected reports, not only hashes. Its README is stale: it still says the code "does not implement the evaluator or read Loom programs" (`compiler/README.md:3-4`; `docs/about/WHERE-TO-PICK-UP.md:12`).

### 13.4 M1: the first native compiler slice

M1 turns five tiny programs into native Windows executables and runs them on the reference's start documents. "The five separately checked cases on the private Windows x64 edition are P1, P2, P4, P01 and P02" (`compiler/m1/printer/README.md:15`). It accepts only the `b2-pair` and `b3-pair` profiles (`compiler/m1/m1_graph.ml:167`), and its runtime tests name starts such as `B2/T03` (`compiler/m1/runtime/tests/make_inputs.py:73-74`). So, in this page's reading, P1, P2 and P4 are B2's `top(x) = x`, `top(x) = 5` and `top(x) = 18446744073709551616` (`evaluator/CASES-ENTRY-READ.md:9-12`), and P01 and P02 are B3's programs in which `d0` calls a two-parameter `d1` with its parameter and the literal 5, in one order or the other (`evaluator/CASES-CALL-LET-ARGS.md:40-43`).

**The pipeline.** Each stage writes a *receipt*, a record of the exact bytes it read and produced, which the next stage checks.

1. **Read and manifest.** The stages are "`Read`, `Mean`, `Manifest.bound`, `Represent.closure`, `Represent.bound`" (`compiler/m1/README.md:40`), named after the design's stages (section 8.1). Exit 0 gives a receipt, 1 a refusal naming "its first failing stage", 2 an invalid command or I/O failure, 3 host capacity exhaustion (`:21`).
2. **Lower.** "The paid form grammar contains only enter, local, literal, call and return" (`compiler/m1/lowerer/README.md:36`).
3. **Check.** A separate checker compares the form with the resolved graph and the runtime's declarations. It "produces no C and runs no subject" (`compiler/m1/checker/README.md:17`).
4. **Print C.** `program.c`, plus a `source-map.json` tying C byte ranges back to source occurrences (`compiler/m1/printer/README.md:13`).
5. **Compile and compare.** A pinned GCC builds the executable, and `machine.py` "compares opcode, width, operands, direct destinations and data directives in preserved assembly against Microsoft disassembly and actual PE bytes" (`compiler/m1/machine/README.md:26`).
6. **Launch.** The program's startup "writes one ready byte to a dedicated inherited handle, closes that handle and blocks on stdin before it calls the subject" (`:9`, for the C control; the M1 child does the same, `compiler/m1/integration/child.c:28,360`). Meanwhile `launcher.py` checks the loaded process: mapped files, section contents, relocations and every import slot. "The child receives stdin only after these checks" (`:28`).
7. **Run.** The runner takes the full reference start document and refuses with `MISMATCH` if its program, profile or referenced literals differ from the compiled subject (`compiler/m1/integration/m1_run.py:29-31,57-60`). The child gets the document minus its program, plus the subject's hash and the observer (`:64-66`), and writes "compact key-sorted JSON in binary mode with one LF" (`compiler/m1/runtime/INTERFACE.md:43`).

**Outcome words.** "`MATCH` denotes correspondence for the declared static ranges. `ATTESTED` denotes a completed capture on the verified process. `MISMATCH` records a concrete differing field. `INCOMPLETE` identifies a missing binding or unsupported case. `CAPPED` identifies a reached bound" (`compiler/m1/machine/README.md:30`). The run tool exits 0 only on `ATTESTED` (`m1_run.py:120`). `ATTESTED` does not mean the output is right: "The reference observer and the comparison of native outcomes with reference outcomes belong to the later measurement and comparison pieces" (`machine/README.md:22`).

**The budget.** The M1 runtime charges top entry, local read, literal read and binary call (1,0) each, as the reference does (`compiler/m1/runtime/INTERFACE.md:34-39`). "The four fixed rows make the cumulative debit exactly (paid prefix length,0)" (`:41`), and "The grants, selected visit and value payload are exact beyond a machine word" (`:45`). It also has endings outside the semantics: a storage or sink error "reports `M1_INCOMPLETE`" (`:43`), and a deliberately injected allocation failure gives `M1_INJECTED` (`:53`).

**Standing.** M1 was installed as a PARTIAL milestone. Its install card, copied into `docs/about/examples`, lists the gates: three source reviews and an account check by team members other than the author, all clear, and a measurement in which "all 56 positives and the linked control match the reference, and all 38 fault selections reach their expected outcomes" (`docs/about/examples/1-card-codex-y-0211-m1-install.md:17`). Not every gate examined the installed bytes: the account check and the first source review were of edition R3, the second review of R4-R4 and the last a delta check, and the measurement came in two packages (`:42-54`). The install card's non-claims at that time included the following. "integrated ownership cleanup on the allocation-failure path is not witnessed; no separate comparer or decoder yet; the 10 out-of-scope readers are unchecked; no physical or retained-state qualification; no M2" (`:73`). Installing it as PARTIAL "under the owner's lighter-review route" (`:69`), with the cleanup gap as a non-claim, was the coordinator's decision, not the owner's (see section 13.6 for the later PARTIAL disposition). The owner chose the exact on-disk image profile (`compiler/m1/machine/production_profile.py:1`) and the method and deadline of the ten reader checks (`compiler/m1/OPEN-ITEM.md:5`).

> **Finer point.** In this page's reading, M1's trust story is translation validation, not a verified compiler: each artifact is checked against the one before it, except that GCC's translation of the printed C into assembly is pinned and recorded but not checked; `machine.py` starts from GCC's preserved assembly (`compiler/m1/machine/README.md:7,26`). `machine.py` and `launcher.py` correspond to two of the design's three links between source and machine, decoding and the check at load (D:931, decided; section 8.1). The third, the tracking claim, is not what they test; the run comparisons are finite evidence bearing on it. Controls come as *twins*: a good build and one with a single planted fault that must be caught. In one review, "One changed bit in the production exception table" gave "MISMATCH on .pdata, directory index 3" (`docs/about/examples/3-review-codex-m-m1-delta-check.md:17`).

### 13.5 Two runtime pictures: the papers and M1

The specification holds two papers on the library that generated C would call, `RUNTIME-C-INTERFACE.md` and `RUNTIME-C-OPEN.md`. They treat metering differently from the M1 runtime. Both are given as written.

**The papers.** The interface paper's first line: "PROPOSED — Paper draft complete for review: a conditional C1/C2 export inventory, with later operations held; no ABI selection, implementation, adoption, development resumption or C-route qualification" (`RUNTIME-C-INTERFACE.md:1`). They describe a candidate "recommended for review", called P, with 25 C exports, four of them held (`:22-24`). "All dynamic controls Q01–Q12 remain NOT RUN" (`RUNTIME-C-OPEN.md:35`). On metering, a sentence tagged SOURCE, drawn from an earlier proposal and its review, says: "Three spaces stay separate: exact represented naturals, bounded physical capacities/counters, and exact reference invoices. The compiled runtime carries no semantic fuel" (`RUNTIME-C-INTERFACE.md:194`).

**The M1 runtime.** Also PROPOSED: "This is the private calling contract for the five M1 subjects" (`compiler/m1/runtime/INTERFACE.md:5`). It charges work, (1,0) per event (`:34-41`), and names when the arithmetic price split is due for reconsideration: "at the first compiled arithmetic refusal, its equivalent in a second evaluator, or a change to quote inputs" (`:55`).

The texts answer different questions, and neither mentions the other. The papers sketch a general runtime; M1's contract covers five programs whose record streams, work cuts included, are compared with the reference's.

> **Finer point.** The design leaves room for both. A fuel-cut run "shows no agreement, and no disagreement beyond what its completed prefix has already established" (D:1240, decided), and "Whether every optimizer rule must preserve an exact reference-budget verdict across compiled builds remains open" (D:2418). In this page's reading, a runtime that reproduces the reference meter, as M1's does, lets a work-cut run be compared event for event up to the cut. That is still not agreement in the design's terms (section 8.5): it shows only that the compared prefix holds no mismatch.

### 13.6 The evidence, plainly

**The reference evaluator.** "**PARTIAL.** Independent source and account review, native rebuild, trace comparison and witness decoding cover the named R2 edition, which is this directory before the text-first increment 1, and 47 starts under both observers. The 94 runs produced 150 witnesses, 92 projections and two pre-entry refusals" (`reference/ocaml/README.md:57`). A *witness* is the ordered list of private records for one reached event (`evaluator/CASES-ENTRY-READ.md:3`). "The receipt is limited to these graphs, operations, observers and grants. Whole-slice conformance, production-compiler acceptance, resource qualification on real workloads, an official demonstration and stage advancement remain open" (`README.md:59`).

The next two increments, which hold the `add-grid`, `b2`, `b3`, `b4`, `b6` and `b14` suites, are "author evidence only": "no independent review, no acceptance and no conformance claim" (`:61` and `:63`). So 13.2's example, run by the OCaml evaluator, is author evidence.

The repository's commit titles label two later ports PARTIAL too: B15's guards (pilot I3b) and B8's division and comparison (pilot I4). `reference/ocaml/OPEN-ITEM.md:7` records that the owner's exception for I3b still required "canonical-output checks, source and account review and measurement". The [reference guide](../../reference/ocaml/README.md#text-first-i4-candidate) describes the B8 suite under its historical candidate heading. The later I5 evidence is author-only.

The R17 source gate retained **10,704** of 10,870 candidates on the R12 stage (`reference/ocaml/OPEN-ITEM.md:9`). The I4-R5 intake included 77 inherited guard-flow findings (lines 196-205). The [I5 closure](../../reference/ocaml/OPEN-ITEM.md#i5-guard-flow-closure) accounts for 58 by gate rules and 19 by identity edits. The patched stage has zero in-scope guard-flow rows against I4 and I5. Other candidates remain open, 8,815 against I4 and 2,073 against I5. Written order is local to this implementation. First-reported error order remains open. The I3b backlog still needs area-by-area closure before I10.

**M1.** The install card cited in 13.4 describes that earlier installation. The [later M1 ledger](../../compiler/m1/OPEN-ITEM.md#m1-gate-closure-at-the-partial-tier) records the following results for the bound PARTIAL edition.

- Production has 94 passes and one unresolved row, 076. The development good twin shows the internal transfers. The separate development Stage witness counts for cleanup at PARTIAL through a same-point and same-path comparison with identical public output. Production internals were not observed.
- The independent piece 8 comparison and decoding cover 95 production and three development captures. Of the 98, 97 agree, none contradict and one remains unresolved.
- All ten reader checks on recorded structures are met, including the narrower linked COFF layout and extent check. Physical decoding, live OS tests and full independent qualification remain outstanding. The ledger retains earlier nonpasses and grants no real-workload safety, capacity or protection claim.

**M2.** The [milestone 2 ledger](../../compiler/m2/OPEN-ITEM.md) records PARTIAL exits for A-1a (metered Add, Sub and reads) and A-1b (ordinary calls and `let`). At A-1a's exit the owner explicitly left F5, a launcher cleanup finding, open; A-1b records its repair. The older G2 nonpasses and unresolved production row 076 remain visible. The ledger lists what each measurement included; the A-1b measurement gives no compiled A-1c credit. These exits do not qualify full acceptance, real-workload safety, capacity or protection.

**Milestone B** is `[built: milestone B, partial]` (D:1898), under a PROPOSED contract and unadopted prices (13.3).

"Every Loom milestone so far is PARTIAL" ([How Loom was built](HOW-IT-WAS-BUILT.md#how-work-moved)). Each PARTIAL covers what its receipt names and nothing more.

### 13.7 Can you run it yourself?

The reference evaluator, yes: [Run it](../start/RUN.md) shows how, in a browser or on Linux. The authors' recorded build and the compiler, not easily, because that tooling runs only on Windows.

- **Windows only.** `main` in `reference/ocaml/run.py` refuses to run on any other system.
- **A hash-locked toolchain.** Before compilation, `build` calls `verify_inputs` for 191 distribution entries and 25 link inputs. It also checks the staged sources. Use the recorded Windows x64 OCaml 5.5.2 and MinGW-w64 GCC 16.2.0 distribution.
- **A byte-identical executable.** In `run`, a mismatch against either the reference profile or the build receipt produces `capture.json` with zero runs and an error before fixture execution (`run.py`, `run`).
- **Hash-only expected outputs.** Each suite's expected output is a byte count and a SHA-256 (`run.py`, `REFERENCE_RECORDS`), with no readable record beside the starts (`docs/about/WHERE-TO-PICK-UP.md:10`).
- **Hard-coded paths.** `compiler/build.py:25-28` fixes the toolchain folder `C:\LoomBuild\toolchains\ocaml-check-20261117-1500`, a build root, and a build-lock script outside the repository. `compiler/m1/machine/production_profile.py:5` pins a toolchain file too.
- **Missing helpers and inputs.** M1's commands run under a memory-cap script that is not in the repository (`compiler/m1/README.md:12`), and its five programs and expected results come from a sealed packet outside it: "Without it, M1 cannot be rerun from a clone" (`docs/about/WHERE-TO-PICK-UP.md:9`).

What a reader can still do:

- **Read the code.** The evaluator is plain OCaml in `reference/ocaml/src/`, linked in the order `reference/ocaml/README.md:22` gives, after a staging step in `run.py` (`stage_sources`). It builds on Linux ([Run it](../start/RUN.md#the-reference-evaluator-on-linux)).
- **Read the starts and expected outcomes.** The suite inputs are JSON files in `reference/ocaml/`. For case-page starts, look for readable tables like the one in 13.2. The separate `b13-author` controls have no case page.
- **Run one start by hand.** The evaluator takes a start directly: `evaluator.exe <purchase-key> <observer> program <hexadecimal encoding of the document bytes in UTF-8>` (`reference/ocaml/PROGRAM-INPUT.md:6`). A build made another way must reproduce that staging: choose the regular `probe_switch`, strip the probe-only regions and rewrite the marked comparisons (`run.py`, `program_profile`, `guard_profile` and `stage_sources`); compiled as written, some natural comparisons would use OCaml's polymorphic order. Such a build fails `run.py`'s identity checks, but its projections can be compared by hand with the cases pages.
- **Check milestone B by eye.** Its fixtures hold readable expected reports (`compiler/fixtures/driver/cases.jsonl`), though its build commands load `compiler/build.py`, with its hard-coded paths, and pin that file by SHA-256 (`compiler/naturals_build.py:17-18,29-31`), so changing the paths also means rebinding the pin.

## 14. The plan: slices, the SRE, SkeinLab and the optimizer

Part V of the design is the plan. It sets the order in which the compiler is built, as five end-to-end slices, and it describes three pieces of machinery outside the plain compiler: the **SRE**, the research client **SkeinLab**, and **the optimizer**. Work toward slice 1 has started, and section 13 says what runs. Everything else here is design text only. The SRE, SkeinLab and the optimizer are on paper, and none of them is trusted (D:1615, decided; section 10.2).

### 14.1 Five slices, each a whole compiler

A **slice** is a version of the compiler that goes all the way from source text to machine code, for a small language, with its own finish line.

Every slice ends with three checks: "the compiled program and the reference run agree on generated inputs; the artefact's manifest $\mathcal{M}$ is printed; the two builds of the evaluator agree" (D:2181, decided). *Agree* has the meaning of section 8.5. "In slices 1 to 3 every claim is settled by a run" (D:2181, decided). One rule shields the early slices from the later research tools: "Nothing inside slices 1 to 3 is decided for the sake of the Structural Representation Explorer (SRE) without coming to the project owner as its own choice" (D:2181, decided). The owner's recorded reason is that making the SRE the goal too early could bend every early decision toward it, rather than toward what is best in general (DECISIONS:645).

The contents and finish lines in this table are decided (D:2188-2190, D:2228, D:2237, D:2244, D:2247).

| Slice | Adds, end to end | Done when |
|---|---|---|
| 1. Evaluator and store | The evaluator, built twice; the store; four kernel programs; a plain path to machine code with boxed values | Both builds agree; compiled programs agree with the reference run; the use-once check agrees with the reference run's counts; the root manifest names the backend, lowering and reader |
| 2. Claims and interpretations | A status for each law at each interpretation; effects with handlers; the full use-once check; a first rewrite proposer | A fold over the integers is split, the same fold over floating point is left alone, and the refusal names the failed law and what would lift it |
| 3. Forward representations | A machine theory for words and memory; tracking clauses; guards; ranges | A sum over words runs with one guard per element, and none where ranges are known; a representation exact only for what one client reaches is accepted for that client and refused for another |
| 4. Evidence | The derivation checker, which "enters the trusted base here" | One guard is removed by a theorem, one run record is replayed by both builds, and the cost of replay is measured |
| 5. Planner and second target | Costs read from the manifest polynomial; a second machine theory; "graphs under two spectral names" | (i) No trusted program changed since slice 4; (ii) "a proof arrives and a plan changes with no edit to the source"; (iii) an algorithm is substituted under a theorem at one interpretation, and refused at a second where a law is *no* |

**Slice 1** is the plain compiler: it "needs no foundation, no derivation, no representation but the default, and no planner" (D:2190, decided). The backend, lowering and reader stand in the manifest by name "because nothing has evidence yet". "The full comparison with compiled programs in slice 1 remains due" (D:39). The proposed test protocol also tests the tester: "Separately test deliberately wrong lowerings: each must establish its expected mismatch" (D:2221, proposed).

**Slice 2** lets laws license rewrites. Splitting a fold, say summing two halves of a list and adding the parts, is right only if the addition is associative. That holds over the integers and fails over floating point. The refusal names the failed law and what would lift it: "in this slice, the $\mathsf{unknown}$ laws on the refused licence" (D:2228, decided). The design's illustration, which has no standing: "with $x = 2^{53}$, $y = 1$, $z = -2^{53}$ both groupings of the integer sum give 1; in binary64 with rounding to nearest, ties to even, $(x + y) + z = 0$ and $x + (y + z) = 1$." The reason: $2^{53} + 1$ lies halfway between two doubles and rounds to the even one, $2^{53}$.

**Slice 3** brings real data layouts. Each addition of machine words needs an overflow guard, unless a range representation (section 6.6) shows the sum stays small. The second finish item follows from section 6.1: a representation is judged against what its client can reach, so one holding can be right for one caller and wrong for another.

**Slice 4** adds proof. Until then a law is *yes* only by a run (section 10.7).

**Slice 5** adds the planner, an untrusted proposer of plans (section 7.7). On this page's reading, item (ii) is the design's central promise in one sentence. Status is read from the evidence when asked (section 7.2), so a new proof in the store can license a new plan with the source unchanged. For item (iii) the design names finite evidence, under a separate tag: "An independently recounted finite run (§23.2 row 25) covers all 1,100 simple labelled graphs of up to five vertices: the three laws hold of forests and the algorithm is licensed, and for matchings it is licensed at the 173 graphs where the laws hold and refused at the other 927. That evidence covers those graphs. Check (iii) still requires the theorem in the language" (D:2247, proposed). On this page's reading of row 25 (D:2651), the algorithm is the greedy method and the three laws are those of a matroid (section 14.6). The 1,100 are the labelled graphs on zero to five vertices, $1 + 1 + 2 + 8 + 64 + 1{,}024$ *(this page's arithmetic)*. And on item (i): it "does not show that what is trusted did not grow: a second machine theory is a declaration the build takes as true ..., and an unchanged hash shows the same bytes and no more" (D:2249, proposed).

> **Finer point.** The deliberately wrong lowerings are mutation testing of a differential-testing harness (this page's reading): agreement on correct lowerings says nothing about a harness that accepts everything. And claims quantified over a sort parameter wait for slice 4, because "checks for individual sorts do not establish it for every sort" (D:2183, proposed).

### 14.2 The SRE: an explorer of representations

"SRE is the Structural Representation Explorer, the part that builds and checks representations. It is shared infrastructure for two clients: SkeinLab, a metaprogram that is not part of the compiler, and the compiler's optional optimization paths, called the optimizer until the project owner names them" (D:2274, decided). "The SRE builds, checks and combines representations of objects. SkeinLab uses the SRE to find questions, laws and theories. Both are libraries and proposers over the store. Neither is trusted: whatever either establishes is a claim that a kernel program checked. Nothing in the rest of the design is specific to them, and the compiler is the first client of every construct they use" (D:2281, decided).

Its scope is as wide as the word *representation* (section 6.2): data layouts, analyses, invariants and quotients, embeddings, approximate fits, late choices, the machine code for a term, enumerations of a set given by a predicate, and other algorithms for the same function. It takes any object (D:2302, decided): "a closed term $t$, an interpretation $\iota$ of any theory, or a black box with a set of questions". With it come "an open registry of families, each a target theory with a proposer of representations into it", a **census** for each theory (a recorded, enumerated set of inputs, with how it was drawn), and a budget. A **question** is "an operation from the object's sort to a sort the client can read" (D:158, proposed), such as "how many edges?" asked of a graph.

So the SRE is neither a search engine nor an optimizer. It is the design's general machinery for finding, checking and combining descriptions of an object that keep what chosen questions need and drop the rest. Cheaper code is one use of it. Mathematical structure is another. The aim on record is "a full SRE, first for graphs with infrastructure toward other structures"; only a narrower search for swap rules between small graph patches was set aside (DECISIONS:228-229). That aim adopts no design by itself.

**It proposes; checks license.** Abridged from the design's table (D:2287-2296, every row decided):

| The SRE submits | Who decides | The planner may then |
|---|---|---|
| A representation | The kernel, by sort preservation | Keep it as a proposal |
| That this name names this object | The kernel, or a verified checker | Use the name for the signature's questions |
| That the name answers this question | The kernel, on a derivation or an enumeration with a covering fact | Replace the question by its tracker in scope |
| That it does not: one name, no common answer | The kernel, by computing | Never use that name for that question |
| A width or a distortion | The kernel, or an exact-arithmetic checker | Use the answer at that width |
| An estimate | Nobody | "Nothing: it guides search only" |

"The kernel" means the small trusted programs of section 10.2. A **covering fact** says that an enumeration misses nothing (section 7.3). The last row keeps heuristics honest: an estimate steers where to look, never what is believed.

> **Finer point.** On this page's reading, the SRE shares with superoptimizers a large search whose candidates go to a checker (the split of section 7.7), and with equality saturation a large space of equal forms, though Loom moves correctness out of the e-graph and into the checker. But it searches relations from any object into any target theory, with a claim per question, not only programs equal to a program. The design's remark on e-graphs fits the whole SRE: "An e-graph is a proposer's working memory and is not where correctness lives" (D:2436, proposed).

### 14.3 Sheets: coarsest is not cheapest

For each representation the SRE returns a **sheet**: "one line for each question already named ... A line says whether the answer is exact, within a width, one-sided or not given; it carries the claim and its cost, and says so when it tells the reader nothing. A refutation is a set of values with one name and no common answer, kept with the class of realisers it rules out. Also returned: the coarsest representation that still answers a given set of questions, found by refinement and checked clause by clause" (D:2321, decided).

A representation is **coarser** than another when it forgets more, putting more values under one name. The **coarsest** representation for a set of questions forgets all it can and still answers them. The counter of section 6.7 is an example. For `tick`, `double` and `div3` it can keep its number modulo 3; adding `even` forces all six states back *(this page's reading of the design's case at D:692-704)*.

"Checked clause by clause, a representation is shown sound, not coarsest: one with a spare name passes every clause" (D:2322, proposed). Being coarsest needs a checked claim of its own, and which claim that is remains open (D:2323). Where each question has one right answer and each operation one result, the proposed definition takes as names the classes of $\sim$, where "$v \sim w$ iff no run of the operations followed by a question tells them apart" (D:2336, proposed). With several right answers, "there may be several coarsest representations, none coarser than another" (D:2337, proposed).

Then the point most easily missed: "A coarsest representation says what suffices and nothing of cost: building a name can cost more than asking the object as it was given. A choice among representations needs a workload $W$: how the object arrives, and how many questions and updates follow" (D:2338, proposed). Case (b) (D:2339, proposed): "$3 \times 3$ tables of bits named by their six parities: one question costs 3 reads on the table and 10 by way of the name; six cost 18 and 15." The design's illustration, which has no standing, fits those figures with 9 reads to build the name and 1 to ask it, "so $j$ questions cost $3j$ on the table against $9 + j$ by the name, and the name is the cheaper from $j = 5$." At four questions the table costs 12 against 13; at five, 15 against 14.

So the sheet states its workload $W$ and compares "the representation’s cost $\mathrm{cost}(\rho,W)$ with $\mathrm{cost}_0(W)$ for asking the original object. If it costs as much or more, report no saving" (D:2342, decided). The same passage closes a loophole: "A correct summary may store the answer to its question." Such a summary is sound and has found nothing, so "If the report presents an already supplied answer as a finding, it needs a refusal at reporting. This test is owed" (D:2342, decided).

> **Finer point.** The relation $\sim$ is the Myhill–Nerode or observational-equivalence quotient, and "found by refinement" reads as partition refinement (this page's reading). With several right answers the quotient stops being the answer. Case (c) (D:2339, proposed): with $\mathrm{Ans}$ of $a, b, c, d$ equal to $\{0, 1\}, \{0, 1\}, \{0\}, \{1\}$ and no operation, the classes are $\{a, b\}, \{c\}, \{d\}$, yet the names $\{a, c\}$ (answering 0) and $\{b, d\}$ (answering 1) cannot be made coarser, and $\{a, b\}$ lies inside neither. With overlapping names, "finding the fewest is a search" (D:2345, proposed), which, on this page's reading, recalls the minimization of incompletely specified machines by closed covers of compatibles. And in Case (b), reading the six parities as rows and columns, the six-parity name is itself the coarsest for those questions (this page's reading): coarsest, and dearer than the table until the fifth question.

### 14.4 Black boxes: what answers alone can show

Some objects can only be asked, such as an outside service. "A black box is a theory of declared questions with no rules, asked through an effect. ... From answers alone the SRE has claims about the inputs asked" (D:2307, working rule). From recorded answers alone, a *yes* about every input of a sort $A$ "requires that the census is all of $A$ and $A$ has a covering fact; otherwise none, since a second box agrees on the census and differs elsewhere" (D:2307, decided).

"A commitment made before the census fixes which definition is meant, and no more" (D:2307, working rule). The design's case (D:2308, working rule): "an endpoint commits to the program that always answers 0. It answers 0 to the first question and 1 to the second. The commitment still opens correctly." The commitment names a definition honestly; the endpoint simply does not follow it. The checked route catches this: "The first step replays the definition against every recorded answer, and that step alone refuses the case of §20.7" (D:2405, working rule).

With no claim tying an endpoint to a definition, the SRE has "exactly four things" (D:2311, proposed): a *yes* for each input asked; a *no*, for the whole sort, to any statement about every answer that one recorded answer refutes; that a name cannot answer a question, shown by two recorded inputs under it "with no common right answer"; and a lower bound on names, since "$j$ recorded inputs whose answers to the same experiments disagree in pairs need $j$ names". The last two, and any answer reused from the record, lean on the endpoint answering alike when asked alike: a claim about the endpoint, which is an assumption by name where it is assumed. "Everything else is a candidate."

### 14.5 SkeinLab: the research client

"SkeinLab is the lab, a client of the SRE. It seeks mathematical signals and connections for hard problems. A fit can have value in its own right" (D:32, decided). It is "a metaprogram that is not part of the compiler" (D:2274, decided), and it is the long-term aim of section 1.

"SkeinLab's first duty is finding questions: what the representations distinguish on a census" (D:2357, decided). It "looks for mathematical signals and connections that help find answers otherwise out of reach on hard problems such as the travelling salesman problem. A signal or connection may be a research result in its own right; a claim of cheaper computation needs a workload and a cost comparison" (D:2358, proposed). So a SkeinLab result need not make anything faster, which sets it apart from the optimizer. In the proposed first SRE stage, a SkeinLab result can be "an algebra, identity, witness or checked gadget with its stated scope" (D:2263, proposed). Its discipline is the common one: "Where no theorem covers the path taken, SkeinLab reports what was observed and no more" (D:2367, decided).

**The four-city example** (D:2373-2383, proposed) is a paper example "for the next SkeinLab investigation commissioned by the project owner". Four cities sit at the corners of a 4-by-3 rectangle, $A = (0,0)$, $B = (4,0)$, $C = (4,3)$, $D = (0,3)$, and one edge carries a penalty $\lambda$ between 0 and 3: "$AB = 4 + \lambda$, $CD = 4$, $AD = BC = 3$, $AC = BD = 5$." The **geometric fit** is the rectangle itself: exact at $\lambda = 0$, and off by $\lambda$ on $AB$ after that. A tour uses four of the six edges and omits two that never meet, so each tour costs the six-edge total, $24 + \lambda$, minus the omitted pair:

| Omitted pair | $\{AC, BD\}$ (the perimeter) | $\{AB, CD\}$ | $\{AD, BC\}$ |
|---|---|---|---|
| Tour cost | $14 + \lambda$ | $16$ | $18 + \lambda$ |

"The geometric fit favours the perimeter throughout. In the weighted problem it wins below $\lambda = 2$, ties at $\lambda = 2$ and loses above. At the tie, exact methods can give the same cost 16 and different routes under their lawful resolvers. At $\lambda = 3$ a one-tour budget following the geometric order returns a feasible tour of cost 17; checking all three proves 16 on this instance; putting the other candidate first under the same one-tour budget changes the result."

The controls (D:2383, proposed): "Move the penalty of 3 from $AB$ to $BC$: the three tour costs become 17, 19, 18, although the mean absolute edge error stays 0.5." The same average error now gives the opposite verdict: the perimeter is best. A quarter-turn about $A$ keeps every distance but changes "the rightmost set from $\{B, C\}$ to $\{A, B\}$", so "rightmost" belongs to the drawing, not to the problem. Any broader claim about the travelling salesman problem "needs its own evidence".

> **Finer point.** On this page's reading, the example is a small study in certified anytime search. The one-tour run gives an upper bound, 17, and only exhaustion certifies 16; the owed test for the example asks to "Compare one-tour and exhaustive budgets and record the resolver at equal cost" (D:2986), and a separate proposal for domain merges asks to "distinguish a budget stop from a certified result" (D:2352, proposed). One further SkeinLab idea stands out. The owed test for held-out sets would make a held-out set "a use-once value of a hidden sort $S$ whose signature is the protocol's operations" (D:2368, proposed). The use-once check of section 3, rather than good intentions, would then hold every client to the protocol: a second look happens only where the protocol hands back a new value to look with. On this page's reading, that is resource discipline put to work on the problem of adaptive data analysis.

### 14.6 The optimizer

"The optimizer" is a placeholder name for "the compiler's optional optimization paths", kept until the owner names them (D:2274, decided). "One way the optimizer may optimize is to compute an already defined answer more cheaply. Any claim of a cost advantage needs a workload and a comparison" (D:33, decided).

**The general rule** (D:2410, decided). $\mathrm{Runs}(t)$ is the set of runs the meaning of $t$ allows.

- (G1) "An optimized run $r$ of $t$ satisfies $r \in \mathrm{Runs}(t)$."
- (G2) "Where the meaning allows one answer, that answer stays."
- (G3) "Where the program states a choice or a width, the optimizer may choose within it."
- (G4) "A transformation is applied only with a checked claim that the new run is one the meaning allows."
- (G5) "A kind of transformation that no rule covers is refused, and the plain path is kept."
- (G6) "A claimed saving names its workload and baseline."
- (G7) "Use the reference-run observations of §1.37, §8.10 and §8.12" (section 8.5 on this page).

"The rule limits what a transformation may change." What the optimizer should aim for is not chosen: "Open: the choice of the optimizer's aim" (D:2411). Whether every optimizer rule must also keep the reference meter's exact fuel verdict across compiled builds is open too (D:2418).

**It may change the algorithm** (D:2421, decided). "Another algorithm for $f$ is a representation with unchanged names. The tracker is the replacement program." Interpreting a theory at a problem turns its laws into claims there (section 2.3), and "a fast-algorithm theorem transfers under that interpretation". Then the division of labour: "The SRE proposes the interpretation. The kernel checks each claim. The proposal supplies no evidence." A claim for a whole family "needs a checked derivation or a covering fact. A finite census and a paper argument supply neither."

The greedy method shows why the theorem matters (D:2436, proposed). For a finite, nonempty family in which every part of an allowed set is allowed, taking items in order of falling weight gives a best allowed set "for every nonnegative additive weight, exactly when the family satisfies exchange. Such a family is a matroid." The licence is "A theorem for the structure and the objective in hand, with its conditions checked; never a label, a fingerprint, a confidence, or the fact that local swaps usually work." The illustration, which has no standing (D:2441): "the matchings of a path of three edges weighted 2, 3, 2. Greedy takes the middle edge, 3; the two end edges together weigh 4." The forests of a graph satisfy exchange, a standard fact the design still records as "an argument on paper" (D:2651); its matchings often do not. That contrast is slice 5's item (iii).

The condition a substituted algorithm needs can be proved for a family, checked once at build or load, guarded before each call, or checked after it: "the attempt, then the check, then on rejection the fallback" (D:2427, proposed). An approximation algorithm "is a lax tracker" (section 6.6), allowed "only where the meaning asked for an answer to that width" (D:2430, proposed).

**A runnable definition, and `pick` over the best** (D:2448, decided). "(1) A problem stated with nothing to run is refused, on purpose ...: every problem comes with a definition that runs, however slowly, and that definition is the reference the fast version is tested against. (2) A problem with several best answers should be stated with `pick` over the best answers and not by an order of search, or an algorithm that returns another best answer is wrong."

At $\lambda = 2$ the four cities have two tours of cost 16. Write the problem as "the first cheapest tour in this search order", and the order is part of the meaning: a faster exact algorithm that finds the other tour is wrong. Write it as `pick` over the cheapest tours (section 2.6), and both tours are right. The algorithm's choice is then "a selection in the semantic part of the lock, unless the choice leaves the manifest by indifference" (D:2430, proposed; section 9.5).

**Handing over unfinished work** (D:2433, proposed). When one method passes a half-done search to another, the settled part and the residual must be disjoint, cover the whole, and rebuild the requested answer. The design's example: "On a triangle with one pendant vertex, fixing the colour of its neighbour in the triangle settles four three-colourings. The disjoint residual has eight, giving twelve. Passing the original twelve gives sixteen. A wrong residual of eight can repeat the four settled solutions and miss four others." (The triangle has 6 colourings and the pendant vertex 2 choices for each: 12. Fixing the neighbour's colour leaves $2 \times 2 = 4$.) The last sentence is the one to keep: a residual of the right size gives the right total and can still be the wrong set.

> **Finer point.** G1 is refinement: an optimization may resolve freedom the meaning leaves, and never add behaviour. G4 asks for a checked claim at each transformation. For a substituted algorithm, that claim may come from a theorem proved once for a family, as for a verified rewrite, or from a check of this instance at build or load, much as translation validation checks each compilation, or at each call; the check-after route is result checking in the style of certifying algorithms (this page's reading). Rule (2) of §20.38 is a point about specification: "return the first optimum this search finds" fixes one answer and makes wrong every algorithm that returns another optimum.

### 14.7 Why the optimizer comes last, and where the SRE enters

Section 1 gave the order: exact reference semantics first, the plain compiler second, the optimizer last. The owner's instruction, as the repository's agent guidance records it: "When exactness or precision of the reference semantics trades against optimizer freedom, prefer exactness. This never relaxes agreement between a compiled run and the reference run, and a choice that would rule an optimization out for good (not merely make it harder) goes to the owner with its cost" (AGENTS.md:17).

The design is arranged so that putting the optimizer last blocks nothing. The plain path "always runs without the optimizer" (D:2274, decided), and a missing proof about a representation "makes code slower, never stuck" (D:1455, decided; section 9.2), so nothing waits on the optimizer. "General search, ranking and cost-model tuning can wait for the planner and a workload that warrants them" (D:2251, proposed). And the research aim needs no speed: a SkeinLab result can stand without any saving.

**Where the SRE enters** (D:2259). "The current slice order stands, finite cases can inform the interfaces, and an early SRE build is ruled out" (decided). Its later place is open, for the owner: just after slice 3, which provides "runs, covering facts and forward representations for finite objects", or the SRE and SkeinLab after slice 5. "Substitution by a law is in slice 2 and the planner in slice 5 whichever is chosen, so neither waits on this choice" (open). Each planned SRE stage first needs "an externally checkable finish line" put to the owner (proposed).

The proposed first stage is a **counting demonstration** (D:2261, proposed, not run): "from graph-colouring counts and boundary gluing, build the census table, its rank and algebra, check a minor as §20.9 proposes, seek the addition-contraction identity, find a closure witness against storing only the count, and search for an equality gadget with a checked readout." In plainer words: glue small graphs together along shared boundary vertices, tabulate their colouring counts, and look for the smallest summary of a piece that still predicts those counts. "A census identity remains a conjecture about all graphs until proved."

The rank check is linear algebra (D:2316, proposed). If the answer on a glued pair factors as $f(\mathrm{glue}(G, H)) = \sum_{i=1}^{d} \phi_i(G)\,\psi_i(H)$, any table of such answers has rank at most $d$, so "a checked nonzero $r \times r$ minor of the table of probe-pair answers rules out $d < r$." The illustration: if two probes a side give the identity matrix of order two, its determinant is 1, and "A one-dimensional factorization is impossible." The limit: "This bounds vector dimension, not the number of names."

> **Finer point.** On this page's reading, the census table is a finite piece of a graph parameter's connection matrix, and the rank bound is the Hankel or communication-matrix argument. For colouring counts the addition–contraction identity is $P(G) = P(G + e) + P(G / e)$ for a non-edge $e$, deletion–contraction rearranged. The demonstration would ask a machine to rediscover such structure from tables, each finding a finite observation until proved.

### 14.8 Open questions in this part

Section 15 treats open problems in general. These belong to the plan:

- **The SRE's place** in the slice order, and a checkable finish line for each of its stages (D:2837-2838).
- **Arithmetic for the first SRE stage**: whether integers suffice, or a rational model must come with it (D:2839).
- **Which claim certifies "coarsest"**, beyond soundness of the tracking clauses (D:2840), and whether a greatest family of overlapping names exists for an operation of two hidden arguments, or of several results (D:2841-2842).
- **The optimizer's aim** within the runs the program allows (D:2845).
- **Answer-changing build options**: whether a request for one should be declined or offered as a separate opt-in meaning (D:2846).
- **The reference meter**: whether transformations must preserve its fuel-bounded verdict across builds (D:2847).
- **Recognising a hand-written search** as a library operation (D:2848). It takes three separate claims, the first that the program computes the operation, and "Equal final values are not the first" (D:2537, proposed).
- **Slice 1's corpus and coverage bar**, including how much incomplete work may remain (D:2836).

## 15. Open problems, for experts

Loom is unfinished, and its design says exactly where. Some questions wait on a proof, such as the two theorems of section 10.6. Some wait on a choice the owner has kept open, such as which mathematics Loom speaks by default. Some rules are decided in a narrow first form and open beyond it, such as when compiled code may stop early for lack of memory. Some rules stand while their test is still owed, such as the use-once check on the whole language.

An open question is not a defect. The design states each one in its scope, usually beside the test that would settle it. This section, the most technical on the page, covers how the design keeps its books (15.1), twelve problems for researchers (15.2), what the finite checks have established (15.3), how the design could be shown wrong or not worth building (15.4), and where the written record disagrees with itself (15.5).

### 15.1 How the design keeps its books

Part VI of DESIGN.md (§§21-24) is the ledger.

- **§§21-22** hold open questions on identity, binding and ownership, and further proposals.
- **§23.1** lists the working rules (provisional unless a row says otherwise; a test may be owed, unnamed or already run within a bound) in fourteen rows, giving each one's "scope, its checks and its fallback" (D:2601). The fallback is concrete. If the rule that an argument runs at each occurrence falls, the design will "Use one run for each node and add a table of results to the state of §8.8" (D:2605).
- **§23.2** is the register of run results, in 28 rows: "A result obtained under a different rule bears only on that rule. A finite census establishes its enumerated cases. None of these results proves the general design" (D:2623).
- **§24** is the index. §24.1, "Open design choices", carries one tag for the whole list: "Each question below is unresolved in its stated scope. `[open]`" (D:2665). By this page's count it has 179 entries in five groups (D:2669-2859), a few holding several questions. §24.2, "Tests owed", has 113 entries in four groups (D:2869-2990); "Controls on one line belong to the same trial" (D:2865).

The two halves differ in kind: "An outstanding choice and an outstanding test have different consequences" (D:20). An open choice blocks whoever needs the answer. An owed test leaves a rule standing, under its own tag, but not yet fully evidenced. For a shorter entry point, §14.10 (D:1797-1817) is a seventeen-row table of the highest-stakes questions, each beside "the test that settles it", every row tagged `[open]`.

> **Finer point.** By this page's reading, most of §24.1 is interface detail owed before a slice can be frozen (which fields, which bytes, which tariff). A minority ask whether the central ideas hold, and 15.2 draws on those. Because each working rule states in advance what stands if it falls (sometimes "Nothing else"), a failed test costs a known amount of redesign.

### 15.2 Twelve open problems

Each entry gives the question, its lines, why it is hard, and what is already on record with its standing. Sentences on why a problem is hard are this page's reading unless quoted. A **realiser** is the design's word for whatever implements a meaning, such as a tracker or compiled code.

#### The two theorems

**1. Do representations compose?** (Theorem 1, D:1709-1730.) If one representation names values by names $N_1$, and a second names those by $N_2$, is the composite a representation? Section 10.6 gives the statement. Composing finite step tables takes two lines (D:1720-1728, an illustration); the rest is hard. The design expects four hypotheses: the middle theory shared exactly, the relation holding at every point the other side can observe, no failure added by the inner link, and well-founded measures for one-sided steps composed inner first (D:1733, decided, "(run by nobody)"). Owed: "Prove composition first on finite single-form systems with one hidden sort. Check random realisers of realisers against the original meaning" (D:2915).
*Already on record.* Beyond operations without bound arguments, "a chain is kept as a chain, as it is for a forward link followed by a backward link, or the composite's own clauses are checked directly" (D:1716, decided). A licence mixing the two forms is "Not designed. The clause once proposed is refuted (§3.4)" (D:1805).

**2. Does a representation carry through a whole program?** (Theorem 2, D:1735-1755.) If every operation is replaced by its tracker, do the program's outcomes stay among those the meaning allows? For first-order terms over a representation with a finite description, its covering fact, and trackers and questions passing the five checks of §13.12, it "is an instance of Close in both forms" (D:1748, proposed; Close is section 10.4), with a bridge needed where the meaning has infinitely many values (D:1749). It stays owed for other first-order terms (D:1750), and it is owed "from bound arguments on" (D:1751, proposed). The index names the hard parts: "What makes divergence of the client’s run on names correspond exactly to divergence on values, subject to the resource clause?" (D:2743), and a relation covering "captured state, repeated or omitted resumptions, effects, use and failure" (D:2740). Checking operations one by one is not enough: "every operation can return while the client's run on names never ends" (D:638, proposed).
*Already on record.* The backward form covers finite stretches of a run, and a run without end needs each reachable name to stand for finitely many values (D:1742, decided).

> **Finer point.** One sub-problem is pure separation: "two cells made with 10 and 20, both named by one slot; reading the first gives 20", yet every tracking clause passes (D:2471, open). The proposed fix gives distinct live values disjoint machine footprints and lets a tracker change only its arguments' footprints (D:2473, proposed), in this page's reading the frame condition of separation logic. The obligation generator must refuse that tracker (D:2913).

#### Resources and budgets across builds

**3. When may compiled code stop where the meaning goes on?** (D:629, D:2741.) The general clause, "the same outcome, or the realiser stops where the meaning does not", has "no test and no proof" (D:629, open). The index asks when a realiser may stop "beyond the first-build permissions" (D:2741). The difficulty is to allow honest out-of-memory stops without letting a stop hide a wrong run.
*Already on record* for slice 1 (section 8.5): memory and, separately, the stack are permitted. The compiled run's requests must be an ordered prefix of the reference's, each value it consumed must be consumed by the reference "and no more often", "A prefix alone does not suffice", and the stop is "never" agreement (D:630-631, decided). The stack guard on the C route "is unqualified" (D:631); its test runs "from before root entry through prologues, guards, enabled helpers and emergency cleanup. Uncontrolled overflow cannot witness it" (D:2941).

**4. Must every compiled build keep the reference budget's exact verdict?** (D:2416-2418, D:2847.) Many claims are settled by a checker run under fuel, with *unknown* when it runs out (section 11). The strong form is proposed: "a claim settled by a fuel-bounded run would have the same verdict in every build, and only physical time and memory would be free to differ" (D:2416). The general rule is open: "Whether every optimizer rule must preserve an exact reference-budget verdict across compiled builds remains open" (D:2418). If yes, a compiled checker doing less work must still report *unknown* exactly where the reference would run out. If no, two builds can read one claim differently, which strains the rule that status is a reading of evidence (section 7).
*Already on record.* At an exported boundary, by default, "a replacement must give equal public observations to every permitted caller at the same fuel limit", and "The reference checker keeps any promised fixed-fuel verdict while callers may accept extra completions" (D:667, decided, the owner's choice). Callers see meter readings only where a boundary opts in (D:643, decided). A transformation no rule covers "is refused, and the plain path is kept" (D:2410, decided).

> **Finer point.** In this page's reading, blockchain VMs (gas reproduced exactly by every implementation) and CompCert-style compilers (step counts free) mark the two ends; Loom meters every reference run (D:1602) but hides the readings at a boundary by default. For one deterministic path whose prices do not inspect its grants, the completing grants are exactly $\{(W,C) : W \ge \sum_i w_i \wedge C \ge \sum_i c_i\}$, and "A probe at one pair only establishes whether that pair suffices" (D:660-664, proposed).

**5. Is a failed first-call build a resource stop?** The last piece of slice 3 builds one fixed function at its first call (section 9.6). DESIGN section 12.4 leaves open whether the resource-stop comparison of section 8.12 applies or a separate stop rule is needed.
*Already on record.* The run "is recorded as stopped, with the reason and what it held, never as agreement", the record binds every unconsumed use-once value, including those in callers, continuations and handler state, and "This account is required whether or not the stop is classed as a resource stop" (D:1566, decided). The settled part stands either way.

#### Two runs and what an observer may learn

**6. One theorem for both kinds of two-run claim?** (D:2783.) Sections 4 and 6.7 explain the kinds. A caller's guarantee across a boundary concerns *every pair* of runs; representation correctness matches *each* run of one side *by some* run of the other; inclusion carries the first and not the second (D:682, decided). The index: "Does one theorem cover both kinds of two-run claim, every pair and each by some? It is deferred" (D:2783). Neighbours are open too: "Which view specifies what an observer may learn ...? The case for five facets rests on it" (D:2857), and a language-wide theorem that "a checked access restriction gives the two-run argument once, for every provider that keeps the restriction" (D:2922).
*Already on record.* The matching mode is a field of the two-run record, and "Both are fields of any exported certificate" (D:682, decided). The owner's decision deferred "Unification and its theorem" (DECISIONS:850).

> **Finer point.** A unifying theorem would say when each-by-some refinement preserves an every-pair hyperproperty; section 4 shows the refinement paradox in the design's own example (D:688). One direction, offered as this page's reading only: the record's shared-part field already lets meaning runs share an environmental choice, and the design's case refutes the secret-leaking tracker once its matching run must keep that choice: "At shared bit 0 and secret 1 the meaning returns 0 and the tracker returns 1" (D:689, proposed).

#### Concurrency

**7. What happens when one task fails?** (D:1402, D:2678.) Concurrency is a library over effects (section 8.6). "Open: the task-failure rule. Under outcome B of §1.24 the proposed rule goes on only where the failed task held nothing, and otherwise fails in its turn, with the queue and the task held at the stop" (D:1402). A failed task may hold use-once obligations nobody else is entitled to take, and the usual remedies, supervisors and cancellation, need someone to hand them to.
*Already on record.* "Outcome B is the one chosen. (for now; outcome A may be reconsidered)" (D:1403, decided). Outcome A would hand what the task held to whoever the theory names as its keeper, but "Tasks as written names nobody, so a later choice of A would not by itself let the others go on" (D:1404, decided). The A-or-B choice has its own return triggers (DECISIONS:152-156; section 3.4).

**8. Channel protocols.** (D:1385, D:2771-2775.) Channels with ordinary messages are a working rule run in bounded tests; "a use-once payload is not run" (D:1384). Protocols are "a sketch only. Owed before it can be checked: the sort of message kinds and the family of bodies; how a link binds its protocol; the equations for the dual; the membership checks on the index" (D:1385, open). Without types, conformance must come from use-once sorts, indices and membership checks, not session types.
*Already on record.* The same open paragraph says what the sketch could give: "order: each end follows its protocol and is closed at most once, and exactly once only on a run that returns without handing it on. They do not give progress" (D:1385). What a progress certificate establishes, "under which scheduling or fairness assumptions", is open (D:2775).

#### Representations and search

**9. What certifies a "coarsest" representation?** (D:2323, D:2840-2842.) The SRE (section 14) returns "the coarsest representation that still answers a given set of questions" (D:2321, decided). But "Checked clause by clause, a representation is shown sound, not coarsest: one with a spare name passes every clause" (D:2322, proposed), and which claim certifies coarseness "is not chosen here" (D:2323, open). With several right answers names may overlap and the refinement order breaks: two covers of $\{a, b\}$ can each have every block inside a block of the other (D:2335, an illustration). Whether a greatest closed family exists with two hidden arguments, or with multivalued operations, is open (D:2841-2842).
*Already on record* (proposed, D:2336-2345). With one right answer and one result, the coarsest names are the classes of values no sequence of operations and question tells apart. With several, "there may be several coarsest representations, none coarser than another". For single-result operations of one hidden argument a greatest family exists, but "The greatest is not the one with fewest names; finding the fewest is a search" (D:2345).

> **Finer point.** On this page's reading, the single-answer classes (D:2336) are the Myhill–Nerode (Moore-machine) equivalence of the operations under the questions. The multi-answer case resembles minimising an incompletely specified state machine by closed covers of compatibles, which is NP-hard; that comparison is this page's. The register separates three candidate claims: "no two names can be merged; a greatest family; or fewest names. The third needs a checked lower bound" (DECISIONS:714, proposed).

#### Ownership, values and foundations

**10. The use-once check on the whole language, and one mark or two.** (D:213, D:2676.) Owed: comparing the check (section 3) "with what a run consumes, on the whole language, with data holding a use-once field, effects, and a value consumed once in each of two branches" (D:213, open). The bar is asymmetric: zero wrong acceptances, with the right programs refused counted (D:2875-2877; also D:213). The census with functions held in data is owed before the check is fixed (D:2936). The owner must also say whether to "keep the exactly-once mark or split no-copy from no-drop" before slice 2's interfaces (D:2676).
*Already on record.* One mark through slice 1 (D:196, decided). Known refused though right: "a value consumed once in each of two branches passed as functions; a value used once and also handed to a function never called" (D:213, decided).

**11. Should `else` take values outside the declared choice?** (D:2012, D:2802.) A `case` on a value that is not a case of its choice gives `none` and runs no branch, even with an `else` (section 11.2). "Whether `else` should also take subjects outside the choice returns to the project owner before either design or implementation closes. `[open]`" (D:2012). In an evaluator without sorts, this decides whether case analysis is closed over one choice or can catch every value. The proposed comparison uses "a checker or parser with mixed inputs" (D:2967).
*Already on record.* The `none` rule is decided (D:2010-2012). Programs can already tell some kinds apart: "`same(compare(x, 0), none)` gives `truth.no` for a natural `x` and `truth.yes` for any other value" (D:2012, proposed).

**12. Which checker and which mathematics for slice 4?** (D:403-420.) Open: "(a) how the proof checker is built: one small fixed checker handed each theory's rules as data, or a checker written for one theory", and "(b) which mathematics Loom speaks by default and when it arrives" (D:405-406). Three positions combine the answers: *Home first*, an extensional dependent theory; *finite checks first*, with Lean as a guest whose kernel is named in the manifest; and *a framework taking a theory as data* (D:411-413), which aims to add a foundation without changing trusted text.
*Already on record.* The timing and tests are decided, the questions not. For (a), "run test 3 and measure the costs of §1.63; if the framework passes, it is taken" (D:416, decided). Test 3 hashes the trusted checker text, adds Home and then Lean's theory as data, and compares; "An unchanged hash shows the same bytes and no more" (D:420, proposed). For (b), what settles it is a count, added to test 1, of declarations that fail for predicativity alone, and for each candidate whether its checker's soundness is proved or assumed (D:415, decided). Test 1 itself, translating 1,000 Lean declarations, is feasibility evidence only: "a thousand successes do not establish theory inclusion" (D:419). Neither has run.

> **Finer point.** The design names the trade-off: "Pure LF leaves conversion to reified traces. With λΠ-modulo, each hosted foundation’s confluence becomes a trust root" (D:404). The fixed framework owes termination and confluence of its rewriting, or certificate sizes measured "with sharing, not assumed" (D:423, proposed).

### 15.3 What the finite checks have established

A finite check runs a rule on every case in a bounded family, such as all terms up to some size, and counts. "A finite check establishes the cases it covers and no more" (D:23). Finite checks are not proofs, and "Nothing is proved in Loom" (D:1705, decided). The partial evaluator implementation (section 13) has a separate scope: "Its results supply no proof of either theorem" (D:1707).

A selection from the 28 rows of §23.2 (D:2627-2654), with the limits the design states:

| Row | Checked | Result | Stated limit |
|---|---|---|---|
| 4 | Use-once, run by occurrence and counted by path | "no wrong term in 110,285 and 486,623 terms, keeping 30,330 of 31,079 and 90,652 of 91,983 right" | A recount agrees; the whole language is owed (D:2605) |
| 1 | Use-once, 657,283 terms | "the old count accepted 37,564 wrong; clauses (a) to (d) accepted none and kept 160,022 of 161,498 right" | Run under "One run for each node ... The current rule counts occurrences" |
| 7 | Tracking forms | "of 60,000 random systems 164 pass forward and 33 backward, none wrong. Without B0, 1,017 of 1,256 wrong" | Random finite systems |
| 8 | Composites | 427 same-form pairs pass, none wrong; of 97 forward-then-backward, 17 pass neither form, none wrong; "758 forward first-order systems closed under Close reach no wrong pair" | "These checks leave the general theorem owed" (D:1730), and Theorem 2 stays owed beyond the Close instance (D:1750-1751) |
| 15 | Agreement at a stop | "28 comparisons, none counting a stop as agreement"; independently, "56 replays and 246 instructions, giving five agreements, four stops for a resource, 17 refusals and two inconclusive" | The counts exclude a run with an invalid reference; the rule requires "neither a step-by-step ownership trace nor equal held sets" |
| 18 | Concurrency core | "504 and 24 configurations, with all 68 schedulers that dropped or doubled a task refused and no right one refused" | One test "did not establish that step is unchanged" |
| 25 | Greedy algorithm | On "all 1,100 simple labelled graphs of up to five vertices", the laws hold of forests "at every graph, and of matchings at 173, with 927 refused" | For every finite graph, "an argument on paper" |
| 26 | Close as one program | Eighteen descriptions, five accepted, thirteen refused, none unknown; 45 definitions, 352 obligations; a second interpreter agrees | The registry is a trusted input, and its "fuel counts do not use the meter in §15.6" |

Weaker labels stay visible: "By hand, not run" (row 20), "no independent replay" (row 19), "Independent confirmation is reported secondhand" (row 13).

> **Finer point.** Three habits worth copying: soundness is reported as zero wrong acceptances with the completeness loss counted; important checks include deliberately wrong controls; and a result under a superseded rule keeps its rule label (row 1).

### 15.4 How the design could be shown wrong, or not worth it

§14.10 names four tests with fixed sizes or numbers. All are tagged `[open]`, and none has run.

**Affordability.** "Open: whether tracking evidence is affordable for real data structures." Test: "Write one mutable hash map as a holding of a finite map, in a fixed two weeks. Count lines of evidence for each line of tracker. Above about ten to one, with no route to automation, holdings ship as named manifest entries" (D:1807; restated at D:2920). A *holding* is a data layout in machine terms (section 6). Failing would not end the project: layouts would become named assumptions rather than checked claims.

**Payoff of keeping the three positions apart** (meaning, manifest, representation; section 4). "Three measurements. (1) For a term as stated, no choice of representation, of plan or of guard to drop alters the meaning manifest. (2) The best plan the planner finds within a stated budget, with three representations to choose from, beats the best it finds with one by a geometric mean of at least 1.2, and the record says where a plan was found by exhaustion. (3) Checking costs under ten times, and annotations under twice, those of a conventional typed language" (D:1813; three tests at D:2954-2956).

**Usability.** "Port 2,000 lines of ordinary higher-order code and count annotations" (D:1816), "under the candidate surface syntax" (D:2957). No surface syntax has been chosen yet: "no final written form is chosen" (DECISIONS:118). The milestone B driver reads only a small provisional bootstrap notation (compiler/READER.md).

**Search at small scale.** "Ten small numeric kernels: planning time, guards left, and run time against the plain path" (D:1811; D:2952).

Four observations, all this page's reading. Only the hash-map test says what follows from failure. Neither the "conventional typed language" nor the "stated budget" is named, though the decided optimizer rule requires that "A claimed saving names its workload and baseline" (D:2410). The port sets no threshold of its own, and the design does not tie the 2x annotation bar to it. Measurement (1) is an invariant, not a benchmark: one counterexample refutes it for that term.

> **Finer point.** For scale, as this page's comparison only: large verified systems such as the seL4 kernel needed many times more lines of proof than lines of code. Ten to one for a hash map within two weeks is a demanding bar, and it was set in advance.

### 15.5 Places where the written record disagrees with itself

Stated neutrally; each may have an explanation the record does not give. DECISIONS.md "holds no authority of its own" (DECISIONS:3); in it SOURCE marks a statement taken from a cited record (an owner record or a team report), PROPOSED decides nothing (DECISIONS:137), and INFERENCE is the register's own reasoning.

**The implementation language.** Entry R-13 still reads "Chosen for now (SOURCE): none for the new repository" (DECISIONS:256), with "OCaml and F#" being compared (DECISIONS:257). The decision of 17 November runs the first milestone "under OCaml provisionally" (DECISIONS:117), and the reference evaluator is written in OCaml (section 13). That row keeps fixtures in plain text "for the independent evaluator and an F# port". Haskell was dropped, but "the drop is not an experimental finding against Haskell" (DECISIONS:258). This page reads OCaml as provisional for milestone B, not as a project-wide choice.

**Why C and not Cranelift.** Generated C is the provisional route for the first compiled demo, with "Cranelift, LLVM, or an emitter of our own" set aside (DECISIONS:164-165), a list the 22 November update marks as "the earlier position": for the long-term native Windows x64 path the owner now prefers "a simple emitter from the checked low-level form" (DECISIONS:163; D:35, decided). Entry R-55 says: "Reason (INFERENCE): No recorded reason. This concerns why C was preferred to Cranelift, not whether the provisional choice itself was recorded" (DECISIONS:636). Its proposed follow-through asks the owner to "record a supported comparative reason ... or explicitly leave that reason unestablished" (DECISIONS:637).

**"Seven programs."** The trusted-base row says "The texts of seven programs" (D:1603), then names nine: four in slice 1 (manifest computer, use-once check, reference run, first part of the obligation generator), three in slice 2 (case split, reader of evidence at a site, obligation generator for laws), one in slice 3 (obligation generator for tracking clauses) and one in slice 4 (derivation checker). Counting the obligation generator's three parts as one program gives seven, which fits the same row's "an eighth text" (D:1603). But §13.12 calls the closure checker "one more trusted text, or one more entry of the obligation generator for tracking clauses; the count in §13.2 goes up either way" (D:1679, proposed), which counts generator entries separately. The record does not say which count it means.

**Tags inside §24.1.** The list has one blanket `[open]` (D:2665), but D:2789 ends `[proposed]`, D:2807 opens "The construction unit is the logical cell counted in §15.11. `[decided]`", and D:2808 opens with a `[decided]` sentence and continues under `[proposed]`. Since "A tag covers every sentence after the previous tag or the start of its paragraph" (D:13), those sentences take their own tags.

## 16. Where to read next

**For the ideas without the whole design**, read [Ideas worth taking](IDEAS.md). It gives ten ideas that can be borrowed on their own, each with a worked example.

**For the design itself**, read [DESIGN.md](../design/DESIGN.md). Its reading guide (§0, D:5) explains the tags and the order of the parts. A first pass might take this route:

1. §0, the reading guide (D:5), for how standing is marked;
2. §1, the constructs (D:118), as far as §1.53 on open choice;
3. §3, the tracking claim (D:509), the core of the design;
4. §4, claims (D:708), and §5, the store (D:853);
5. §8.10, agreement and the three conclusions of a comparison (D:1229);
6. §10, the path that always runs (D:1427), and §11, the lock (D:1523);
7. §13, the trusted base (D:1585), and §14, the two theorems owed (D:1702);
8. §15, the evaluator (D:1825);
9. §24, the index of open questions and tests owed (D:2659).

**For the owner's decisions**, read [DECISIONS.md](../design/DECISIONS.md). It is a register for finding decisions quickly. It "holds no authority of its own": each decision's authority is its owner record, and not every entry reproduces its binding (DECISIONS:3). Section 15 notes some places where the register has not caught up.

**For the specification**, start at [docs/spec/README.md](../spec/README.md). Then read one rule page and its cases side by side, such as `evaluator/ADD.md` with `evaluator/CASES-ADD.md`, the example walked through in section 12.

**For the code**, read the guides in this order:

- [reference/ocaml/README.md](../../reference/ocaml/README.md), the reference evaluator;
- [compiler/DRIVER.md](../../compiler/DRIVER.md), the milestone B file driver, with `compiler/CONFORMANCE.md` for how its runs are compared and [compiler/README.md](../../compiler/README.md) for the build set-up;
- [compiler/m1/README.md](../../compiler/m1/README.md) and the [M1 ledger](../../compiler/m1/OPEN-ITEM.md), the first native compiler slice and what it still owes;
- [compiler/m2/OPEN-ITEM.md](../../compiler/m2/OPEN-ITEM.md), the later native pieces, their measurements and remaining limits.

**To take the project further**, read [Where to pick up](WHERE-TO-PICK-UP.md).

The repository's own [README](../../README.md) has the short version of all of this.
