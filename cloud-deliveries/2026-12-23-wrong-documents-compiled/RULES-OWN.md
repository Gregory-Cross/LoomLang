# The rules of a start document, from the reader's own text

Written before the catalogue (branch `dot/0402-a-catalogue-of-wrong-documents`) was opened. Read for it, at commit f2d9b048: `reference/ocaml/src/json_in.ml` (J), `program.ml` (P), `driver.ml` (D), `reference/ocaml/PROGRAM-INPUT.md`, and `compiler/m2/editions/E1`, `E2`, `E3/EDITION.md`. SOURCE for each rule is the function named. The columns say what the evaluator does with a breach in each edition: R refuses with exit 2, r gives a pre-entry report (exit 0), - the rule does not exist there. Several faults of kind r in one document are again R.

The profiles are b2-pair, b3-pair, b13-pair, a1-add-pair (edition 1), a2-tuple-pair, a2-pair (edition 2), a3a-pair, a3b-pair (edition 3).

## T. The text (J `scan`, the same for every edition)

| Rule | Text | E1 | E2 | E3 |
|---|---|---|---|---|
| T01 | A string has no escape sequence, also in a member's name | R | R | R |
| T02 | No byte below 0x20 in a string | R | R | R |
| T03 | Strings are strict UTF-8: no lone or missing continuation, overlong form, surrogate, or scalar above 10FFFF | R | R | R |
| T04 | A string ends | R | R | R |
| T05 | A natural has no leading zero | R | R | R |
| T06 | No sign, fraction or exponent, and neither `true` nor `false`, nor any other word than `null` | R | R | R |
| T07 | No object has a member twice. This holds for every object: the top, context, descriptors, schedule, grant, pool, admissions, declarations, program, definitions, a definition, sites, a rule, statement | R | R | R |
| T08 | At most 64 open containers. An empty one counts | R | R | R |
| T09 | Commas, colons and brackets are complete, and no comma stands before a closing bracket | R | R | R |
| T10 | Only blanks follow the document, and there is one | R | R | R |
| T11 | Blanks are space, tab, LF and CR only. No byte order mark | R | R | R |

## S. Members and forms (P `decode`, `node`, `pattern`, `definition`, `pool_entry`)

| Rule | Text | E1 | E2 | E3 |
|---|---|---|---|---|
| S01 | The top is an object with the ten members batch, start, context, pool, admissions, offered, grant, declarations, program, selection. Each is there | R | R | R |
| S02 | No other member than those, the modes, result_maps, fixture_key, builtin_pool, reading and statement | R | R | R |
| S03 | batch and start are strings | R | R | R |
| S04 | context has exactly its eight members, strings but for descriptors and schedule | R | R | R |
| S05 | descriptors has exactly canonical, hash and profile, all strings | R | R | R |
| S06 | canonical is K0 and hash is H0 | - | - | R |
| S07 | admission_mode, rule_mode, guard_mode: only their one value. Edition 1's profiles, 2 and 3 have none of them | R | R | R |
| S08 | result_maps and (without a reading) fixture_key belong to guard_mode | R | R | R |
| S09 | builtin_pool: needed in 3, a list of strings. In 1 it makes another start of it, whose form is that of B8. 2 refuses it | r/R | R | R |
| S10 | reading is metered, A or B, a string | R | R | R |
| S11 | statement only and always with a reading: null, or an object of text (string), accept and reject (two different naturals), no other member | R | R | R |
| S12 | fixture_key is there with a reading, a string | R | R | R |
| S13 | schedule is a string or, in 3 and with a reading, an object of exactly selection, after, cause | R | R | R |
| S14 | A scheduled selection is a triple of two strings and a natural. cause is a string | R | R | R |
| S15 | after is before-quote (1), or before-quote, hold or commit (3) | R | - | R |
| S16 | grant is an object with no other member than W and C, naturals | R | R | R |
| S17 | selection is a triple of two strings and a natural, for both observers | R | R | R |
| S18 | offered is a list of strings | R | R | R |
| S19 | admissions is an object of strings | R | R | R |
| S20 | declarations is an object of naturals, or a list of pairs of a string and a natural | R | R | R |
| S21 | program has exactly entry (a string) and definitions (an object) | R | R | R |
| S22 | A definition has parameters, sites, and root or rules, and no other member. conditions and result_check belong to guard_mode | R | R | R |
| S23 | parameters is a list of strings, sites an object, root a string, rules a list | R | R | R |
| S24 | A rule has exactly patterns (a list) and body (a string) | R | R | R |
| S25 | A pattern is ["var", string] or ["con", string, natural, list] | R | R | R |
| S26 | A site is a list, not empty, that starts with a known form. Known everywhere: local, literal, call, let, tuple, case, case_of. With a reading also prim (add, sub) and for. In 2 also add, sub, get, length. In 3 also prim (add, sub, compare), get, length | R | R | R |
| S27 | Each form has its number of parts, and each part its kind | R | R | R |
| S28 | A pool entry is a natural, ["tuple", list of strings] or ["case", string, natural, natural, string], in 3 also ["natural", width, digits] | R | R | R |
| S29 | In ["natural", width, digits] the digits are 0 and 1, at least one, as many as the width says, and the last is 1 unless the text is 0 | - | - | R |

## G. What must fit together (P `structure`, `check_tuple_input`, `check_call_scope`, `evaluate`)

