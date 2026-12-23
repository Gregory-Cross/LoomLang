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
