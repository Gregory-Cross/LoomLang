# Forty words for mathematicians — card 0254

**SEALED — bounded author dictionary complete, independent review still owed.** Exactly 40 short definitions, 40 examples, and all 199 frozen sampled occurrences have individual contextual readings. No claim is made for any unsampled appearance. No compiler, source edit, native run, or owner decision.

**INFERENCE — executed sample results:** 178 FIT, 20 OTHER (a different sense or a technical sense not established), 1 ordinary grammatical use. No sampled wording forces a logical inconsistency of the design. This is author evidence, not an independent review or proof of all formal meanings.

SOURCE: all three named public blobs were acquired individually from Git at pinned commit `7bae139e15a710fc57c1136afbb8a795c8b267cc`; SHA-256 matched the supplied local checks and cloud copies. All paths and digests are recorded in INPUT_BINDINGS.json. DESIGN.md is exactly 3,021 physical lines; line addresses below refer to that copy. FRONT-PAGE.md and E3/EDITION.md supplement the reading, but sampling uses DESIGN only.

PROPOSED selection rule: forty high-friction names used in DESIGN that a first mathematical reader needs for meaning, written expressions, admissibility, evidence, execution, accounting or compilation.

## Dictionary in reading order

Each definition is PROPOSED (a reading aid, not a new rule); examples are constructed INFERENCES/illustrations and are not claims of compiled runs. Definitions count whitespace-separated words. The first ten are the recommended prerequisites to the rest. No definition uses a later glossary head or ordinary plural of one; logical meaning depends on the standard mathematical vocabulary listed after the dictionary.

### 1. sort
**Definition (12 words):** A mathematical classification of admissible elements, possibly indexed by other mathematical objects.
**Example:** The naturals, or vectors of a fixed length n; changing n can change which vectors are admitted.

### 2. carrier
**Definition (15 words):** The set of elements to which the operations and laws of a mathematical structure apply.
**Example:** The carrier of the monoid of natural numbers under addition is ℕ.

### 3. theory
**Definition (14 words):** A collection of sorts, named operations between them, mathematical assertions, and ordered expression replacements.
**Example:** A monoid theory names multiplication and a unit, and asserts associativity and the unit equations.

### 4. model
**Definition (19 words):** An assignment of carriers and functions or relations to the symbols of a theory, satisfying its stated mathematical assertions.
**Example:** The set {0,1} with XOR and unit 0 satisfies the monoid equations.

### 5. term
**Definition (18 words):** A formal expression over theories, identified by its expression shape and symbol identities, ignoring renaming of bound variables.
**Example:** add(1,2) is a term; the natural 3 can be its resulting value.

### 6. value
**Definition (17 words):** An element of a sort, obtained or already given, distinct from a term that may produce it.
**Example:** The two terms 1+2 and 3 can yield the same natural; their structures need not coincide.

### 7. occurrence
**Definition (17 words):** One position in a term, distinguished from its mathematical content and from repeated execution at that position.
**Example:** In add(x,x) the two occurrences of x are distinct even when they denote the same value.

### 8. binder
**Definition (16 words):** A term part that introduces variables and specifies which occurrences of their symbols denote those variables.
**Example:** In x ↦ x+1, the map introduces x; an unrelated y ↦ y+1 introduces its own variable.

### 9. scope
**Definition (17 words):** The set of positions, cases, or assignments over which a given name, condition, or mathematical assertion applies.
**Example:** A variable introduced in x ↦ x+1 is available inside x+1, not in an unrelated expression; a claim may cover only x>0.

### 10. reference
**Definition (18 words):** A name or written occurrence denoting an already identified element or declaration, rather than another calculation of it.
**Example:** A variable already assigned 3 can be read twice without recalculating 1+2.

### 11. environment
**Definition (15 words):** A mapping from variables introduced by binders to their obtained values in the relevant scope.
**Example:** The assignment {x↦2,y↦4} makes x+y denote 6.

### 12. literal
**Definition (21 words):** A term directly specifying an element of a sort, subject to membership conditions, instead of an operation that calculates that element.
**Example:** The written natural 6 is a literal; add(3,3) is not.

### 13. tuple
**Definition (15 words):** A finite ordered sequence of values, allowing the same value at more than one position.
**Example:** (2,2,5) has three positions, not two.

### 14. constructor
**Definition (14 words):** A named operation forming a value of a specified sort from its ordered arguments.
**Example:** With a list sort, nil is empty and cons(3,nil) forms a nonempty member.

### 15. pattern
**Definition (15 words):** A term shape made from constructors and variables, matched against values to obtain variable assignments.
**Example:** cons(x,nil) matches cons(3,nil) with x↦3 but does not match nil.

### 16. rule
**Definition (19 words):** An ordered conditional replacement of a term by another when its obtained values match and no earlier alternative applies.
**Example:** For f(0)↦0 followed by f(x)↦1, only the first applies at 0.

### 17. guard
**Definition (18 words):** A condition test attached to an action, whose failure prevents that action or selects an explicitly permitted alternative.
**Example:** A division requiring a nonzero denominator enters its calculation only when the test passes; an allowed alternative has to be specified separately.

### 18. admission
**Definition (17 words):** The examination of a term or value against specified conditions for allowable use, before that use begins.
**Example:** A vector literal of length 2 is refused when the declared sort requires length 3.

### 19. claim
**Definition (23 words):** A mathematical statement with a scope and supporting or opposing material, whose status is read under specified premises at the point of use.
**Example:** The claim that addition is commutative may have proof support for naturals but no support for another operation called add.

### 20. evidence
**Definition (15 words):** Material supporting or opposing a claim, together with the conditions on which that support depends.
**Example:** A proof with premise x>0 supports x²>0 there; a contrary example can oppose a universal assertion.

