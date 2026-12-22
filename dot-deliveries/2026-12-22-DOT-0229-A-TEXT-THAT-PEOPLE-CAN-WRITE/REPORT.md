# PARTIAL — a small text for whole E3 programs (0229)

**Verdict.** PROPOSED: a human-writable, deterministic text subset covering all ten E3 expression encodings (twelve forms when the three binary prim operations are counted separately), both pattern encodings, including zero/one-child constructor patterns, choice declarations, one plain unary entry, ordered definitions and ruled bodies. SOURCE (new author tests): 10/10 hand examples, 2,000/2,000 random draws, 30/30 ordinary mistaken-source cases, and three large programs with 151, 225 and 201 expression sites behaved as predicted. Exact document-byte roundtrip holds for the defined canonical text-produced subset. **Not established:** arbitrary admitted E3 document byte roundtrip, installed reference/image admission or evaluation, fixed upstream syntax, full UTF-8 naming, a compiled reader, actual descriptor/fixture binding. These are substantive boundaries, so this is PARTIAL author evidence, not an adoption recommendation disguised as a completed reader.

## Recommendation

Use the proposed text as an authoring view, not as a replacement for the original checked document. The strongest issue isn't the parsing algorithm; it is preserving identities that a purchase and its evidence can observe. Carry a checked correspondence from text span to each graph occurrence and binding, and preserve the exact byte envelope/metadata for external starts. Do not install this prototype yet. The next small experiment should use an owner-approved notation and independently authored source→graph pairs, with an external verified E3 binding and ordinary/linked-exact comparisons on that selected installed version.

SOURCE · DESIGN.md:45 says syntax shown is illustrative unless fixed; 1848–65 supplies the prototype's named-call, let, tuple, tag, case, choice and primitive spellings. The name has k cases and name.j(e) spellings are retained, as are case branches a.j(x) => e, f(...)=e and let x=e; e. E3/EDITION.md:3,9,11,13,15 is the proposed exact edition contract. NOTATION.md inventories forms and source path/line/standing. New syntax is marked PROPOSED (entry/input directives, semicolon boundaries, explicit choice-header and braces, ruled-definition header, literal marker, ASCII names). No new syntax adopted.

### Why a marker matters
Two source forms deliberately differ:

    main(x) = tuple(literal tuple(1,2), tuple(1,2));

The first inner term is a pooled value read; the second forms a tuple after reading two fields. SOURCE, E3:39,47, these have distinct priced events. INFERENCE: even where content agrees, treating literal formation and pooled read as one indistinguishable syntax would make exact reference agreement impossible. Similarly case x of a { else => e; } needs explicit choice identity even when no branch is written; wrong-kind subject may yield none instead of else (E3:29; ANALYSIS.md:13–15). Preserve written branch position rather than sorting by tag, since binding IDs are by written position.

## Grammar, translation and proof

- FREEZE.md was created before implementation at 2026-12-22T12:53:47Z (SHA-256 70bceda4e43289a20d0ae72bca8d2e9f6c103737afcc72755d9d4979c8ddd18c). FREEZE-ERRATUM.md before running narrows generated-site namespace: reject formal names s[0-9]+ because d.s0 could otherwise name both a parameter and let site. This is a proposal-only restriction, not a new E3 refusal.
- text_reader.py parses by disjoint keyword/name lookahead and balanced delimiters, validates names, choice and call resolution, lexical scope, arity, patterns, coverage and conservative B14 shape. It lowers preorder occurrence IDs, follows ordered heads/arms/fields, interns literal contents postorder, includes explicit plain unary entry and one rooted input. No E3 evaluator or pre-entry priority simulation.
- text_writer.py independently traverses document graph, not parser AST. It creates fresh spellings for lexical lets/arms from resolved binding identities; preserves the definition and formal/head spellings that survive the document. canonical_inverse.py refuses when retranslation bytes differ. The strict wrapper is a subset boundary intended for already validated documents, not arbitrary unsafe input.
- PROOF.md states structural induction: grammar has unique parse, canonical site and stored value numbering is deterministic, lexical binding relation is preserved, independent inverse reconstructs original canonical bytes. This is a proof sketch from this grammar/data mapping, **not** a proof of evaluator or compiled equivalence.

The generated JSON represents a resolved **program start shape**, with an illustrative fixed one-root a3b-pair envelope, not an image/purchase replay. E3:11 requires context, descriptors, grant, program and selection; PI:18 says caller labels need fixture binding. E3 cites mixed examples and descriptor.json that were not among 11 inputs. The public descriptor digest is transcribed from E3:9 but actual descriptor bytes and installed build not supplied; all context labels that need external binding are trial-unbound. E3:110's output sorting rule is not adopted as input sorting; source insertion/member order kept. E2:29 describes the distinct child-offer shape which omits program, and the card cannot establish actual M2-offer-1 transport for E3 from these supplied documents alone. Exact source mapping must not silently erase these uncertainties.

### What roundtrip loses and preserves

SOURCE: E3:13–15 accepts numeral and binary natural spellings, unique pool labels, additional roots, written choice order, arbitrary permitted names, and repeat-sharing of one child in two positions of one prim. PI:18 preserves written object order; E3:11–15 binds actual bytes and selection. INFERENCE: a plain-text AST cannot invert all such distinct documents to exact original bytes. PROOF.md shows separators: change a start label, rename pool labels, unused natural, binary representation and sharing. Prototype prints distinct tree occurrences and not arbitrary graph identity, does not retain original lexical display names for let/arms or whitespace, and cannot print full envelope/alternate names without a separate representation. Cannot claim observation equivalence if selected event/site/visit or seed metadata differ. Preserve original document beside a text view; no silent normalization of imported purchases.

