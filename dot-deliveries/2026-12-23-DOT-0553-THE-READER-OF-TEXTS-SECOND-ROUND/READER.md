# Independent cutter-only review (0553)

Verdict: PASS for these bounded lexical controls, not a parser or semantic verdict.

Read only the already-bound grammar/report, own pre-reveal plan, and the final cutter (no parser, author tests or outcomes). Verified cutter SHA256 4edb5d56ec118dec5b7e65addacdf7a6d42c482a2b014366ca3b6b26cdde5be2. Forty independent byte snippets with explicit token arrays or OUTSIDE expectations are in reader-cutter.py; its hash was recorded before the execution in reader-cutter-plan.sha256. Run python -B q0553/reader-cutter.py; observed TOTAL 40/40. Every one of the 33 accepted snippets has exact token array, original byte reconstruction and correct byte-offset/LF line position for each token. Seven refusals matched as predicted, all preserved in reader-cutter.log; no raw evaluator inputs or outputs.

The distinctive comparisons (number of tokens):

- goto stop; 3 / gotostop; 2. return false; 3 / returnfalse; 2; return false0; 3 with false0 one word. Tabs/LF separate exactly and survive reconstruction.
- r->activation 3 / r- >activation 4. if(b==0) 6 / if(b= =0) 7. b?0:1 5. x>>=2 3 / x> >=2 4.
- Twelve, twelve-u and twelve-abc each one preprocessing number in the nine-token call; lexical acceptance is not canonical D acceptance. Large unsigned tag is 1 / separated suffix 2. 012, 1.0, 1e+2 and .5e-2 each 1; 1e +2 has 3.
- goto with block or line comment remains 3 including semicolon; got/**/ostop; is got,ostop,; (3), not goto,stop,;. Actual original comment bytes retained.
- Each of four escaped literals cuts as a single lexeme even when octal contents are not valid canonical S (invalid UTF-8, NUL, short escape): correct cutter-only acceptance. "alpha" 1 / "al""pha" 2. Literal checking belongs to subsequent grammar.
- Both LF and CRLF splices, trigraph, non-ASCII and raw NUL refuse as outside unspliced ASCII dialect. Unterminated comment and unclosed quotation refuse separately. These seven refusals are outside model scope, not proof of semantic invalidity.

The cutter is explicitly a preprocessing-token cutter for unspliced ASCII emitted C. Refusals due to unsupported translation-phase forms do not demonstrate incorrect C computation. Its accepted tokens are not whole-file grammar acceptance, nor independent proof of tokenization beyond this panel. It intentionally leaves identifier membership, D/U/S canonical validity, comment policy, grammar and source-row relation to later stages. C preprocessing header-name context and line endings other than LF are not certified by these controls; test only exact byte and LF positions here. No parser review, compiler execution, emitter or evaluator claim.