### 21. manifest
**Definition (22 words):** A collection of specified actions, assumptions and trusted premises on which a term depends, with each entry's source, role and acting time.
**Example:** A calculation relying on a named unproved law lists that reliance; a compiled alternative can add a different reliance without changing meaning.

### 22. effect
**Definition (19 words):** A named operation whose last argument is a term with bound variables specifying what is to follow the operation.
**Example:** An output operation can take a final argument y↦next(y), describing the next calculation after the answer.

### 23. observation
**Definition (16 words):** A function from mathematical objects or ordered changes to specified information, or the information it yields.
**Example:** Observing only the returned natural identifies 1+2 and 3 when both return 3; observing the expression can distinguish them.

### 24. run
**Definition (20 words):** An ordered sequence of states linked by permitted changes from an initial assignment, including recorded actions and any resulting state.
**Example:** The sequence obtaining 1, obtaining 2, and adding them returns 3; a stop can truncate it.

### 25. outcome
**Definition (19 words):** The resulting category and associated information when a run returns, fails, requests an answer, or stops under specified conditions.
**Example:** Returned(3), asked(q,E) and out-of-fuel with its held values are distinct outcomes.

### 26. continuation
**Definition (17 words):** A term with bound variables, or saved information specifying remaining transitions, that proceeds from a supplied value.
**Example:** After asking for n, n↦n+1 describes what follows the reply.

### 27. activation
**Definition (14 words):** One logical application of an operation or bound argument, with its own variable assignment.
**Example:** Two calls to f(2) have separate activations even when their argument values coincide.

### 28. visit
**Definition (18 words):** One reaching of an occurrence or an examined object during an ordered process, distinguishable from other such reachings.
**Example:** The same written addition reached on two invocations has two visits; in a graph examination a visit is one examination of a node.

### 29. allowance
**Definition (17 words):** A finite budget for a process, in one or more natural-number coordinates, decreased according to specified charges.
**Example:** An available pair (10,4) with charge (3,1) leaves (7,3) if both suffice.

### 30. reservation
**Definition (17 words):** Capacity set aside before an action, for specified bounded work or storage, retained until success or release.
**Example:** Reserve room for three cells before forming a two-position tuple; no completed charge is inferred from the reservation alone.

### 31. commit
**Definition (16 words):** The transition at which specified results, charges or actions and their required records become effective together.
**Example:** If an operation needs charge (3,1), the successful boundary publishes the result and decreases both amounts; a cut before it publishes neither.

### 32. descriptor
**Definition (21 words):** A named finite specification of how values and records are written, what charges apply, and how the chosen specification is identified.
**Example:** A named profile with separate natural-number balances W and C is distinct from a profile using one balance, even if an example gives equal results.

### 33. interned
**Definition (20 words):** Stored so items with the same specified identity share one reference; mathematical equivalence and repeated charges are not silently identified.
**Example:** Two formations of (2,3) may share stored identity yet each pays its own construction charge.

### 34. evaluator
**Definition (20 words):** A procedure implementing permitted transitions of a term and producing its value or other recorded outcome under the stated allowance.
**Example:** For add(1,2), the evaluator obtains both arguments in order and either returns 3 or reports a specified stop.

### 35. checker
**Definition (18 words):** A procedure examining a stated input against conditions, giving a specified answer whose correctness is a separate claim.
**Example:** A procedure answering yes to every membership question is not sound merely because it says yes; it must be justified.

### 36. representation
**Definition (22 words):** A relation between names in a chosen theory and values of a sort, together with matching operations and conditions on their behavior.
**Example:** A name 0 may denote every even integer; adding two such names must respect the allowed observations of addition.

### 37. tracker
**Definition (21 words):** An operation on representation names corresponding to an operation on the named values, with its required correspondence stated by a claim.
**Example:** Addition of parity names 0 and 1 gives 1; this can preserve parity observations, not exact integer answers.

### 38. plan
**Definition (20 words):** A chosen collection of decisions for carrying out a term, including representations, allowed replacements, tests, and when descriptions are produced.
**Example:** One plan stores integer values directly and another with parity names; only the appropriate observations can license the latter.

### 39. compiler
**Definition (21 words):** A procedure mapping terms to descriptions a machine can perform, with a claim relating each description’s behavior to the specified run.
**Example:** A source expression add(1,2) can be translated into machine instructions; the translation has to preserve the relevant result, charge and observations.

### 40. backend
**Definition (21 words):** The final part of a compiler converting descriptions into instructions a machine can perform, directly or by using other such procedures.
**Example:** The first proposed route emits C and relies on outside tools to produce executable bytes; a later direct emitter can replace it separately.

## Reading order and the words that look alike

The top ten entries above are the first ten to read: **sort, carrier, theory, model, term, value, occurrence, binder, scope, reference**. An especially important distinction is between a written term, its shared identity, its resulting value, and each independently reached occurrence. The next five make patterns and variable assignments intelligible.

**INFERENCE — dependency discipline.** The ordered definitions use the mathematician's ordinary vocabulary (set, element, function, relation, ordered sequence, variable, mathematical structure, equation, assertion, natural number, identity, membership) and ordinary words for actions and descriptions. They do not introduce a computing definition by using a later glossary definition. In the definition of theory, “expression replacements” is deliberately ordinary phrasing, before rule is defined. In the definition of effect the last argument is explained as a term with bound variables, rather than via the later word continuation. In observation a function is defined on objects or ordered changes; in run an ordered chain of states is used rather than referring to evaluator or outcome. In theory/model, sort is logically earlier and carrier denotes its mathematical set; no mutual definitions are needed. In representation/tracker the relation and corresponding operations are introduced first in plain mathematical language and the special name tracker follows. No irreducible definitional circle remains at the level of these reading aids; this does not purport to settle the formal premises of any theorem.

### Two names, one thing (or explicitly qualified nearby terms)