| Rule | Text | E1 | E2 | E3 |
|---|---|---|---|---|
| G01 | The observer is ordinary or linked-exact | R | R | R |
| G02 | fixture_key is batch, slash, start, @, and at least one more byte | R | - | - |
| G03 | The purchase key fits the document (the first argument; the offer has no such place) | R | R | R |
| G04 | export is b | R | R | R |
| G05 | scope is serial-root | R | R | R |
| G06 | A schedule that is a string is no-external-interruption | R | R | R |
| G07 | b13-pair and a1-add-pair need a reading. No other profile of an edition has sums | R | - | - |
| G08 | With a reading every definition has one parameter, called or not | R | - | - |
| G09 | With a reading there are only local, literal, call, let, add, sub and for | R | - | - |
| G10 | metered with a program without `for`, A and B with one | R | - | - |
| G11 | The visit of a scheduled stop is not 0 | R | - | R |
| G12 | A scheduled stop names an existing site with a price in this profile, or the entry of the entry definition | R | - | R |
| G13 | Every pool reference in the pool has its entry | R* | R | R |
| G14 | No pool entry holds itself | R* | R | R |
| G15 | No two pool entries hold one value. In 3 also a numeral and a binary natural | R | R | R |
| G16 | The pool has naturals only (1), no case (2) | R | R | - |
| G17 | Every handle in admissions names an entry, offered or not | R | R | R |
| G18 | Exactly one handle is offered | R | R | R |
| G19 | Every label in builtin_pool has an entry | - | - | R |
| G20 | declarations: in 1 no name twice and none that is built in, in 2 the empty object only (no list) | R | R | r |
| G21 | A declared name has none of the marks . ( ) , and the two angle brackets | R | - | R |
| G22 | There is a definition, and entry names one | R | R | R |
| G23 | The entry has a root, no rules, and one parameter | R | R | R |
| G24 | A definition's name is not empty and has no dot | R | R | R |
| G25 | So is a parameter's. It is not entry, not the name of a site there, and is there once | R | R | R |
| G26 | So is a site's, and it is not entry | R | R | R |
| G27 | Every child site exists | R | R | R |
| G28 | A site has one parent, so no sharing and no cycle. In 3 the two operands of one prim may be one site | R | R | R |
| G29 | Every site is reached from the root or a rule's body, in every definition | R | R | R |
| G30 | A local names exactly one binder that is in scope: a parameter, a let in its body only, the variable of an arm in that arm only, a rule's variable in its body only | R | R | R |
| G31 | A rule's body sees no parameter | - | - | R |
| G32 | A literal names an entry, also where nothing calls it | R | R | R |
| G33 | A call names a definition and has as many arguments as that has parameters | R | R | R |
| G34 | No call without arguments (every profile with a price for calls) | R | R | R |
| G35 | case_of needs admission_mode, rules need rule_mode | R | R | - |
| G36 | A pattern's variable has a name that is not empty and has no dot | - | - | R |
| G37 | A constructor pattern has at most one pattern below it | - | - | R |
| G38 | The walk of the roots has three limits of 100,000 | - | - | R |
| G39 | No analysis is an operand of a live primitive, directly or at the end of lets | - | - | R |

`R*`: in edition 1 a compound entry is refused anyway (G16).

## F. Faults that have a report (P `grounds`). One alone gives the report, two or more are refused with their number

| Rule | Text | E1 | E2 | E3 |
|---|---|---|---|---|
| F01 | W and C are both there | r | r | r |
| F02 | The offered handle is in admissions | r | r | r |
| F03 | The profile is known | r | - | - |
| F04 | With linked-exact the selected visit is not 0 | r | r | r |
| F05 | With linked-exact the selected site exists | r | r | r |
| F06 | With linked-exact it is no let, no analysis and no entry of another definition | r | r | r |
| F07 | Each written operation has a price in the profile | r | r | r |
| F08 | A constructor names a declared choice, and its number is below the count | r | r | r |
| F09 | An analysis names a declared choice; its numbers are below the count, not repeated, and cover the choice if there is no else | - | - | r |
| F10 | rules is not empty, a head has as many patterns as there are parameters and no variable twice, and its constructors fit the declarations | - | - | r |
| F11 | Declarations repeat no name and no built-in name | - | - | r |
| F12 | Each case that a root reaches fits the declarations, and its number is below its own count | - | - | r |
| F13 | Two or more of these: refused | R | R | R |

## Limits that are the compiler's own, found by reading

INFERENCE until a run shows them. Right documents that the evaluator runs and a compiled program can't have:

- L1. Editions 1 and 2: names outside `[A-Za-z_][A-Za-z_0-9-]*` for definitions, parameters, sites and labels of literals (OPEN-ITEM.md, Names).
- L2. Edition 1: a definition without parameters that nothing calls (OPEN-ITEM.md, No parameter).
- L3. Editions 1 and 2: canonical and hash other than K0 and H0. The reference keeps S06 for edition 3 only. The image wants it in all. The gate of edition 2 does not ask.
- L4. Edition 1: declarations with a name in them.
- L5. Edition 1: a tuple, a case or an unpriced prim, for which the evaluator has the report F07.
- L6. Edition 3: a definition by rules whose rules may all fail; a case number of 2^64 or more; more than 100,000 copies of shared operands.
- L7. More than 64 live frames.
- L8. Readings A and B, `for`, and the profiles b4-pair, b8-pair and b11-pair with their modes.
