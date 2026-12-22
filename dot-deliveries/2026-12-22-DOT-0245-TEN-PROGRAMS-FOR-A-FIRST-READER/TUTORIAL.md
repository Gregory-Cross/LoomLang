# Ten mathematical programs for a first reader of Loom

**Reading edition:** the proposed E3 fragment at `7bae139e15a710fc57c1136afbb8a795c8b267cc`. **PARTIAL: worked paper programs and reproduced logical predictions, not installed executable examples.** This is a tutorial, not a language specification.

After reading, you should be able to:

1. Recognise an input, its resolved uses and the result of a small mathematical program.
2. Form a finite table, ask it a question and distinguish the returned value from its cost.
3. Use comparisons and calls to compute a finite law or a numerical invariant.
4. Predict two exact logical charges, and explain what a run that cannot afford its next operation means.
5. Separate a checked finite computation from a proof about every model of a theory.

## One-page quick-start

The examples use **invented tutorial notation**, not a supported text grammar. Read `f(x) = expression` as an explanatory equation for the entry definition; `+ₙ` means natural addition, `−ₙ` means natural subtraction truncated at zero; `⟨a,b⟩` a tuple; `get(t,i)` a zero-based field lookup. `compare(x,y)` returns one of three cases of the built-in choice `order` (0 less, 1 equal, 2 greater), holding an empty tuple. `when compare ...` in this tutorial is an E3 case analysis with all three branches, **not** a Boolean guard. The symbol `let` names a value obtained once; it does not repeat computation whenever read. A call obtains all arguments in order, then transfers them.

To investigate an example, start with its worked chapter, then open the corresponding `starts/NN.candidate.json`. Every start fixes one offered handle, one entry with one parameter, a pool of values, a collection of named definitions and sites, grant W and C, and the selected event (definition, occurrence, visit). A site occurs in the written definition; a visit counts each run-time reach. In a resolved start, every literal names its pool reference, every local its binder, every call its definition. For instance, 02 is essentially:

```json
{"parameters":["input"],"sites":{"s1":["prim","add",["s2","s3"]],"s2":["local","main.input"],"s3":["literal","three"]},"root":"s1"}
```

The corresponding pool binds `two` to 2 and `three` to 3, and the handle offers `two`. The complete **candidate** includes a context. Context build and canonical identities are explicitly marked UNBOUND: the descriptor's announced digest is copied from E3-a but its bytes and reviewed image and identity bindings are outside these supplied sources. Thus **do not pass these candidates to a driver as installed fixtures**. E3-a describes the proposed M2-offer-1 framing (one UTF-8 JSON document, final LF then EOF), not evidence that an image exists for these starts.

Track W (reference work units) and C (constructed logical cells). Start with the grant. Every entry and each literal/local read shown costs (1,0). Each further priced action has a quote, an affordability check and a Commit only when funded. Subtract the committed pair; a failed attempt does not pay. Both counters are independent; neither is a measurement of host execution time or physical storage. Let and case selection do not add a priced event in this edition. All chapters except 10 use grant (1000,100).

Open `records/NN.normalized.json` alongside the start. These are **MODEL normalized predictions**, with events in reach order and simple mathematical values, not the exact output bytes of either observer. Ordinarily one sees returned content or the primary allowance-stop axis, plus empty actions and later-readable state here. Linked-exact additionally buys the debit of one chosen event and availability immediately after its Commit, or zero debit and terminal availability if it did not commit. It is not a purchase of the whole private trace. Both observers start independently; we calculate their common logical prefix, not run a second image.

To reproduce these paper numbers, use the included bounded standard-library model (not Loom):

```sh
python -B model.py
```

The original run was serialized and memory capped; see COMMANDS.md. The model generates the ten candidate documents and their ten normalized records, checks their small tree scopes and pooled contents, and asserts all hand predictions. It does not implement the general admission, exact encoder, storage, ticket lifetimes, cleanup, guard semantics or certificate checker.

**Source and standing:** PROGRAM-INPUT.md, “The document” and “What is a start, a report and a tool error” (historical routes differ); E3/EDITION.md E3-a, b, c and e (proposed). Treat E3 as governing this tutorial, not other profiles.

---

## Mathematical vocabulary before the programs

A **theory** says what its sorts, operations, laws and ordered rules are. A **sort** is the name of a space of values in that theory, rather than an implementation layout. A **model** supplies a set of values for each sort and interpretations for the operations and relations satisfying the laws. A **carrier** is that underlying set of values, e.g. the set {0,1} for the two-element group, distinct from the two rows of a chosen table representing its operation. Two models can encode the same mathematical structure in different ways. A program and a theorem can be terms; claims about them owe a scope, evidence and dependencies. A finite experiment is evidence about its covered cases, not a general declaration of equality or proof.