| Terms | SOURCE locations | INFERENCE |
|---|---|---|
| reference run / `step` | DESIGN L1141, L1153 | The text calls the defining program `step`; strictly its execution supplies a run, while `step` names the governing procedure. Do not equate the program and a particular trajectory. |
| written occurrence / site | DESIGN L229 (distinguish visits and activations), L1946; E3/EDITION.md L3 | In the E3 trial a site is the written expression within a definition. Occurrence and site refer to the written place, not its individual reaches. A claim's use site may be a broader location. |
| grant / allowance / fuel | DESIGN L64, L1209–L1213, L1869; E3/EDITION.md L11, L19–L47 | The offered grant sets the initial allowance. Fuel names the earlier one-coordinate budget, and work is one coordinate of the proposed paired budget. Not interchangeable when construction credit is separate. |
| holding / layout | DESIGN L371–L383 | The table explicitly labels “Holding: a layout”. This is a representation into a machine theory, not every kind of representation. |
| manifest / account | DESIGN L293–L306 | “One account” records dependencies, roles and timing. Meaning and artefact accounts are deliberately distinguished in L301–L304; their entries may differ. |
| visit / reach | DESIGN L1946; E3/EDITION.md L3 | A visit counts reaches of a written site; each reach contributes one visit in that trial. The word visit also appears in algorithmic graph examinations. |
| term / expression | DESIGN L228 | A term is expressly an expression over theories with a specified identity and stored structure. An expression in ordinary mathematics need not have the latter duties. |

### One name, two senses; names that look alike but differ

The exact exception quotations and alternative readings are listed below. In particular:

- **carrier:** algebraic universe versus a holder/package of ownership obligations. A set of all admissible values is not the particular value the owner returns.
- **model:** law-satisfying interpretation of the restricted law fragment (DESIGN L158–L160), versus model of external machine/system behavior or a finite mathematical trial. The latter uses do not by themselves attest all laws of the former. The mixed-run-law question remains open at L160.
- **reference:** name of already identified data versus a prescribed comparison procedure or numerical baseline.
- **rule:** ordered reference replacement versus ordinary governing condition or rule of evidence; DESIGN L736 explicitly separates the ordinary word from a theory's rule.
- **effect:** the operation with a bound last argument (DESIGN L142), versus its consequences recorded as dependencies (e.g. guard failure L1029). FRONT-PAGE.md's gloss “what running does” is a broader introduction, not an amendment to the former.
- **outcome:** tagged run result versus named design alternative or outcome of a research examination.
- **continuation:** saved remainder of a computation versus any possible extension of an unfinished run.
- **scope:** one broad relation of applicability, with lexical scope of variable binding and claim scope/premises as distinct instances. **Observation** likewise covers the mapping and the returned information; say which.
- **Occurrence / activation / visit** are not synonyms. The smallest separating case is one written addition in a definition called twice: one occurrence, two activations, two visits (provided each reaches it). E3 states this distinction (L3). Two equal values do not collapse visits.
- **Term / value / literal / interned** are not synonyms. The literal 3 and add(1,2) may return the same natural, yet have distinct term identities and duties. Interning does not remove a construction charge (L1967). Literal selection and construction remain different.
- **Checker / evaluator:** a checker may be a term used by the evaluator. It has a further truth/soundness obligation, not entailed by returning yes (L809, L1607, L1529).
- **Guard / evidence:** a guard performs a test at a reached site; evidence may justify not doing that test only under the applicable rule (L301–L306, L1057, L1074).
- **Reservation / commit:** setting aside resources is not making results or charges effective. A cut before commit must not be reported as a paid result (L1977, L2166).
- **Representation / tracker / plan:** a relation and its associated operations cannot by themselves settle which permitted alternatives a particular plan chooses. A plan can be refused while the term remains admitted (L1470).
- **Compiler / backend:** the backend is only the last part. The source explicitly names it separately from lowering and the reader (L340, L2211).

### Terminology convention

SOURCE: FRONT-PAGE.md L49–L58 introduces theories, sorts, models, interpretations and manifests using mathematical examples. DESIGN L126 defines a theory via sorts and L158 explains the model of the relevant law fragment. The bare evaluator uses an unsorted data representation (DESIGN L2025), which is not a new universal type system. E3's editions and trial rules are **proposed** (E3/EDITION.md L3). Throughout the dictionary, use *sort*, *theory*, *model* and *carrier* for Loom. Do not import host-language type identity. The two occurrences of “typed” in the sealed DESIGN (L1834 and L2987) describe the conventional comparison language rather than Loom. No universal claim about untested words or other editions follows.

## Tested contexts (SOURCE lines, INFERENCE judgments)
The sampling rule in FREEZE.md was fixed before retrieval: case-insensitive literal full words, not plurals or stem variants; include headings, notation, and compound constituents. First, last, and ordinal quartile positions are chosen; use all if fewer than five. Counts and coordinates distinguish repeated appearances on a single line. The full exact sampled source lines and ordinals are retained in SAMPLES.json. "FIT" means the contextual sense is consistent with the short definition, not that a theorem was proved. "OTHER" means the technical definition cannot be substituted as written or its exact formal premise is not stated; distinguish a second sense instead of alleging an error. "GRAMMAR" marks ordinary grammatical usage. Each note states why.

### sort — 5 tested uses

| Literal occurrence ordinal | DESIGN line:column | Result | Reading at this use |
|---:|---|---|---|
| 1 | L52:35 | FIT | notation identifies hidden, name and observed classifications. |
| 59 | L357:23 | FIT | indexed mathematical S is the source classification. |
| 118 | L1002:124 | FIT | membership of a literal is tested relative to A. |
| 177 | L1450:164 | FIT | constructors enumerate the alternatives of a data sort. |
| 236 | L3012:61 | FIT | the hidden classification determines admissible use-once values. |

### carrier — 5 tested uses

