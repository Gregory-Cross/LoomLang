SOURCE 0541 GRAMMAR: harmless C whitespace can be normalized; diagnostic suffix is not normal record. INFERENCE: a byte-level inverse cannot depend on abstract steps alone. The two snippets below have the same helper, argument roles and control destination, but are distinct bytes:

    if(!a1_step(r,&f,0)) goto stop;
    if ( ! a1_step(r, &f, 0) ) goto stop;

One space is already a separating example. A decoded step (step,0,stop) contains no whitespace or original literal spelling. A canonical printer could choose one spelling, but cannot reconstruct both. Preserve a concrete syntax layer (token spelling + trivia + source metadata) in addition to the abstract machine steps if byte equality is required. The measured 734 table-prefix roundtrips and any R2 full roundtrips are lossless token/trivia inverses, not step-only reconstruction; no hidden raw source field, but token spelling is deliberately retained. No proof of unique C source from semantics.

PROPOSED exact grammar revision: publish grammar as a token schema with helper fixed patterns, all C punctuation, integer/sentinel representations (including the fixed helper's hex literal), exact type and declaration names, scope-specific legal trailing default initializers if older image products are included, and named concrete versus abstract syntax outputs. Then independently derive all function body instructions and source/subject correspondence; reject unrecognized token/phase, not merely all texts. Keep runtime K1–K21, printer equality and compiler ABI obligations separate.
