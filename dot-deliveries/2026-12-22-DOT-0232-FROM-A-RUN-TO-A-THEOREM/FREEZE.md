# 0232 source and model freeze

**PROPOSED** · Fixed before any model run. Ten public input files only, as listed in INPUT_BINDINGS.json at their exact commit; no linked or implied source was opened in this desk study. No project imports, native run, compilation, or receipt authentication. Status of design rules below is not a statement of implementation. The input checkout is not a source of execution.

**SOURCE** · Frozen clause anchors (line numbering within bound file; file paths relative to input root):

| Anchor | Decisive excerpt | Standing and use |
|---|---|---|
| DESIGN.md (docs/design/) 15–27 §0.2 | "A finite check establishes the cases it covers and no more (§23.2)." | Explanatory standing rule; do not upgrade a proposal to a decision. |
| DESIGN 723–736 §4.1 | "a claim never says more than its statement." | Claim record decided; evidence row including paired fields proposed. |
| DESIGN 738–747 §4.2 | "No separate status is stored." | Decided; status is contextual. |
| DESIGN 752–755 §4.4 | "Without one the result is a yes for the enumerated set, by name." | Decided covering rule; constructor split does not prove size-truncated enumeration exhaustive (proposed). |
| DESIGN 757–766 §4.5 | "A positive reading needs finite, grounded support." | Grounded-support rule; missing and conflicting dependencies do not license a yes. |
| DESIGN 797 §4.10 | "They are not points on one scale." | Decided: proof, exact computation, enumerated observation, and estimation differ in claim/evidence. |
| DESIGN 799–811 §4.11 | "Rows 1 and 4 are approved for the distinction between the checker’s answer and the statement checked." | Decided. |
| DESIGN 1098 | "A build relies on runs it made or replayed; naming a build alone authenticates nothing." | Governing qualification rule, proposed per EVIDENCE classification line 53. |
| DESIGN 1615–1636 §13.2–4 | "Every claim is about a graph." / "That the graph says what the text says is a claim." | Trusted base and reader correspondence decided; specific hash profile proposed. SkeinLab/proposers/solvers not trusted. |
| DESIGN 1647–1648 §13.6 | "Agreement on valid certificates shows nothing about a checker that accepts everything." | Decided obligations on unverified checker; a corpus result is a note; hash profile proposed. |
| DESIGN 1652–1669 §13.7–8 | "Eval settles only" (run claim for input/build/state); "the program's soundness" (additional premise). | Eval/Close/Reflect distinction and scoped soundness decided; sequence-state bytes open. |
| DESIGN 2750 §24 | "What authenticates a run record's binding to the build it names?" | Open design question, not supplied by file name or hash. |
| FRONT-PAGE.md (docs/design/) 57–66 | "evidence (what is known and why)" | Five facets decided; SRE placement open. |
| CERTIFICATE.md (docs/spec/evaluator/) 3,5–15 | "Syntactic totality of the body settles only part (3)." | Certificate is pre-execution judgment; counting/failure records proposed; not result witness. |
| EVIDENCE.md (docs/spec/evaluator/) 3,5,17–19,31,35,45–54,72 | "A foreign run without B0 replay cannot settle the membership for B0." | Direct reader trial; status rules adopted; qualification and scopes proposed; summary alone only attributed fields. |
| RESULT.md (docs/spec/evaluator/) 3–5,11–17 | "An accepting record alone supplies no checked-action totality, literal-check execution or field-admission proof." | Result map proposed; adopted action manifest, distinct result outcomes and trial forwarding. |
| OBSERVATION.md (docs/spec/evaluator/) 9,29–31 V3–4 | "A field outside F is *not checked*." | Checked-field batch rule only; independent receipt links builds/starts/observer; value match not all-field match. |
| OUTCOME.md (docs/spec/evaluator/) 9,52–55,67–69 O4/O7 | "Uncontrolled evidence cannot certify a clean stop." | Governed batch report shape; physical qualification separately owed, stack separate. |
| PROGRAM-INPUT.md (reference/ocaml/) 75,205–211,215ff | "A certificate start asks for the [syntactic-totality judgment]" | Describes installed/trial document shape; not proof native executed. Publication/flush distinction. |
| EDITION.md (compiler/m2/editions/E3/) 120–128,140 | "Never turn incomplete into return." | B08 comparer rule; E3 boundary expressly no execution/qualification. |
| 0227 REPORT.md (dot-deliveries/2026-12-22-DOT-0227-QUESTIONS-WITHOUT-A-FORMULA/) 3,9–13,17–28,115–121 | "there is no independence from an incorrect mathematical specification." | Prior bounded author evidence at different commit; no literature proof, no native run. |

**PROPOSED** · Model freeze. Four result records, not actual Loom records:
- C: count exactly one edge among all labelled undirected simple graphs on {0,1,2}.
- M: smallest n in 1..3 admitting a triangle; order n first; first witness order masks ascending in lexicographic edge positions.
- U: every labelled simple graph from n=1..3 satisfies degree-sum = 2 times edge count.
- T: table of numbers of graphs by n=1..3 and edge count.
- Scope: masks in 0..2^(n(n−1)/2)−1, every pair i<j in lexicographic order; no loops, parallel edges or unlabeled quotient. Independent low-cost derivation by edge subsets, count of choices, triangle lower-size obstruction, double counting. Prediction C=3; M=3 (mask 7); U=11 cases all pass; T rows (1),(1,1),(1,3,3,1).
- Toy checker parses its own schema; checks record labels, domain, input/config, manifest and status qualifiers, finite coverage and row arithmetic, minimum/witness, exact claim type and data values. Deliberately fictional identities; all provenance fields explicitly unverified, no authenticity simulation; reports desk consistency only.
- Exactly 20 benign controls, fixed labels Q01–Q20 as in OBLIGATIONS.md; four positive examples must pass. Input perturbations are only toy incomplete/ill-formed records in memory. No real record, actual certificate, externally generated signature, external source or machine feed is altered.
- Budget: 16 graph rows total per fixture limit, max n=3, 1 MiB JSON max, 1 GiB virtual-memory cap, serialized run. Read data only; Python standard library, no execution of source or repository code. No claims of performance.