| Literal occurrence ordinal | DESIGN line:column | Result | Reading at this use |
|---:|---|---|---|
| 1 | L239:56 | FIT | algebraic carrier accompanies operations and laws. |
| 3 | L1412:605 | OTHER | a continuing holder of ownership obligations, not the set of elements of an algebra. |
| 5 | L2575:22 | OTHER | a returned clear/residual package from an owner, not an algebraic universe. |
| 7 | L2800:59 | OTHER | entire final owned package, not an algebraic universe. |
| 9 | L2903:61 | FIT | explicit carrier/operations/laws record for a monoid. |

### theory — 5 tested uses

| Literal occurrence ordinal | DESIGN line:column | Result | Reading at this use |
|---:|---|---|---|
| 1 | L122:360 | FIT | one of the seven named constructs. |
| 36 | L423:70 | FIT | Home supplies mathematical vocabulary, laws and expressions. |
| 72 | L736:71 | FIT | distinguishes formal rules belonging to this collection. |
| 108 | L1666:137 | FIT | soundness quantifies over statements in specified T. |
| 144 | L2944:183 | FIT | representation composition must match the middle mathematical collection. |

### model — 5 tested uses

| Literal occurrence ordinal | DESIGN line:column | Result | Reading at this use |
|---:|---|---|---|
| 1 | L144:196 | OTHER | system-call behavior description is a separate external contract rather than expressly a model satisfying §1.8 laws. |
| 11 | L553:486 | OTHER | machine-model condition uses a host-machine account; §1.8 modelhood is not asserted. |
| 21 | L1468:102 | OTHER | same machine-model conditions on the plain path, not necessarily a mathematical model of a law fragment. |
| 31 | L2648:28 | OTHER | a finite experimental model/corpus with counts, not specified as a law-satisfying interpretation of T. |
| 41 | L2928:20 | OTHER | machine-model qualification is distinct from modelhood of a theory; the hyphenated constituent is literal. |

### term — 5 tested uses

| Literal occurrence ordinal | DESIGN line:column | Result | Reading at this use |
|---:|---|---|---|
| 1 | L36:64 | FIT | a thing with five descriptions. |
| 45 | L285:1923 | FIT | image of constructor c may be a nonreturning expression; structure and value are distinct. |
| 90 | L968:3 | FIT | admission takes a term in context. |
| 134 | L1710:297 | FIT | dependency of an expression or export on a claim. |
| 179 | L2985:18 | FIT | one stated expression remains fixed under changed representation. |

### value — 5 tested uses

| Literal occurrence ordinal | DESIGN line:column | Result | Reading at this use |
|---:|---|---|---|
| 1 | L9:299 | FIT | an already held element surviving failure. |
| 98 | L366:83 | FIT | a named element may have several names. |
| 195 | L1389:351 | FIT | element transferable between tasks. |
| 292 | L2170:83 | FIT | saved rest of the run can itself be an element. |
| 389 | L3019:137 | FIT | each hidden element has a set of permitted answers. |

### occurrence — 5 tested uses

| Literal occurrence ordinal | DESIGN line:column | Result | Reading at this use |
|---:|---|---|---|
| 1 | L41:502 | FIT | written positions are evaluated separately. |
| 6 | L323:227 | FIT | each appearance in the formula is counted even when content repeats. |
| 11 | L1946:524 | FIT | occurrence plus visit identifies different reachings. |
| 16 | L2462:315 | FIT | each position in a repeated expression has its own cost. |
| 22 | L2664:332 | FIT | copies at different written places have distinct execution obligations. |

### binder — 5 tested uses

| Literal occurrence ordinal | DESIGN line:column | Result | Reading at this use |
|---:|---|---|---|
| 1 | L172:110 | FIT | a body delimits a variable scope. |
| 8 | L219:988 | FIT | the bound-argument clause introduces and governs a variable. |
| 15 | L1057:1610 | FIT | intervening variable introductions change numbering. |
| 22 | L2508:28 | FIT | an applied binder denotes the variable-introducing expression. |
| 30 | L2990:90 | FIT | let is compared with applying such an expression. |

### scope — 5 tested uses

| Literal occurrence ordinal | DESIGN line:column | Result | Reading at this use |
|---:|---|---|---|
| 1 | L9:102 | FIT | claim scope gives domain/premises, not just lexical region. |
| 38 | L622:130 | FIT | domain of values for a guarantee. |
| 75 | L1666:148 | FIT | range of statements covered by soundness. |
| 112 | L2373:89 | FIT | scopes of claims combined by domain merge. |
| 149 | L3005:102 | FIT | stated domain/premises of a rank test. |

### reference — 5 tested uses

| Literal occurrence ordinal | DESIGN line:column | Result | Reading at this use |
|---:|---|---|---|
| 1 | L41:199 | FIT | a written parameter occurrence denotes an obtained argument. |
| 35 | L1141:5 | OTHER | reference run means the normative comparison execution, not an element name. |
| 69 | L1917:31 | OTHER | reference evaluator means normative accounting authority, not a named element. |
| 103 | L2439:16 | OTHER | reference profile means normative accounting specification, not an element name. |
| 138 | L2997:145 | OTHER | comparative reported measurements constitute a baseline, not an element name. |

### environment — 5 tested uses

| Literal occurrence ordinal | DESIGN line:column | Result | Reading at this use |
|---:|---|---|---|
| 1 | L63:62 | FIT | η is the variable-value assignment. |
| 3 | L221:406 | FIT | a rule's assignment can keep an outstanding value. |
| 6 | L1155:225 | FIT | η maps bound variables to values. |
| 9 | L1322:283 | FIT | assignments can hold use-once state while suspended. |
| 12 | L2506:36 | FIT | initializer runs under the surrounding variable assignment. |

### literal — 5 tested uses

