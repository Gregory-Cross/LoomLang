# Twenty rules readers tend to forget
In every case: check document first, before executing; preserve written positions. SOURCE: PI (reference/ocaml/PROGRAM-INPUT.md) and E3-a/d. These are reference start constraints, not new accepted compiler policy.
1. A number is a canonical natural, not a generic JSON numeric value: no -0, leading zero, fractions, exponent or Boolean.
2. A string is strict UTF-8 scalar bytes without escape syntax or control bytes; never normalize equivalent spellings.
3. Reject duplicate object names even when their values agree; preserve written member order.
4. The reference reads counted bytes exactly, then EOF; its whitespace allowances differ from compiled LF-framed input.
5. Count every open container, even empty: opener 65 is refused. Report first impossible byte and correct JSON Pointer.
6. Fixed object unknown members are errors; keys in maps of data are not fixed member names.
7. E3 requires builtin_pool (possibly empty), and refuses the other modes, fixture_key, reading, statement and result_maps.
8. E3 canonical/hash labels must be K0/H0. Actual descriptor digest is a separate binding, not the names.
9. Selection triple shape is mandatory for both observers; only linked-exact asks if the selected event exists, is priced and has positive visit.
10. An absent grant differs from zero. On E3 absence of either or both axes establishes one configuration ground; zero can reach entry.
11. Every catalogue reference, cycle and duplicate value is checked even off root. Tuple order and duplicate slots are data.
12. Binary natural has nonempty low-bit-first digits, exactly declared positive width, and high one unless single zero.
13. Choice name marks forbidden in declarations are dot, parentheses, comma, and angle-tuple delimiters. Other allowed strings, including empty, are valid choice names.
14. Declared count zero is allowed; known choice with no unique declaration establishes no resolved-count ground. Root stored count and alternative are independently checked.
15. Offered/literal roots count every path. Reserved list may repeat a label. Same faulty case through two root paths counts twice.
16. Definition/site/parameter/pattern-variable names are nonempty dotless; entry is reserved for site/parameter; unused parameters still unique and distinct from sites.
17. Written tree reachability includes all definitions and rule bodies, even dead ones. Only E3 identical primitive argument positions may share a child, not general DAG sharing.
18. Calls have matching positive arity, entry is plain unary, ruled body hides its parameters, branch binder exists only in its arm.
19. E3 with one ground gives exit 0 and exactly one pre-entry record, not a successful run. Multiple grounds exit 2; count all independently of each other.
20. B14 checks live operand shapes only after zero grounds, through let bodies, not through calls. Do not reject an unmatched-call result just because it is a possible failure.
See machine-readable CATALOGUE-FINAL.json and runner-final.py. No claim that these twenty exhaust the rule set.