**SOURCE:** docs/design/DESIGN.md §1.1–1.2 (decided vocabulary), §1.8 (model account proposed; law semantics of the first slices decided), §1.35 (structure as interpretation; the carrier/operations/laws correspondence has an open identity question), opening evidence paragraph, §23.2. docs/design/FRONT-PAGE.md “Words for reading the design” (draft explanation). **INFERENCE:** the tutorial's natural and two-element models illustrate those roles, not user-declared theory/model syntax accepted by E3. The candidate starts only exercise the earlier resolved runtime fragment.

## 01 · Read a natural

**New concept:** input and resolved reference.

In words, evaluate the identity operation on 7. The model of the naturals here supplies 7; the program does not make a fresh 7.

```
identity(x) = x
input 7
```

**Prediction and checked result:** 7. Entry (1,0), then local read (1,0), total (2,0), remainder (998,100).

**Telling records:** entry binds the one admitted input at Commit, then the local read of `main.input` selects the pooled reference. `main.s1` visit 1 bought (1,0) with (998,100) available afterwards. Its debit is not the total (2,0).

**Question.** Why is construction zero for a numeral with three binary digits? **Answer.** The numeral is admitted in the pool; the program pays to read, not to construct, it. A result's digits alone do not give the execution charge.

SOURCE: E3-a; E3-b top.entry/local.read; E3-c; PROGRAM-INPUT "Words." See candidate and normalized record 01.

## 02 · Natural addition

**New concept:** price a constructed result.

Compute 2+3, the cardinality of the disjoint union of two sets of those sizes (the program operates on the counts, not on sets).

```
total(x) = x +ₙ 3
input 2
```

**Prediction and checked result:** 5, total (32,3). Each operand is obtained in written order. Both widths are 2, m=2; p=bits(2(2+2+2))=4. Then W of this addition is 2+2+3+4·4+2·3=29 and C=bits(5)=3. The entry and two reads add 3 to W. Remainder (968,97).

**Telling records:** private request (29,3) and Commit (29,3), `main.s1` visit 1; linked sample [(29,3),(968,97)]. The exact arithmetic work reservation precedes exact result-width measurement; E3-b does not promise access to digits if work is short.

**Question.** Does paying 3 construction cells prove there are five elements in an arbitrary union? **Answer.** No. The disjointness and the two cardinalities are mathematical premises; the run calculates their sum.

SOURCE: E3-b add.natural, natural arithmetic funding; docs/spec/evaluator/ADD.md “Price and transition.” Candidate/record 02.

## 03 · Partial sum and a local name

**New concept:** binding an intermediate value.

Compute the first triangular sum 1+2+3 and compare with the closed form 3·4/2=6 on paper.

```
triangle3(x) =
    let s = x +ₙ 2
    s +ₙ 3
input 1
```

**Prediction and checked result:** 6. First addition: widths 1,2, quote (28,2); second: widths 2,2, quote (29,3). Entry/four reads (5,0); total (62,5), remainder (938,95). The closed form was verified numerically only; division is not used by this E3 program.

**Telling records:** the initializer produces 3; the local read of the binding `main.s1` in the body pays separately. The selected `main.s5` is the second addition, bought (29,3), available (938,95). The let itself is structural. No duplicate 3 is stored as a pool entry; computing a value already in the pool still incurs its construction charge.

**Question.** If we read s twice, must the addition 1+2 be run twice? **Answer.** No. There are two paid reads of the one bound result, but the initializer ran once. This distinction matters even if the resulting content coincides with a pooled numeral.

SOURCE: E3-b let/add; E3-c interning; docs/spec/evaluator/LET.md. Candidate/record 03.

## 04 · A small table of squares

**New concept:** a tuple as an indexed list of immutable values.

Return the first three positive squares, supplied here as already known values. This is table formation, not multiplication.

```
squares(x) = ⟨x,4,9⟩
input 1
```

**Prediction and checked result:** ⟨1,4,9⟩. Widths 1,3,4 give s=8; j=3 positions. Form costs (s+j+1,j+1)=(12,4), entry and three reads (4,0), total (16,4). Remaining (984,96).

**Telling records:** `main.s1` request and Commit (12,4), available (984,96); its detail has 3 positions and contribution 8. If the first two slots instead named equal contents, both would still count as positions. The ordinary value expands fields in written order.