| Literal occurrence ordinal | DESIGN line:column | Result | Reading at this use |
|---:|---|---|---|
| 1 | L194:739 | FIT | compound literal-check names checking of directly specified terms; different from evaluating a calculated result. |
| 14 | L1012:5 | FIT | source membership of directly specified values. |
| 27 | L1105:21 | FIT | distinguishes directly written values from returned constructed terms. |
| 40 | L1869:1334 | FIT | the paid literal-selection expression. |
| 53 | L2960:142 | FIT | tests of direct value membership, separate from finite enumeration. |

### tuple — 5 tested uses

| Literal occurrence ordinal | DESIGN line:column | Result | Reading at this use |
|---:|---|---|---|
| 1 | L41:240 | FIT | expression forming ordered positions. |
| 20 | L1921:150 | FIT | argument tariff classifies one obtained tuple regardless of the number of its positions. |
| 39 | L1979:195 | FIT | one obtained tuple contributes one unit to argument pricing. |
| 58 | L2077:284 | FIT | formed ordered pair can have zero as divisor input and still costs construction. |
| 77 | L2849:140 | FIT | the explicit ordered sequence remains one argument. |

### constructor — 5 tested uses

| Literal occurrence ordinal | DESIGN line:column | Result | Reading at this use |
|---:|---|---|---|
| 1 | L53:40 | FIT | c is a named operation and its signature gives input and output classifications. |
| 17 | L898:458 | FIT | forming or inspecting a named data shape counts as use. |
| 33 | L1318:998 | FIT | a constructor can hold a bound parameter, with multiplicity obligations. |
| 49 | L2234:1084 | FIT | cons forms another value even if a finite declaration omits it. |
| 65 | L2964:121 | FIT | forming equal payload at different written places can have distinct events. |

### pattern — 5 tested uses

| Literal occurrence ordinal | DESIGN line:column | Result | Reading at this use |
|---:|---|---|---|
| 1 | L55:28 | FIT | mathematical notation p for a shape. |
| 7 | L219:834 | FIT | a pattern may introduce a variable. |
| 14 | L974:178 | FIT | F-Rule checks constructor shape against argument sort. |
| 20 | L2234:365 | FIT | matching a constructor shape introduces index variables. |
| 27 | L2904:76 | FIT | a translated expression need not remain a pattern; a repeated pattern variable can be invalid. |

### rule — 5 tested uses

| Literal occurrence ordinal | DESIGN line:column | Result | Reading at this use |
|---:|---|---|---|
| 1 | L15:35 | OTHER | general document prescription carrying a standing tag, not a term replacement. |
| 81 | L324:569 | OTHER | justification standard under which a run counts as evidence, not an ordered term rewrite. |
| 161 | L1170:57 | FIT | explicitly a term-replacement step requiring preservation of obtained argument values. |
| 241 | L2239:1067 | OTHER | admission policy delimiting which terms qualify, not a term rewrite. |
| 321 | L2991:81 | OTHER | one-site condition governing admission, not a term rewrite. |

### guard — 5 tested uses

| Literal occurrence ordinal | DESIGN line:column | Result | Reading at this use |
|---:|---|---|---|
| 1 | L136:460 | FIT | attached membership/condition tests precede action. |
| 21 | L833:643 | FIT | evidence cannot remove an available test merely by assumption. |
| 42 | L1066:134 | FIT | priced work for actual attached tests. |
| 62 | L1536:273 | FIT | runtime resource test is a distinct operational guard; no claim that it is a membership test. |
| 83 | L2985:98 | FIT | removal is a distinct choice requiring meaning invariance. |

### admission — 5 tested uses

| Literal occurrence ordinal | DESIGN line:column | Result | Reading at this use |
|---:|---|---|---|
| 1 | L85:7 | FIT | section name of allowable-use checks. |
| 19 | L1010:454 | FIT | checks have fixed contexts and can differ between hosts for other reasons. |
| 38 | L1240:22 | FIT | reply value is checked before continuation proceeds. |
| 57 | L2110:323 | FIT | framing and admissible imported identities must be specified before reuse. |
| 76 | L2955:45 | FIT | navigational link to prior checks. |

### claim — 5 tested uses

| Literal occurrence ordinal | DESIGN line:column | Result | Reading at this use |
|---:|---|---|---|
| 1 | L9:72 | FIT | statement carries scope, evidence and dependencies. |
| 71 | L575:262 | FIT | claims about finite stretches differ from termination claims. |
| 142 | L947:237 | FIT | both meaning-level and representation-level assertions carry justifications. |
| 212 | L1669:32 | FIT | soundness premise per trusted text. |
| 283 | L3010:42 | FIT | reading status with consistent/conflicting evidence and assumptions. |

### evidence — 5 tested uses

| Literal occurrence ordinal | DESIGN line:column | Result | Reading at this use |
|---:|---|---|---|
| 1 | L9:119 | FIT | support accompanying a statement. |
| 58 | L744:7 | FIT | later counterevidence does not erase prior evidence identity; conflict needs its own reading. |
| 116 | L1091:145 | FIT | slice 1 still records admitted support and its associated manifest. |
| 173 | L2211:325 | FIT | names trusted dependencies for which supporting proof is not yet available. |
| 231 | L3018:84 | FIT | cross-version correction requires support bound to both versions. |

### manifest — 5 tested uses

| Literal occurrence ordinal | DESIGN line:column | Result | Reading at this use |
|---:|---|---|---|
| 1 | L60:26 | FIT | notation for the account of a term. |
| 48 | L400:53 | FIT | entries classify dependencies as effect, assumption or trust. |
| 96 | L1052:202 | FIT | build/tool support goes into relevant evidence/artefact account rather than meaning account of arithmetic. |
| 143 | L1636:329 | FIT | mathematical theorem and supporting derivations carry dependencies. |
| 191 | L2985:55 | FIT | meaning account must remain stable when choices change. |

