# Ordinary semantic coverage (desk controls, not a mutant-program run)
The case IDs below refer to exact documents in STARTS.jsonl. Inspect the named field in RECORDS-A/B. SOURCE paths: all short names below are under docs/spec/evaluator/, plus compiler/m2/editions/E3/EDITION.md. These are predicted ordinary semantic errors which the selected observations distinguish, not executed mutations or claims about the installed evaluator.

|#|Semantic difference to detect|Case(s)|Discriminator and rule|
|---|---|---|---|
|1|Omit paid entry|001F/W|prefix starts with top.entry 1,0, ENTRY / E3-b|
|2|Literal treated as local or vice versa|001F,002F|read rows, binding vs pool label and result, LITERAL / LOCAL|
|3|Charge zero for existing empty tuple|003F/C|full 1,1 even builtin hit; C refusal, TUPLE / E3-c|
|4|Use payload's numeric value as contribution|004F|3 has width2; case quote 4,2, CASE|
|5|Evaluate repeated written primitive site only once|005F–007F|two visits, separate paid reads, ARGS / E3-a|
|6|Wrong add width price or result width|005F/C,031F/C|natural request and width; ADD|
|7|Subtract below zero or forget canonical seeded zero|006F,051F|zero result; canonical name; SUB / STORE-IDENTITY|
|8|Reverse equal/unequal comparison tags or omit equal-width term|007F,057F|order.1 vs order.0; distinct rows/tariffs, COMPARE|
|9|Index fields one-based instead of zero-based|008F|result n3, GET|
|10|Use arity's numeric value rather than width for length|009F/C|request 3,2; construction deficit one, LENGTH|
|11|Omit independent body read after let|010F/W|structural extension then local, LET / LOCAL|
|12|Charge separate callee entry|011F/W|call transfer then local, CALL|
|13|Try later specific head over earlier all-variable head|012F|rule0 selected, bound box0; later head not tried, MATCH|
|14|Stop after first matching position without checking later one|013F|first head fails at second position; second head completes; duplicate content distinct reads, MATCH|
|15|Flatten nested constructor or bind outer value instead of innermost|014F|two header/payload paths; n3 binding/result, MATCH|
|16|Try a head after all-variable first successful head|015F|head0 mismatch, head1 selected, head2 not tried, MATCH|
|17|Unmatched path skips paid call or emits enclosing tuple quote|016F/W|F ends nearest paid failure, W refuses call; no second field/tuple; UNMATCHED|
|18|Always run else when choice differs, or read payload for same-choice else|017F,018F|017 chooses else; 018 chooses outside; 018W subject cut only; ANALYSIS|
|19|Treat self-call in selected branch as depth-increasing or reuse activation|019F|transfer replacement=true, new activation, same depth; CALL / E3-c|
|20|Equal formed contents assigned distinct identities or hit free|020F/C|two singleton tuple quotes, first miss then hit, same name; outer tuple quote/cut separate; STORE-IDENTITY / E3-c|

Additional orthogonal checks: 027F and 031F exercise 66-bit natural (2^65+3) and exact sums; 043F and 061F exercise wrong-kind Add of case; 038F/044F distinguish outside tuple versus selected payload; 035F/041F establish let forwarding over formations; 076F/079F nest calls/primitive through calls. Repeated variable spelling x in distinct heads in 012, 013, 014, 015 resolves by written head; 013 chooses a different head from 012. Neither model claims physical payload/digit access, ticket ownership, actual event bytes or storage retirement from these controls. No coverage assertion for those fields.