## New author results
All runs are new Python with standard library only, no repository execution/imports, serial under shared lock and virtual-memory ceiling 1,048,576 KiB (1 GiB); Python 3.12.16. Two initial code attempts failed before tests due syntax errors in writer dictionary extension; retained logs. Fixed implementation, not case list/predictions/seed. Successful run 2026-12-22T12:55:14Z to 12:55:16Z; 22,249 total expression sites in random panel. Complete replay command in COMMANDS.md.

| Panel | Checks and outcome |
|---|---|
| Ten fixed examples | 10/10 exact canonical byte equality via read→print→read, independent tree traversal and stipulated expected anchors (literal vs formation, shadowed bindings, rule head payload/empty match, branch order and scope, zero-case full coverage). All 10 node encodings exercised, all 12 expression forms including add/sub/compare. |
| Random small programs | 2,000 draws, fixed seed 229; 1,888 distinct document digests; duplicates retained, no replacement sampling. 4–58 sites each, total 22,249. Each source generator also produces independently expected de Bruijn tree for main/helper; JSON inspector checks pool order/content, choices, site preorder, tree shape/coverage of nodes, call arity, resolved binder scope and expected structure. 2,000/2,000 exact C(P(C(T))) bytes, stable canonical printed text. Independent expected main/helper structures agree in all cases. Fixed ordered selector helper checks pattern tree shape. |
| Thirty ordinary author mistakes | 30/30 refused, all line/column/expected/found fields captured; diagnostics.json contains exact texts. This is not a comprehensive diagnostic oracle or adversarial-input qualification. Locations are 1-based character positions for this ASCII subset, not original PI byte offsets. |
| Loss controls | Source spelling/whitespace equivalent source produces same canonical bytes. Altered start/binary natural/unused natural/renamed pool and shared child not exact reconstructible; explicit wrapper rejected four outside cases; shared prim expansion control showed byte inequality. |
| Three large samples | All canonical byte roundtrips and independent shape checks passed; no performance, resource ceiling or production capacity claim. |

### Ordinary diagnostic examples
SOURCE, diagnostics.json:
- forgotten semicolon after let initializer — 3:17 expected ';', found 'y'.
- wrong branch choice — 3:28 expected option, found 'truth'.
- duplicate head variable — 3:35 expected head variable not already used, found 'a'.
- direct analysis operand — 3:13 expected named analysis result before primitive, found 'case'.
- missing definition semicolon — 3:10 expected ';', found '<eof>'.

INFERENCE: locations help quickly edit small valid-language inputs but quality can improve: after a missing comma the current recursive list parser says expected ')' rather than "comma or close"; semantic arity errors identify the call/head rather than a specific missing argument slot. The parser's first local rejection isn't E3's separate all-ground pre-entry counting or E3 tool-byte-offset procedure.

### Size (actual UTF-8 bytes including final LF)
| Case | Sites | Direct text | Canonical printed text | Generated document | Direct text/document |
|---|---:|---:|---:|---:|---:|
| Wide tuple | 151 | 678 | 628 | 5,632 | 12.04% |
| Nested fields | 225 | 1,020 | 1,052 | 7,902 | 12.91% |
| Many functions | 201 | 1,007 | 1,168 | 8,390 | 12.00% |

These are representative ordinary examples only, not a compression benchmark. The fixed envelope partly drives ratios, and human-written whitespace and names vary. READING-PAGES.md provides one reading page per example; examples/ holds all full direct/canonical texts and complete generated documents. random-digests.tsv binds every draw, and checks.log records successful counts and SHA-256 for fixed artifacts. COMMANDS.md enables deterministic replay.

## Preparation without deciding later language
- **Sorts**: SOURCE D1851–65,2015–25 notes the evaluator currently has no sorts restricting held case payloads; later sort-index/signature discussion D2204,2230. PROPOSED add optional annotated declarations/signature nodes, resolve sort and value identities separately, never infer runtime guards or changes to costs. Existing term parse independent of a future sort syntax. Reserve a separate extension grammar, no acceptance today.
- **Loops**: SOURCE D1857 has illustrative counted loop notation, E3:11 excludes loop. PROPOSED reserve a future keyword and AST form with separate written bound/seed/body and binder scopes; do not translate to recursion now (would change occurrence/visit/charge histories). Future edition needs exact rows and correspondence.
- **Modules**: SOURCE D507–508 describes proposed cross-theory references by identity, not a fixed concrete import naming rule. PROPOSED keep definition lookup as explicit identity table; later qualify names with a separately specified syntax and use module identity, not display string alone. Preserve original scope and provenance; no import/loading behavior implemented.
- **Quoted names**: SOURCE PI:18 and E3:15 allow strict scalar UTF-8 and constrain delimiters; E3 explicitly anticipates quoted printed names. PROPOSED choose a reversible escaping/quoting grammar with byte-span maps and distinguish lexical name delimiters from choice tag syntax. No silent Unicode normalization. Transport itself currently excludes JSON input escape sequences; arbitrary quote/backslash-containing source names need an agreed representation, not an escaped JSON field that current reader refuses. Use name-independent generated site IDs, avoid clashes as above.

## Open work and finish boundary
Exact arbitrary E3 byte inversion needs a format that exposes all metadata and sharing as syntax or a sidecar binding originals. Full E3 admission and reference execution require separately supplied/verified descriptor, fixtures, actual approved text grammar, and an independent correspondence checker. The provided sources' additional referred page/implementation/example artifacts were not opened or inferred. No native, compiler, performance, host resource, installation or new syntax adoption claim. Parent publishing on the dedicated branch is separate from independent review. This packet is useful bounded author evidence and a concrete proposal.