### effect — 5 tested uses

| Literal occurrence ordinal | DESIGN line:column | Result | Reading at this use |
|---:|---|---|---|
| 1 | L128:774 | FIT | index excludes actions with such final bound arguments. |
| 16 | L261:103 | FIT | text is transformed to continuation form before evaluation; quotation order matters. |
| 31 | L1029:132 | OTHER | a guard failure is an effect in the dependency account, although not itself an operation with last bound argument. |
| 46 | L1801:1275 | FIT | a function may invoke an operation of this kind; indirect effect remains relevant. |
| 61 | L2911:79 | FIT | effect elaboration converts syntax of these operations into explicit final arguments. |

### observation — 5 tested uses

| Literal occurrence ordinal | DESIGN line:column | Result | Reading at this use |
|---:|---|---|---|
| 1 | L245:4 | FIT | q is a function with invariance over equal values. |
| 7 | L1583:416 | FIT | independent measurement binds which part was entered. |
| 14 | L2262:139 | FIT | observed name serialization distinguishes caller requirements. |
| 20 | L2445:47 | FIT | algebra described on the information/facts observed by a client. |
| 27 | L3020:45 | FIT | same algebra constrains selection versus filtering. |

### run — 5 tested uses

| Literal occurrence ordinal | DESIGN line:column | Result | Reading at this use |
|---:|---|---|---|
| 1 | L9:245 | FIT | actual execution sequence explains resulting answer and effects. |
| 151 | L651:32 | FIT | whole client trajectory can diverge although every individual operation returns. |
| 302 | L1426:189 | FIT | recorded trajectory includes requests and answers. |
| 452 | L2108:243 | FIT | identity comparison order independent of current trajectory. |
| 603 | L3009:55 | GRAMMAR | run the experiment-table census uses the verb to mean perform the specified finite process, not a separate Loom noun. |

### outcome — 5 tested uses

| Literal occurrence ordinal | DESIGN line:column | Result | Reading at this use |
|---:|---|---|---|
| 1 | L134:835 | FIT | stopped/failed result category retains duties and holdings. |
| 19 | L534:14 | FIT | an outcome as an element of the result set can have frequency. |
| 37 | L1234:277 | FIT | bad reply preserves the asked category; no new outcome. |
| 55 | L1426:256 | OTHER | Outcome B and A here are named design alternatives, not results of execution. |
| 74 | L3016:54 | OTHER | experimental outcome used to discriminate explanations, not necessarily a formally permitted §8.8 outcome. |

### continuation — 5 tested uses

| Literal occurrence ordinal | DESIGN line:column | Result | Reading at this use |
|---:|---|---|---|
| 1 | L142:75 | FIT | last bound argument describes later transitions. |
| 19 | L348:208 | FIT | a bound following calculation may be called twice or once as the effect specifies. |
| 37 | L1258:126 | OTHER | generic extension of an unfinished execution, not necessarily an explicitly saved term or value. |
| 55 | L2518:173 | FIT | rest of scope includes initializer and the associated let body. |
| 74 | L2966:98 | FIT | application and successor state of saved remaining calculation. |

### activation — 5 tested uses

| Literal occurrence ordinal | DESIGN line:column | Result | Reading at this use |
|---:|---|---|---|
| 1 | L248:424 | FIT | moving a call must preserve the per-invocation assignments and obligations. |
| 11 | L1247:94 | FIT | use count compared for each corresponding invocation identity. |
| 21 | L1292:1012 | FIT | held events identify the logical invocation that raises them. |
| 31 | L2164:455 | FIT | the evidence tracks consumptions by logical invocation. |
| 42 | L2966:19 | FIT | checking invocation and scope precedes removing handler frames. |

### visit — 4 tested uses

| Literal occurrence ordinal | DESIGN line:column | Result | Reading at this use |
|---:|---|---|---|
| 1 | L190:619 | FIT | an examined graph node is reached once for the stated bounded traversal. |
| 2 | L1946:539 | FIT | the reached written occurrence receives a visit identity. |
| 3 | L2086:82 | FIT | each pair is reached for comparison; holds last until settled. |
| 4 | L2088:93 | FIT | verb describes reaching a part in recursive comparison; no claim that this is a written occurrence counter. |

### allowance — 5 tested uses

| Literal occurrence ordinal | DESIGN line:column | Result | Reading at this use |
|---:|---|---|---|
| 1 | L64:13 | FIT | k is one or two finite budget coordinates. |
| 8 | L1044:447 | FIT | literal check can reach its independent budget limit. |
| 16 | L1869:250 | FIT | paired W,C and cut record carry remaining budget and reason. |
| 24 | L2224:202 | FIT | admission literal checks have separate fixed budget. |
| 32 | L3014:96 | FIT | compare scientific searches using equal budget. |

### reservation — 5 tested uses

| Literal occurrence ordinal | DESIGN line:column | Result | Reading at this use |
|---:|---|---|---|
| 1 | L646:30 | FIT | named design to ensure sufficient stack capacity. |
| 6 | L1536:458 | FIT | physical/runtime reserve before entry and cleanup coverage. |
| 11 | L1977:821 | FIT | private buffers remain covered until discarded. |
| 16 | L2088:288 | FIT | meter reserves room for bounded frames. |
| 22 | L2814:8 | FIT | names capacities before root, prologue, guard, helper and cleanup. |

### commit — 5 tested uses

| Literal occurrence ordinal | DESIGN line:column | Result | Reading at this use |
|---:|---|---|---|
| 1 | L1296:368 | FIT | inspection distinguishes non-consuming preview from committed action. |
| 2 | L1915:752 | FIT | exact c and w become final together at event boundary. |
| 4 | L1973:810 | FIT | imperative commit everything together, with work-first precedence. |
| 6 | L1977:1384 | FIT | postcommit stop preserves already published debit and prefix. |
| 8 | L2166:226 | FIT | evidence and visible action publish as one boundary. |

