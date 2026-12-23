# Frozen table from the E3 page alone (before evaluator / peer review)
SOURCE E3 L19 (arity, patterns, scope), L29–30 (ordered obtained distinct paid producers), L45–47 (structural complete head and failure), L75–77 (restart, shape, depth, tentative substitution, transfer), L112 (zero/one-based counts), L126–130 (paid-site before/hold/commit interruption vs WorkCheck refusal), L148–150 (rule-selection fields). INFERENCE: matching has no event and cannot itself consume work or be selected as a priced site. A "refusal/stop in the middle of choosing" must be separated into prior call refusal, scheduled prior call boundary, and first subsequent priced event after selected match; no invented halfway matcher boundary.

| ID | Table row and smallest-shaped discriminant | Expected choice |
|---|---|---|
| R01 | variable first head, one natural | first fits, binds reference |
| R02 | same resolved choice, wrong ordinal; one constructor | rule0 different-tag pos1 depth0, fallback rule1 |
| R03 | different resolved choice, same ordinal | rule0 different-tag pos1 depth0, rule1 |
| R04 | pattern constructor, natural subject | non-case pos1 d0, rule1 |
| R05 | pattern constructor, empty tuple subject | non-case pos1 d0, rule1 |
| R06 | con0 matches tag but nonempty payload | non-empty-payload pos1 d1, rule1 |
| R07 | nested constructor wrong inner ordinal | different-tag pos1 d1, rule1 |
| R08 | nested constructor has natural inner subject | non-case pos1 d1, rule1 |
| R09 | head fails position2 after one var | discarded prefix, fallback |
| R10 | head fails position3 after two vars | discarded two, fallback |
| R11 | head fails position4 after three vars | discarded three, fallback |
| R12 | first full head with three variables, return third | ordered substitution and chosen position |
| R13 | two heads both fit, different literal answers | rule0 first, no visit to later head |
| R14 | no head fits, distinct arguments | ordered failure vector, no body |
| R15 | no head fits, repeated reference in two separately paid positions | ordered duplicate failure entries, no body |
| R16 | con0 payload is freshly formed empty tuple | fits by shape, not by owner/backing |
| R17 | nested successful constructors, variable at depth2 plus second argument | rule0, ordered binding/evidence |
| R18 | self-call after selected rule1, inner base shape fits rule0 | restart at rule0 new activation |
| R19 | same written self-call reached twice; nested depth3 | restart + visits, separate activations |
| R20 | call argument count != definition arity | document error, no paid event |
| R21 | written head arity != definition arity | one rule-head-arity report, no entry |
| R22 | dead second rule after all-variable first has out-of-range pattern | one pattern-alternative-out-of-range report despite not selected |
| R23 | bare none from outside analysis offered to variable head | structural reference and subject payment both retained in ready argument/binding |
| R24 | failing nested call in outer call argument one, later operand unvisited | nearest failure, no outer quote |
| R25 | two rejects then third head fits | ordered rejected rule0,rule1 then selected rule2 |
| R26 | a3a ruled definition (called) | missing-operation-row preentry report |

For admitted rows generate N normal, R call refusal (work insufficient at first ruled call once all args paid), B/S/C host stop at before-quote/hold/commit of same call, D work refusal at the first priced body event *after* first successful rule selection (none for unmatched). For R18/R19 also inner-call stop/refusal to show a previous selection remains. For malformed/ground rows grant0 and valid call stop schedule controls still pre-entry, no paid selection. The table's scope is finite discriminants, not a proof of globally shortest valid JSON bytes. Aim for smallest number of sites/pattern positions within each condition; distinct literals chosen to separate order and substitution. Exact forecast code/data will be frozen before native execution; no peer raw answers consulted in design.