**Question.** Is the construction charge the sum of the digits of all three squares? **Answer.** No. That sum contributes to the tuple's work price. Construction is one header plus three slots, since the children are already values.

SOURCE: E3-b tuple.form; docs/spec/evaluator/TUPLE.md “Governing DESIGN passages” (D1941/D1946). Candidate/record 04.

## 05 · Ask the table a question

**New concept:** select an existing reference without making new data.

The same square table is now a starting pooled value. Ask for the third field with zero-based index 2.

```
square_at(i) = get(⟨1,4,9⟩_pooled, i)
input 2
```

**Prediction and checked result:** 9. Entry and two reads =3 work. The index width is 2, so in-range get costs (4,0). Total (7,0), available (993,100).

**Telling records:** `main.s1` is the get, buying (4,0), available (993,100). Its funded check establishes position 2, and it selects that slot. The selected field's content is returned without a new construction. The model records the chosen mathematical slot, not physical access logs.

**Question.** Would get(⟨1,4,9⟩,3) mean the same field as index 2? **Answer.** No. Three is outside the arity and returns the built-in none on a paid out-of-range route. That route reads no field slot. Do not interpret a returned none as an allowance stop.

SOURCE: E3-b get; docs/spec/evaluator/GET.md “Meaning” (zero origin adopted), “Access discipline” (proposed). Candidate/record 05.

## 06 · Compare natural numbers

**New concept:** a choice value instead of a numeral.

Determine which of 2 and 5 is larger. This is not subtraction or a Boolean conversion.

```
order_with_five(x) = compare(x,5)
input 2
```

**Prediction and checked result:** order.0(⟨⟩), i.e. less. Widths 2 and 3 differ, p=4. Compare quote is (2+3+3+16+1,2)=(25,2). Entry/read/read add 3 work, total (28,2), remainder (972,98).

**Telling records:** `main.s1` selects tag 0, debit (25,2), available (972,98). The E3 different-width rule requires no digit comparison; there is one order formation, construction 2. On equal widths the work quote has the additional 2m term. Do not infer access traces from the value alone.

**Question.** Why does a larger-width positive natural exceed the smaller-width one? **Answer.** Its highest binary place alone exceeds every natural of smaller width. The range check at admission supports this premise; a mere printed label is not that check.

SOURCE: E3-b compare.different-width and compare.same-width; docs/spec/evaluator/COMPARE.md “Judgment and representation” and “Work row.” Candidate/record 06.

## 07 · Use a comparison to choose a computation

**New concept:** case analysis, not speculative execution of both sides.

Compute max(x,5). Write each alternative; only the selected continuation executes.

```
maximum(x) =
    when compare(x,5):
        less    -> 5
        equal   -> x
        greater -> x
input 2
```

**Prediction and checked result:** 5. Comparison prefix as in 06 costs (28,2). The less-arm literal read costs (1,0), so total (29,2), available (971,98). Other arms are not reached.

**Telling records:** `main.s2` comparison pays (25,2), available (972,98), before structural analysis selects its less arm. Linked-exact thus reports an available pair **different from final availability**. Structural analysis does not accept a paid-event selection; separate evidence of the branch is needed to establish coverage.

**Question.** Can all branches use the bound payload of another branch? **Answer.** No. An arm binding is local to that arm; the subject and other continuations do not see it. No such binding is needed to choose the maximum. All written arms still belong to admission.

SOURCE: E3-a a3b-pair, E3-b choice.analysis, E3-c and E3-e; docs/spec/evaluator/ANALYSIS.md “Transition” and “Trial price.” Candidate/record 07.

## 08 · A group table and a finite associativity check

**New concept:** call a reusable definition; use repeated calls to carry out a finite case argument.

Carrier {0,1}; operation table for the cyclic group of order two:
 
| · | 0 | 1 |
|---|---:|---:|
| 0 | 0 | 1 |
| 1 | 1 | 0 |

```
T = ⟨⟨0,1⟩, ⟨1,0⟩⟩_pooled
mul(x,y) = get(get(T,x),y)
association(dummy) =
    ⟨ compare(mul(mul(a,b),c), mul(a,mul(b,c)))
      for each triple (a,b,c) in {0,1}³, in lexicographic order ⟩
input 0
```

