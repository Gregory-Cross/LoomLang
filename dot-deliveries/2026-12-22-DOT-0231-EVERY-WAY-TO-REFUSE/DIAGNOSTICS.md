# Refusal inventory and diagnostic comparison
SOURCE locations below are E3/EDITION.md at the bound pin. Exact E3-d table
has 21 distinct cause strings. This packet's model checks 17 distinct
non-range strings (19 paired rows); four range predicates are symbolic only.
A model locus is a short abstract array, never an exact E3 record.

| Cause | E3 line | Category | Locus and additional fields per table | Pair / disposition |
|---|---:|---|---|---|
| missing-required-grant | 81 | configuration | export(export); none | P16, P17 |
| visit-zero | 82 | configuration | selection(selection); none | P18 |
| unknown-occurrence | 83 | configuration | selection(selection); none | P19 |
| structural-selection | 84 | admission | selection(selection); none | P20 |
| unadmitted-handle | 85 | admission | handle(admission_map,offered); none | P21 |
| built-in-choice-redeclared | 86 | admission | declaration(declaration_position); choice | P22 |
| duplicate-choice-declaration | 86 | admission | declaration(declaration_position); choice | P23 |
| choice-descriptor-outside-program | 87 | admission | input(handle,reference), literal(definition,occurrence,reference,site) or builtin(reference); alternative, catalogue_reference, choice, count, path | P24, X09 (abstract root facts) |
| root-case-number-out-of-range | 87 | admission | same root loci and extras | symbolic S04 |
| undeclared-choice | 88 | admission | constructor(definition,occurrence); choice, alternative | P25 |
| case-number-out-of-range | 89 | admission | constructor(definition,occurrence); choice, alternative, count | symbolic S04 |
| undeclared-analysis-choice | 90 | admission | occurrence(definition,occurrence); choice | P26 |
| duplicate-branch-number | 91 | admission | occurrence(definition,occurrence); choice, position, alternative, count when resolved | P27 |
| branch-number-out-of-range | 91 | admission | occurrence(definition,occurrence); choice, position, alternative, count when resolved | symbolic S04 |
| incomplete-case-coverage | 92 | admission | occurrence(definition,occurrence); none | P28 |
| empty-rule-definition | 93 | admission | definition(definition); none | P29 |
| rule-head-arity | 94 | admission | rule-head(definition,rule); expected, observed | P30 |
| duplicate-pattern-variable | 95 | admission | rule-head(definition,rule,parameter_position,payload_depth); variable | P31 |
| undeclared-pattern-choice | 96 | admission | same rule-head path; choice | P32 |
| pattern-alternative-out-of-range | 97 | admission | same rule-head path; choice, alternative, count | symbolic S04 |
| missing-operation-row | 98 | profile | occurrence(definition,occurrence) or definition(definition); operation, profile | P33, P34 |

SOURCE E3 75,77,108,110: valid document with exactly one ground emits one
located line (batch, start, observer, kind, report; kind pre-entry), exit 0;
report has category, cause, detail equal to cause, phase pre-entry, program
subject and locus, only listed extras. Neither debit, sample nor projection
exists. For several independent grounds it gives exact-count diagnostic
exit 2 with void prefix; this is not a chosen first cause. JSON key order is
UTF-8 bytes and permitted strings are preserved. The desk model verifies the
kind, cause and count, and stores abstract locus coordinates. It does NOT
emit, parse or compare actual canonical bytes, exact stderr diagnostics,
permitted UTF-8 bytes or offset/JSON-pointer reports.

## Paired and healthy cases
DESK-CASES.json is a normalized model-specific tree notation, not program
input JSON; keys such as 'route' and op 'analysis' are not actual interchange
spellings. DESK-RESULTS.json records predicted results only. P01–P15 and
P35–P36 are ordinary document/schedule refusals in this model (17 rows);
P37–P38 are B14 exclusions; P16–P34 are pre-entry ground pairs. Pairs differ
by one model field or one small ordinary structural change. Minimality is
local to that representation, not minimal serialized input bytes. Expected
outcomes were specified explicitly before the checker examined any cases.
No error pair is submitted to an installed reader.

21 U-controls are expected admitted in the desk model, not necessarily
predicted returned values or priced executions. In particular U01–03 give
ordinary observer success when the linked selection would fail; U04 confirms
a present zero grant is no pre-entry fault, not that zero work returns;
U09 zero choice count is fully covered with no branches and no else; U11
repeated primitive positions are one written child for admission; U12
preserves two normalizations; U16 represents a legal but never-reached
schedule without making a runtime claim. U19 repeats a variable name in
different heads and correctly resets repetition tracking.

## Two-ground precedence (not a global sorting of diagnoses)
| X | Model result | SOURCE / explanation |
|---|---|---|
| X01 | document | E3 75: document before missing grant |
| X02 | multi (3) | E3 102: visit zero, unknown occurrence, missing axes count separately, axes absence once |
| X03 | admitted | E3 102: ordinary ignores identity and visit after syntax |
| X04 | multi (2) | E3 104–106: repeated declaration suppresses count-dependent coverage; repeated branch remains a ground |
| X05 | multi (3) | E3 104: built-in redeclarations each and repeat after first independently |
| X06 | pre-entry | E3 108,112: one grant ground ends purchase before B14 |
| X07 | pre-entry | E3 106,108: a3a analysis row missing before B14 |
| X08 | multi (2) | E3 106: wrong head arity and duplicated variable independent |
| X09 | multi (2) | E3 104: one input and one reserved path are two path-ground contributions in E3 |
| X10 | document | E3 75: document failure first; first of two document diagnostics unspecified at semantic level |

SOURCE PI 68 specifies byte-first lexical rejection and pointers, not a
general total precedence of semantic document errors. CHOICE.md 40,84
discusses mixed-ground conventions and no priority; E3 108 selects the
exact-count route for this edition. CHOICE.md 80's separately purchased
content-defect identity counts nodes/predicates instead, not E3's paths.
No cross-edition precedence imported. E3 100 delegates all other profile
names; this model returns delegated-profile, never claims an E3
unknown-profile cause.