### descriptor — 5 tested uses

| Literal occurrence ordinal | DESIGN line:column | Result | Reading at this use |
|---:|---|---|---|
| 1 | L1944:335 | FIT | named hash, canonical and meter profile independent of implementation. |
| 3 | L1948:1590 | FIT | retained expression qualified by named specification and row. |
| 6 | L1948:2710 | FIT | predicate for unavailable bound belongs to this specified profile. |
| 8 | L1952:80 | FIT | distinct names separate paired and scalar records. |
| 11 | L2836:70 | FIT | binding of complete specification to record is an open byte-format matter. |

### interned — 5 tested uses

| Literal occurrence ordinal | DESIGN line:column | Result | Reading at this use |
|---:|---|---|---|
| 1 | L41:367 | FIT | identical storage identity for immutable values. |
| 2 | L500:93 | FIT | evaluator node identity is same; declared symbol identity is different rule. |
| 3 | L1919:202 | FIT | immutable tuples share stored identity. |
| 4 | L1967:170 | FIT | repeated construction still owes a charge even when identity exists. |
| 5 | L2825:61 | FIT | open correspondence from external value to internal identity. |

### evaluator — 5 tested uses

| Literal occurrence ordinal | DESIGN line:column | Result | Reading at this use |
|---:|---|---|---|
| 1 | L41:66 | FIT | part that executes mathematical definitions. |
| 24 | L1066:177 | FIT | reference transitions include guard work. |
| 47 | L1611:56 | FIT | independent development-only evaluator gives a separate comparison path. |
| 70 | L1917:41 | FIT | price and event sequence fixed by reference rules. |
| 94 | L2995:51 | FIT | titled section for executing terms. |

### checker — 5 tested uses

| Literal occurrence ordinal | DESIGN line:column | Result | Reading at this use |
|---:|---|---|---|
| 1 | L37:945 | FIT | reviewable component that decides/checks specified conditions. |
| 22 | L809:59 | FIT | answer yes is distinct from truth of checked P. |
| 43 | L1529:969 | FIT | a component in checking role owes a soundness statement and damaged-certificate tests. |
| 64 | L1673:156 | FIT | alternative evidence names checker and soundness. |
| 86 | L2998:11 | FIT | comparison checker checks none on outside input; parser is not thereby a sound checker. |

### representation — 5 tested uses

| Literal occurrence ordinal | DESIGN line:column | Result | Reading at this use |
|---:|---|---|---|
| 1 | L33:33 | FIT | the name of the explorer concerns these relations. |
| 27 | L400:125 | FIT | one of three positions; may change cost without changing meaning. |
| 54 | L1524:16 | FIT | default box/handle representation relates stored names to values. |
| 81 | L2258:628 | FIT | client-sensitive representation's obligations are restricted to reachable uses. |
| 108 | L2984:18 | FIT | search for least sufficient representation over finite graphs. |

### tracker — 5 tested uses

| Literal occurrence ordinal | DESIGN line:column | Result | Reading at this use |
|---:|---|---|---|
| 1 | L61:108 | FIT | notation f-tilde for corresponding operation on names. |
| 19 | L562:423 | FIT | outputs of transformed operation name permissible source outcomes. |
| 37 | L1074:84 | FIT | tracker must cover the whole guarded action if it takes the guard inside. |
| 55 | L1840:23 | FIT | domain where corresponding operation must be defined is constrained by client. |
| 73 | L2949:100 | FIT | mutable-map representation has operations and corresponding evidence. |

### plan — 5 tested uses

| Literal occurrence ordinal | DESIGN line:column | Result | Reading at this use |
|---:|---|---|---|
| 1 | L66:13 | FIT | symbol for chosen decisions. |
| 10 | L886:140 | FIT | chosen representation can place a test. |
| 20 | L1470:466 | FIT | refusal of a plan does not necessarily make the source invalid. |
| 30 | L1598:406 | FIT | choices include building ahead of time versus during run. |
| 40 | L2986:20 | FIT | best plan is compared given alternative representations. |

### compiler — 5 tested uses

| Literal occurrence ordinal | DESIGN line:column | Result | Reading at this use |
|---:|---|---|---|
| 1 | L1:21 | FIT | title names translating mathematical expressions to executable descriptions. |
| 8 | L392:246 | FIT | compiler may change one representation/dependency position without changing meaning. |
| 15 | L1607:240 | FIT | ordinary compiler is itself used for programs that check evidence. |
| 22 | L2295:190 | FIT | optional SRE client differs from plain path. |
| 29 | L3007:24 | FIT | extending optimizer with structure constants is later work after ordinary compiler. |

### backend — 5 tested uses

| Literal occurrence ordinal | DESIGN line:column | Result | Reading at this use |
|---:|---|---|---|
| 1 | L37:9 | FIT | C route is first selected producer. |
| 7 | L340:350 | FIT | outside C compiler, assembler and linker are included here. |
| 14 | L1504:124 | FIT | target machine theory remains when final producer changes. |
| 21 | L2211:251 | FIT | root account names backend separately from lowering and reader. |
| 28 | L2978:114 | FIT | final comparison must include the named backend and lowering. |

## Exact exception quotations
SOURCE: quotations are exact substrings of the pinned DESIGN text at the addressed occurrence; where the sample is a table cell, the quoted cell is the exact table entry. INFERENCE: interpret as distinct senses or broader ordinary usage, not established contradictions to the operative rules.

### carrier, L1412:605 (OTHER)

> Owed before it stands: (1) owner completion defined for every state: `Clear` must certify that every remaining obligation was finished or transferred into `A` or another continuing carrier, since an owner can end with `Free(s)` and no wait, and `Clear(Unit)` would then leave `s` out; (2) the bridge from "no outcome holds a waiting task" to `Clear` at this call, which the first does not give; (3) the test named as §7.8 asks: a pure, total probe that returns its whole `Ended` argument with the answer, with its claim, and with the whole carrier kept on failure.

