# Source notation inventory and proposed completion

All citations are paths relative to the exact source pin in INPUT_BINDINGS.json, and line numbers are in those fetched files, not historical Dnn references in evaluator pages. SOURCE labels below report what the text says, not independent adoption or execution. DESIGN.md §0.5 line 45 says concrete syntax is illustrative unless specifically fixed; line 15 explains tag scope. FRONT-PAGE.md:62–86 separates decisions, proposals and later questions; it contains no alternative complete evaluator grammar. E3 itself begins at line 3 "PROPOSED · Draft for review." This delivery adopts nothing.

| Form | SOURCE at this pin and standing | PROPOSED trial spelling/disposition |
|---|---|---|
| Program, entry | reference/ocaml/PROGRAM-INPUT.md:24–34 (PI below); compiler/m2/editions/E3/EDITION.md:11 (E3 below) ordinary document requires one plain unary entry | input v; entry f; then definitions, explicit terminators. Entry event implicit, not a term. |
| Local | docs/design/DESIGN.md:1854,1865 (D below), variable core form decided; E3:15 explicit resolved binder | x; resolve nearest enclosing lexical binder, parameter, or pattern variable |
| Literal | D1851,1854,1865 explicitly includes supported composite literal occurrences; E3:13,15,39 | n or literal v. Bare tuple/case always *formation*. New keyword avoids ambiguity in D's overlapping value and expression grammar. |
| Plain definition and call | D1853–54 first-order syntax and D1865 first-order decision; E3:15 positive arity; docs/spec/evaluator/CALL.md:3,17 work-rate choice not a notation decision | f(x,y) = e; f(e,e) |
| Let | D1854 illustrative, D2496–2506 decided structural form, proposed record/run details; docs/spec/evaluator/LET.md:3–5,9 preserves lexical extension/read | let x = e; e; recursive parse; initializer scope excludes x |
| Tuple including empty | D1851,1855,1865,2015; docs/spec/evaluator/TUPLE.md:3,11; E3:15,47 trial charge | tuple(e, e), tuple() |
| Choice declaration | D1852,2017–25; docs/spec/evaluator/CHOICE.md:3,9,11; uniqueness decided, text spelling illustrative, counts proposed; E3:13 | a has k cases; ordered pair representation |
| Case formation | D1855,2015–25; CHOICE.md:3; E3:15,27 | a.j(e), tag numeric only; a case has one payload |
| Case analysis, branch, else | D1856,2027–35; CHOICE.md:3; docs/spec/evaluator/ANALYSIS.md:3,9–16; E3:15,29,106,112. Omitted else with all numbers covered decided; else taking wrong kind open, current trial does not do so. | case e of a { a.j(x) => e; else => e; }; header a and braces proposed, handle zero branches and else-only without guessing choice. |
| Binary add/sub/compare | D1858,1865 illustrative forms; E3:9,15,23–24,30–32,44–45 | add(e,e), sub(e,e), compare(e,e). No infix or precedence. |
| Unary length, binary get | D1859–60, E3:9,15,33–37 | length(e), get(e,e) |
| Ordered rules and variable patterns | docs/spec/evaluator/MATCH.md:3,11–13 (first-match decided, exact trial matching proposed); E3:15 and 41–42 | rules f(a,b) { (x,y) = e; ... } explicit parameter vector independent of pattern bindings; rules group/brace syntax new and unadopted; patterns x. |
| Constructor patterns | MATCH.md:9–13 trial; PI:46–50 and E3:15 explicit zero/one child | a.j() matches empty payload; a.j(p) recursively matches one payload. No tuple pattern or guard. Bare constructor omitted to avoid confusion with variable. |
| Pool, offered roots and builtin constants | E3:11,13; PI:28–34; E2 compiler/m2/editions/E2/EDITION.md:29–34 historical predecessor, not authority for E3 node format | input v; plus inferred literal roots, decimal naturals, recursively stored tuple/case values; auto empty and none as E3 admits, not silently created as paid expressions. No arbitrary extra pool labels. |
| Profile boundary | E3:9,11,75,98,112; E2:13–23 distinguishes diagnostic-only case and omitted analysis/rules, no reinterpretation | only a3b-pair; a3a lacks rule/analysis rows. No new source aliases for old layouts. |
| Names | PI:18 strict UTF-8, no escape sequences, preserves normalization; PI:56 not empty, excludes dots from def/site/param/pattern names, reserves entry as site/parameter; E3:15 choice names have additional punctuation exclusions | unreserved ASCII identifiers, narrower than E3. Parameter s[0-9]+ excluded to avoid generated-site collisions. Exact general name support and quoting are open. |
| Run context/observer | PI:18,24–34, E3:11,102,110–12; input written order distinct from sorted output records | synthetic envelope same grants/profile/selection across samples. Caller must bind actual context outside text; not a sealed public purchase. |

## Specific owner choices (not adopted)
1. Use delimiters braces for analysis/rules and semicolon at each branch/definition. Alternative indentation would need a separate whitespace rule. Braces make termination independent of expression shape and allow multiline definitions.
2. A separate literal marker is necessary if composite formations and pooled compound reads are both printable. A pooled tuple read can cost differently from forming it, even though obtained contents agree (E3:38–47). Recommend explicit marker, not contextual guessing.
3. Existing rule notation f(patterns)=e leaves formal parameter metadata and grouping implicit. Retain a header with formal names, followed by ordered heads; otherwise two different admitted definitions differing only in hidden formal vector spellings cannot both recover byte identity.
4. Explicit analysis choice name even if no branch is present. With only else and no tag, a choice cannot be inferred; two analyses of the same subject with different choices can produce different answers. 
5. Keep canonical source text as a view over a graph and carry a separately checked original-byte/identity envelope for exact replay. The source must not fix grants or selection implicitly in deployed use. Fixed synthetic envelope here solely for measurable comparison.