The “for each” is **mathematical shorthand for eight written expressions**, not a supported loop or comprehension. The candidate has a unary entry (its admitted argument is unused), and a separate two-parameter definition with ordinary calls. Each call evaluates distinct written argument positions, including calls with equal values, so paid producers are distinct. No rule or guard syntax is required. The eight triples are 000,001,010,011,100,101,110,111. Both groupings return respectively 0,1,1,0,1,0,0,1. All eight comparisons return order.1(⟨⟩). These are a direct finite check of associativity on the carrier, assuming the table and exact results are established, **not** a proof about all groups or all representations of this group.

**Prediction and checked result:** tuple of eight equal cases. Each `mul` body spends three reads and two in-range get quotes (3,0) = (9,0). A simple call adds two reads and one call fee, (12,0); an outer call with one nested result adds (11,0) beyond it. Thus both sides of an associativity test cost 46 work. Both results have one-bit natural widths, p=4. Each comparison costs (24,2); 8 tests cost (560,16). Building a tuple of eight cases gives h=1 per case, so (17,9); adding entry yields (578,25). Available (422,75).

**Telling records:** exactly 250 modeled priced attempts, `main.s1` final tuple debit (17,9) and available (422,75). The trace contains calls to the one mul definition with distinct visits; no unstated cache savings. Even the eight identical compare-case contents contribute separately to tuple work and construction.

**Question.** When could this be a proof of associativity rather than eight confirming examples? **Answer.** When {0,1} is the whole carrier, the operation is total on it and the eight exact equalities have checked evidence, completeness of the Cartesian cube gives the finite law. Showing identity and inverses would require their own arguments. E3 does not automatically promote the computed tuple to a theorem; this paper model does not act as the trusted evaluator or certify those independent premises.

SOURCE: DESIGN §1.8 and §23.2; E3-a call forms/positive arity, E3-b call and tuple, E3-c actual position origins; docs/spec/evaluator/CALL.md “Prepayment check.” Candidate/record 08.

## 09 · Euclid on positive naturals

**New concept:** recursion that follows a mathematical decreasing quantity.

Compute gcd(a,b) by subtraction, using comparisons and explicit complete arms. Restrict the mathematical example to positive naturals: zero inputs are outside its gcd termination argument.

```
gcd_start(x) = g(x,4)
g(a,b) =
    when compare(a,b):
        less    -> g(a,b −ₙ a)
        equal   -> a
        greater -> g(a −ₙ b,b)
input 6
```

E3-b gives the natural subtraction row explicitly; no divmod or loop is used. The two recursive calls are self calls in selected whole-result continuations, the jump domain described by E3-c; both operands of any primitive are local reads. The candidate uses plain, non-ruled definitions; no guard or termination certificate is passed. The paper model bounds invocation depth for this example only, and does not claim to model the physical jump stack.

**Prediction and checked result:** 2. Mathematical reason: a common divisor of a and b divides their difference, and conversely a divisor of their difference and the smaller divides both. A strict step leaves positive arguments and decreases a+b. Equality is the base case. Therefore the recursive mathematical procedure preserves the gcd and terminates for positive input. That is a paper proof over the stated mathematical model, distinct from the observed run.

| Pair | branch | Work accounting | Construction |
|---|---|---:|---:|
| setup | enter main and call | 4 | 0 |
| (6,4) | greater | comparison+reads 38; subtraction+reads/other arg/call 41 | 4 |
| (2,4) | less | comparison+reads 27; subtraction+reads/other arg/call 36 | 4 |
| (2,2) | equal | comparison+reads 30; return read 1 | 2 |

Total (177,10), final (823,90). The selected observer event is `g.s2` visit 3, the equal-width comparison, debit (28,2), available (824,90). Its last local read still costs 1. Across these invocations the same comparison site is reached three times; the model uses visit counts, not claimed private activation IDs.

**Question.** Does the proof guarantee a completed run on every positive input? **Answer.** It guarantees mathematical termination, not enough W or C for every start or freedom from physical interruption. A finite grant can stop before the next paid step. No certificate admission or resource qualification of the recursive program is claimed.

SOURCE: E3-b sub.natural, compare, call; E3-c jump condition; E3-a no guards/divmod. docs/spec/evaluator/CERTIFICATE.md considers syntactic totality in its own domain; this program is not presented as accepted by that checker. Candidate/record 09.

## 10 · A mathematically defined result that the run cannot afford

**New concept:** allowance stop with a retained paid prefix.

Return to the addition from 02, grant only (32,2).

```
total(x) = x +ₙ 3
input 2; W=32; C=2
```

