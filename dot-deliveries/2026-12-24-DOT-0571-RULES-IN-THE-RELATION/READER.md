# 0571 independent five-image first-ten reader (before comparison)

SOURCE E3 EDITION.md SHA08ea4aaf486853b8a4e36a6cd7ae3368d024aecf5dc5c1cbd48d43ba14ce98fc; read only that page and supplied blind/{1..5}.c, .offer.json. Exact input hashes in reader-scratch/inputs.sha256. No source AST, implementation, checker model, printer, comparison results or evaluator run. Independently decoded ordered C rule metadata and bodies by hand, then transcribed canonical E3-e/h records with a small independent script. The five sequences are bounded, all normal paid paths under given grants and schedule, no cut. Prefix raw bytes remain scratch only; report counts and digests.

Common: entry d.p then d.call arguments, paid call, rule-selection with caller activation1/callee2 and call ordinal; all g heads have a final all-variable rule, meaning_manifest head_coverage g=all-variable-head, possible_effects []. Catalogued zero canonical. Rule rows bind using actual supplying paid argument and payload depth, not physical cell number. No RULES pseudo-row event, no second entry charge. The outer d.answer tuple is pending across g's body. Argument frame closes before paid d.call, parent tuple frame still open. Rule-selection head accesses in order, exact header and payload provenance, discarded_bindings empty for these failures at first parameter.

|Image|Hand control path of first ten lines|Paid pair by line10|Last line|
|---|---|---|---|
|1|entry, local a, literal b, call, rule-selection, g.x, g.y, g.res, d.answer, projection. Input nonempty option.0(x): rule0 tag mismatch, rule1 matching option.0 header+payload but payload nonempty natural fails at depth1, rule2 tag mismatch, rule3 all vars selected.|[28,5]|projection|
|2|entry, local a, d.wrap case, literal b, call, rule-selection, g.u,g.y,g.sum,d.answer. Wrap inner option.1(x) in new option.1; rule0 selected at outer depth1 binding u to inner case; sum wrong-kind returns admitted none, no natural formed. Outer answer tuple formed2.|[29,4]|private-event d.answer|
|3|entry,a,b,call,rule-selection, analysis-enter g.outer, subject local, analysis-select, g.x,g.y. Same rejects as image1, rule3 body outer; nonempty option.0 subject selects branch0 and binds payload x; tuple operands g.x/g.y obtained, no tuple formation by tenth line.|[7,0]|private-event g.y|
|4|entry,a,b,call,rule-selection,g.x,g.y,g.res,d.answer,projection. Natural input x: all three constructor heads fail non-case at depth0, rule3 selected.|[40,5]|projection|
|5|entry,a,b,call,rule-selection,g.u,g.b,g.pair,d.answer,projection. Input inner option.1(x): first rule follows outer payload but second constructor sees natural at depth1 and rejects; second rule expects option.0 and rejects at depth0; third rule selects option.1 and binds its payload x, with second arg y.|[40,5]|projection|

The rule pattern encoding is interpreted from tables and chosen body order: positive path accesses constructor header then payload ref, only con0 also tests empty payload header. One variable head produces substitution but no accesses. Projection traverses repeated content by named slots per E3-e, not content dedup. First ten lines of image2 exclude projection; image3 exclude both tuple Commits and later projection. No claim about full later record.

|Image|Lines|Bytes|SHA256|
|---:|---:|---:|---|
|1|10|22514|3435048b600149dc2eac9c0b523e5d7e0aeb9f7534f7fa25203b38a978914833|
|2|10|22915|96dbcd4c2f0339fde47953ec0b65c50abce5606f23777ce3a1fb688d80b72790|
|3|10|21150|ddd3eb4fd8eff91550fe1181c0a13aee1c7b8d03427e08543c182bdff3367cb6|
|4|10|21489|fd1d3d75e8ddcca809355dade3f5d710ba6f85a401c2bc8076ae2e8f07d694bd|
|5|10|22096|4171dabef20c77c58b960374c2cd36a861e4b10976a5b493a3f0bbfb9a11f883|

Reader-scratch/derive.py, derive.sha256, inputs.sha256, digests.txt and raw first10 files available in scratch for exact blind comparison; no raw event bodies public. All forecasts and digests frozen before any reference/model reveal. Uncertainty: compressed C pattern representation includes terminal sentinel; inferred all-variable head coverage and rule variable paths from displayed tag offsets/depth/binder names and body order. If a byte differs, preserve this prediction and identify first path, not retrofit. NOT RUN: generated C, reference evaluator, checker, model, full-record comparison or source binding.