**Reading:** a continuing holder of ownership obligations, not the set of elements of an algebra.

### carrier, L2575:22 (OTHER)

> - (a) For §9.12: the carrier of a finished owner is clear or residual, where clear means this owner kept nothing, not that nothing waits; a probe that is pure, total and returns its whole argument; and the missing premise, that wherever an owner returns residual the whole outcome holds a wait.

**Reading:** a returned clear/residual package from an owner, not an algebraic universe.

### carrier, L2800:59 (OTHER)

> - How should a wait-capable owner return its entire final carrier, including obligations held by a free cell?

**Reading:** entire final owned package, not an algebraic universe.

### model, L144:196 (OTHER)

> That the host keeps it is part of the system-call model, which with the multiplicity declarations is among the declarations a build takes as true (§13.2).

**Reading:** system-call behavior description is a separate external contract rather than expressly a model satisfying §1.8 laws.

### model, L553:486 (OTHER)

> No clause that discharges a machine-model condition is assumed (§4.13).

**Reading:** machine-model condition uses a host-machine account; §1.8 modelhood is not asserted.

### model, L1468:102 (OTHER)

> For every admitted $P$ the plain path gives a plan $\pi_0$ under the default bound, with its machine-model conditions settled as §4.13 requires (§10.11).

**Reading:** same machine-model conditions on the plain path, not necessarily a mathematical model of a law fragment.

### model, L2648:28 (OTHER)

> | 1 | Use-once, the larger model, 657,283 terms: the old count accepted 37,564 wrong; clauses (a) to (d) accepted none and kept 160,022 of 161,498 right; the narrower rule kept 126,014

**Reading:** a finite experimental model/corpus with counts, not specified as a law-satisfying interpretation of T.

### model, L2928:20 (OTHER)

> - Test the machine-model guard rule on a guard and its evidence, including transitive assumptions and the marked theory’s laws.

**Reading:** machine-model qualification is distinct from modelhood of a theory; the hyphenated constituent is literal.

### reference, L1141:5 (OTHER)

> The reference run is a program for the evaluator, called `step`.

**Reading:** reference run means the normative comparison execution, not an element name.

### reference, L1917:31 (OTHER)

> The full table belongs to the reference evaluator.

**Reading:** reference evaluator means normative accounting authority, not a named element.

### reference, L2439:16 (OTHER)

> For the paired reference profile, $k$ names both allowances.

**Reading:** reference profile means normative accounting specification, not an element name.

### reference, L2997:145 (OTHER)

> Measure against direct builds with the project owner’s reported replay measurements as the reference.

**Reading:** comparative reported measurements constitute a baseline, not an element name.

### rule, L15:35 (OTHER)

> Read each tag with the statement, rule or table immediately before it.

**Reading:** general document prescription carrying a standing tag, not a term replacement.

### rule, L324:569 (OTHER)

> The account refers to the settling job or jobs; to one root job only when its record and context identify the selected evidence and recover the whole route unambiguously, with every distinct job required and the rule under which each run is evidence (§13.7).

**Reading:** justification standard under which a run counts as evidence, not an ordered term rewrite.

### rule, L2239:1067 (OTHER)

> The declared corpus also has positive controls within the narrower rule, their expected acceptance justified by that rule, which the check must accept; refusing every term fails.

**Reading:** admission policy delimiting which terms qualify, not a term rewrite.

### rule, L2991:81 (OTHER)

> - Census a let with a use-once initializer under the enclosing scope's one-site rule, including moving it to the variable and handing on the result.

**Reading:** one-site condition governing admission, not a term rewrite.

### effect, L1029:132 (OTHER)

> A membership guard has no slower branch: where its test fails the run fails, and that failure is an effect in the meaning manifest;

**Reading:** a guard failure is an effect in the dependency account, although not itself an operation with last bound argument.

### run, L3009:55 (GRAMMAR)

> - Before fixing the slice 3 sheet and coarsest query, run the experiment-table census with and without operations.

**Reading:** run the experiment-table census uses the verb to mean perform the specified finite process, not a separate Loom noun.

### outcome, L1426:256 (OTHER)

> Outcome B of §1.24 adds no take; outcome A would add it if chosen later.

**Reading:** Outcome B and A here are named design alternatives, not results of execution.

### outcome, L3016:54 (OTHER)

> - At the first disagreement-selected probe, name the outcome that would change the explanation.

**Reading:** experimental outcome used to discriminate explanations, not necessarily a formally permitted §8.8 outcome.

### continuation, L1258:126 (OTHER)

> - Established mismatch: one checked violation of those requirements, or of the applicable stop requirements (§8.12), that no continuation of the unfinished runs could remove.

**Reading:** generic extension of an unfinished execution, not necessarily an explicitly saved term or value.

## Checks and limits
Executed bounded Python checks: all three input hashes; all 40 frozen heads and 199 sample addresses; all 40 definitions have 1–30 words (observed maximum 23); all 21 exception quotations contain the exact sampled occurrence. The later-head lexical control found zero forward hits across all definitions. It checks standard spellings and plurals, not every conceptual dependency; order and the plain mathematical vocabulary were additionally reviewed by hand.
The root Dot independently recomputed the same forty literal-head counts, ordinal sample selection, 199 line and column addresses and exact line text via direct substring/boundary checks; all agreed. This checks address evidence, not exhaustive semantic correctness. The independent reviewer still has to sample other contexts.

Commands are in COMMANDS.md, the sample generator and report builder are delivered as replayable standard-library scripts. SOURCE: no unlisted repository source or imported material was read. All output remains author evidence; no change of design standing, terminology mandate beyond this reading aid, proof or qualification is implied.