Its mathematical answer is still 5. The **run** does not return 5. Entry and two reads cost (3,0); at the addition, available is (29,2). Work can fund exact sizing. Result size is 3, so construction is short by 1. The work reservation is released without debit for the addition. Total paid (3,0), remaining (29,2). The ordinary normalized projection is a construction allowance stop, no result. Linked selection of the refused addition buys zero debit and remaining (29,2).

**Telling records:** `main.s1` visit 1, request (29,3), deficit (0,1), no Commit. No work of this attempted addition is charged to the settled account. The model states the logical refusal, not the exact hold/release fragment bytes, which the installed evidence would need to establish. Contrast 02 where the full grant admits the same arithmetic.

**Question.** Does stopping show the mathematical theorem false, or mean the computation had no defined meaning? **Answer.** Neither. A shortage in one execution denies a result for this start and grant. Evidence from an unfinished prefix is not a theorem about the value. It is not an unqualified host resource failure either.

SOURCE: E3-b arithmetic funding and “For a known request”; E3-e projection and sample. docs/spec/evaluator/OUTCOME.md “Rules” distinguishes outcome classifications in its own later-batch scope. Candidate/record 10.

---

## What Loom does not promise here

- It does not prove a universal law merely because several values agreed. The source design attaches scope and evidence; a complete finite census still owes completeness, exactness and the premises of the law.
- It does not equate logical work with milliseconds, logical construction with currently live cells or physical bytes. Content interning does not erase logical charges.
- It does not promise all recursive terms terminate or every finite allowance suffices; an allowance stop is not a returned value and is not an installed host-stop qualification.
- It does not make this readable syntax an accepted surface language. These candidate documents use the listed E3 resolved forms, not an independently reviewed binding to a released image. No native, compiled or reference runtime is executed here.
- It does not confer full evidence from an ordinary returned content or one linked sample. Exact reached events, origin, published bytes, cleanup and correspondence require separate evidence. No optimiser or alternative representation is tested by this tutorial.

See E3/QUESTIONS.md “Evidence still due”, E3-g “Boundary”, DESIGN §1.1, §23.2, and FRONT-PAGE.md draft explanation of representations and workloads.

## Awkward places to improve for a first reader (PROPOSED)

1. The term “profile” presently does much work for a beginner: a3a-pair allows comparison, a3b-pair adds analysis and rule selection. A tiny accepted-form grid with one refusal or missing-row example would reduce accidental use of old modes, without changing semantics.
2. The beginner wants a notation and a way to run it, yet the provided boundary is resolved JSON plus exact identity/descriptor bindings. Supply one reviewed source-to-resolved walkthrough and one full accepted start/receipt pair before scripting “try this”.
3. `order.1(⟨⟩)` is equality, not the Boolean 1. A three-row choice table with payload, meaning and branch binding beside it would help.
4. "Work" versus "construction" is initially counterintuitive: previously pooled 9 costs a read, while a constructed equal result owes construction. Place the two side by side before discussing representation savings.
5. For linked-exact, give an explicit timeline as in 07, where the bought availability is not the terminal balance. Keep private traces clearly separated from ordinary observations.
6. Euclid teaches the difference between proof of decreasing measure and completion under a grant. A supported checker example with an agreed evidence boundary would make the next tutorial stronger. Do not invent a certification syntax first.
7. The general mathematical notation and the fragment runtime vocabulary are at different stages. Introduce theory/sort/model/carrier in prose now, then offer a reviewed model declaration example only when a concrete form is available. No implication that E3 accepts a whole theory declaration.
8. Several source pages describe older profiles and E3 explicitly changes them. Cross-link each illustrative quote to the governing edition and its standing so a reader does not accidentally import B4 or B14 conditions into a3b-pair.

## Sources and verification boundary

All 18 supplied public files are byte-hash bound in INPUT_BINDINGS.json at the single pin above. Key paths used by the examples: compiler/m2/editions/E3/EDITION.md (E3-a–g), compiler/m2/editions/E3/QUESTIONS.md, reference/ocaml/PROGRAM-INPUT.md, docs/design/DESIGN.md and FRONT-PAGE.md; docs/spec/evaluator/{ADD,COMPARE,CASE,CHOICE,ANALYSIS,MATCH,CALL,LET,TUPLE,GET,OUTCOME,OBSERVATION,CERTIFICATE}.md for background and limits where operative. E3-b's row table and E3-a/c/e take precedence over different historical profiles. Quotations and terms retain their stated SOURCE, proposed or decided standing. The hand arithmetic in HAND-PREDICTIONS.md was written before the model was run; MODEL.log gives the actual check. That result is bounded logical agreement only.
