# Which station holds which rule

SOURCE, counted by `tools/held.py` from `standing/document_rules.json`: main f2d9b048 with F1, F2 and `patches/E1-rest.patch`. Only documents that the evaluator refuses for both observers. The last column is main without the patches.

- **Writer**: refused by `a1_emit.prepare` or by `a1_bundle.bundle` (the two numbers in brackets). A Python error counts as refused here, and stands apart in REPORT.md.
- **Gate**: its reader, resolver or judge asked alone. Edition 1 has none.
- **Image**: an offer written by hand, past writer and gate, sent to the image of the right start: refused / could show the fault. `-`: the fault is in the program, which no offer has.
- **Alone**: the only station that holds the rule. **No** would be a rule that nobody holds.

| Rule | Text | Edition | Documents | Writer (prepare, bundle) | Gate | Image | Alone | Gaps on main |
|---|---|---|---|---|---|---|---|---|
| F01 | W and C are both there | 1 | 5 | 0 (0, 0) | - | 5/5 | image |  |
| F01 | W and C are both there | 2 | 3 | 0 (0, 0) | 3 | 3/3 |  |  |
| F01 | W and C are both there | 3 | 3 | 0 (0, 0) | 3 | 3/3 |  |  |
| F02 | The offered handle is in admissions | 1 | 3 | 0 (0, 0) | - | 3/3 | image |  |
| F02 | The offered handle is in admissions | 2 | 3 | 0 (0, 0) | 3 | 3/3 |  |  |
| F02 | The offered handle is in admissions | 3 | 3 | 0 (0, 0) | 3 | 3/3 |  |  |
| F03 | The profile is known | 1 | 4 | 0 (0, 0) | - | - | no one of them alone |  |
| F08 | A constructor names a declared choice, and its number is below the count | 3 | 4 | 0 (0, 0) | 4 | - | gate |  |
| F11 | Declarations repeat no name and no built-in name | 3 | 2 | 0 (0, 0) | 2 | - | gate |  |
| F12 | Each case that a root reaches fits the declarations, and its number is below its own count | 3 | 8 | 0 (0, 0) | 8 | 8/8 |  |  |
| F13 | Two or more of these | 1 | 6 | 0 (0, 0) | - | 6/6 | image |  |
| F13 | Two or more of these | 2 | 6 | 0 (0, 0) | 6 | 3/3 | gate |  |
| F13 | Two or more of these | 3 | 4 | 0 (0, 0) | 4 | 4/4 |  |  |
| G02 | fixture_key is batch, slash, start, @, and at least one more byte | 1 | 45 | 0 (0, 0) | - | 45/45 | image |  |
| G04 | export is b | 1 | 27 | 0 (0, 0) | - | 27/27 | image |  |
| G04 | export is b | 2 | 12 | 12 (12, 12) | 12 | 12/12 |  |  |
| G04 | export is b | 3 | 16 | 16 (16, 16) | 16 | 16/16 |  |  |
| G05 | scope is serial-root | 1 | 27 | 0 (0, 0) | - | 27/27 | image |  |
| G05 | scope is serial-root | 2 | 12 | 12 (12, 12) | 12 | 12/12 |  |  |
| G05 | scope is serial-root | 3 | 16 | 16 (16, 16) | 16 | 16/16 |  |  |
| G06 | A schedule that is a string is no-external-interruption | 1 | 21 | 0 (0, 0) | - | 21/21 | image |  |
| G06 | A schedule that is a string is no-external-interruption | 2 | 9 | 9 (9, 9) | 9 | 9/9 |  |  |
| G06 | A schedule that is a string is no-external-interruption | 3 | 12 | 12 (12, 12) | 12 | 12/12 |  |  |
| G07 | b13-pair and a1-add-pair need a reading | 1 | 11 | 7 (0, 7) | - | 7/7 | no one of them alone |  |
| G08 | With a reading every definition has one parameter, called or not | 1 | 28 | 28 (0, 28) | - | - | writer | 3 |
| G10 | metered with a program without `for`, A and B with one | 1 | 11 | 11 (0, 11) | - | 11/11 |  |  |
| G11 | The visit of a scheduled stop is not 0 | 1 | 1 | 0 (0, 0) | - | 1/1 | image |  |
| G11 | The visit of a scheduled stop is not 0 | 3 | 1 | 0 (0, 0) | 1 | 1/1 |  |  |
| G12 | A scheduled stop names an existing site with a price in this profile, or the entry of the  | 1 | 6 | 0 (0, 0) | - | 6/6 | image |  |
| G12 | A scheduled stop names an existing site with a price in this profile, or the entry of the  | 3 | 6 | 0 (0, 0) | 6 | 6/6 |  |  |
| G13 | Every pool reference in the pool has its entry | 1 | 12 | 12 (12, 0) | - | 12/12 |  |  |
| G13 | Every pool reference in the pool has its entry | 2 | 6 | 0 (0, 0) | 6 | 6/6 |  |  |
| G13 | Every pool reference in the pool has its entry | 3 | 12 | 0 (0, 0) | 12 | 12/12 |  |  |
| G14 | No pool entry holds itself | 1 | 18 | 18 (18, 0) | - | 18/18 |  |  |
| G14 | No pool entry holds itself | 2 | 9 | 0 (0, 0) | 9 | 9/9 |  |  |
| G14 | No pool entry holds itself | 3 | 16 | 0 (0, 0) | 16 | 16/16 |  |  |
| G15 | No two pool entries hold one value | 1 | 24 | 24 (24, 0) | - | 24/24 |  |  |
| G15 | No two pool entries hold one value | 2 | 18 | 0 (0, 0) | 18 | 18/18 |  |  |
| G15 | No two pool entries hold one value | 3 | 40 | 0 (0, 0) | 40 | 40/40 |  |  |
| G16 | The pool has naturals only (1), no case (2) | 1 | 18 | 18 (18, 0) | - | 18/18 |  |  |
| G16 | The pool has naturals only (1), no case (2) | 2 | 3 | 3 (3, 3) | 3 | 3/3 |  |  |
| G17 | Every handle in admissions names an entry, offered or not | 1 | 36 | 0 (0, 0) | - | 36/36 | image |  |
| G17 | Every handle in admissions names an entry, offered or not | 2 | 18 | 0 (0, 0) | 18 | 18/18 |  |  |
| G17 | Every handle in admissions names an entry, offered or not | 3 | 24 | 0 (0, 0) | 24 | 24/24 |  |  |
| G18 | Exactly one handle is offered | 1 | 24 | 0 (0, 0) | - | 24/24 | image |  |
| G18 | Exactly one handle is offered | 2 | 12 | 12 (12, 12) | 12 | 12/12 |  |  |
| G18 | Exactly one handle is offered | 3 | 16 | 16 (16, 16) | 16 | 16/16 |  |  |
| G19 | Every label in builtin_pool has an entry | 3 | 4 | 0 (0, 0) | 4 | 4/4 |  |  |
| G20 | declarations | 1 | 18 | 18 (18, 0) | - | 18/18 |  |  |
| G20 | declarations | 2 | 15 | 15 (15, 15) | 15 | 15/15 |  |  |
| G21 | A declared name has none of the marks  | 1 | 72 | 72 (72, 0) | - | 72/72 |  |  |
| G21 | A declared name has none of the marks  | 2 | 36 | 36 (36, 36) | 36 | 36/36 |  |  |
| G21 | A declared name has none of the marks  | 3 | 48 | 48 (48, 48) | 48 | 48/48 |  |  |
| G22 | There is a definition, and entry names one | 1 | 33 | 33 (0, 33) | - | - | writer |  |
| G22 | There is a definition, and entry names one | 2 | 12 | 12 (12, 12) | 12 | - |  |  |
| G22 | There is a definition, and entry names one | 3 | 16 | 16 (16, 16) | 16 | - |  |  |
| G23 | The entry has a root, no rules, and one parameter | 1 | 24 | 24 (0, 24) | - | - | writer |  |
| G23 | The entry has a root, no rules, and one parameter | 2 | 9 | 9 (3, 9) | 9 | - |  |  |
| G23 | The entry has a root, no rules, and one parameter | 3 | 14 | 14 (4, 14) | 14 | - |  |  |
| G24 | A definition's name is not empty and has no dot | 1 | 30 | 30 (0, 30) | - | - | writer |  |
| G24 | A definition's name is not empty and has no dot | 2 | 12 | 12 (0, 12) | 12 | - |  |  |
| G24 | A definition's name is not empty and has no dot | 3 | 16 | 16 (0, 16) | 16 | - |  |  |
| G25 | So is a parameter's | 1 | 58 | 58 (0, 58) | - | - | writer |  |
| G25 | So is a parameter's | 2 | 27 | 27 (2, 27) | 27 | - |  |  |
| G25 | So is a parameter's | 3 | 36 | 36 (2, 36) | 36 | - |  |  |
| G26 | So is a site's, and it is not entry | 1 | 39 | 39 (0, 39) | - | - | writer |  |
| G26 | So is a site's, and it is not entry | 2 | 15 | 15 (0, 15) | 15 | - |  |  |
| G26 | So is a site's, and it is not entry | 3 | 20 | 20 (0, 20) | 20 | - |  |  |
| G27 | Every child site exists | 1 | 27 | 27 (0, 27) | - | - | writer |  |
| G27 | Every child site exists | 2 | 12 | 12 (12, 12) | 12 | - |  |  |
| G27 | Every child site exists | 3 | 17 | 17 (17, 17) | 17 | - |  |  |
| G28 | A site has one parent, so no sharing and no cycle | 1 | 31 | 31 (0, 31) | - | - | writer |  |
| G28 | A site has one parent, so no sharing and no cycle | 2 | 15 | 15 (15, 15) | 15 | - |  |  |
| G28 | A site has one parent, so no sharing and no cycle | 3 | 37 | 37 (37, 37) | 37 | - |  |  |
| G29 | Every site is reached from the root or a rule's body, in every definition | 1 | 18 | 18 (0, 18) | - | - | writer |  |
| G29 | Every site is reached from the root or a rule's body, in every definition | 2 | 6 | 6 (6, 6) | 6 | - |  |  |
| G29 | Every site is reached from the root or a rule's body, in every definition | 3 | 8 | 8 (8, 8) | 8 | - |  |  |
| G30 | A local names exactly one binder that is in scope | 1 | 70 | 70 (0, 70) | - | - | writer |  |
| G30 | A local names exactly one binder that is in scope | 2 | 30 | 30 (30, 30) | 30 | - |  |  |
| G30 | A local names exactly one binder that is in scope | 3 | 44 | 44 (44, 44) | 44 | - |  |  |
| G31 | A rule's body sees no parameter | 3 | 1 | 1 (1, 1) | 1 | - |  |  |
| G32 | A literal names an entry, also where nothing calls it | 1 | 39 | 39 (39, 24) | - | - | writer |  |
| G32 | A literal names an entry, also where nothing calls it | 2 | 18 | 18 (18, 18) | 18 | - |  |  |
| G32 | A literal names an entry, also where nothing calls it | 3 | 24 | 24 (24, 24) | 24 | - |  |  |
| G33 | A call names a definition and has as many arguments as that has parameters | 1 | 20 | 20 (0, 20) | - | - | writer |  |
| G33 | A call names a definition and has as many arguments as that has parameters | 2 | 12 | 12 (12, 12) | 12 | - |  |  |
| G33 | A call names a definition and has as many arguments as that has parameters | 3 | 16 | 16 (16, 16) | 16 | - |  |  |
| G34 | No call without arguments (every profile with a price for calls) | 1 | 10 | 10 (0, 10) | - | - | writer |  |
| G34 | No call without arguments (every profile with a price for calls) | 2 | 6 | 6 (6, 6) | 6 | - |  |  |
| G34 | No call without arguments (every profile with a price for calls) | 3 | 8 | 8 (8, 8) | 8 | - |  |  |
| G35 | case_of needs admission_mode, rules need rule_mode | 1 | 6 | 6 (0, 6) | - | - | writer |  |
| G35 | case_of needs admission_mode, rules need rule_mode | 2 | 3 | 3 (3, 3) | 3 | - |  |  |
| G36 | A pattern's variable has a name that is not empty and has no dot | 3 | 2 | 2 (2, 2) | 2 | - |  |  |
| G37 | A constructor pattern has at most one pattern below it | 3 | 1 | 1 (1, 1) | 1 | - |  |  |
| G38 | The walk of the roots has three limits of 100,000 | 3 | 3 | 0 (0, 0) | 3 | 3/3 |  |  |
| S01 | The top is an object with the ten members batch, start, context, pool, admissions, offered | 1 | 225 | 189 (189, 90) | - | 180/180 | no one of them alone |  |
| S01 | The top is an object with the ten members batch, start, context, pool, admissions, offered | 2 | 75 | 75 (75, 75) | 75 | 60/60 |  |  |
| S01 | The top is an object with the ten members batch, start, context, pool, admissions, offered | 3 | 100 | 100 (100, 100) | 100 | 80/80 |  |  |
| S02 | No other member than those, the modes, result_maps, fixture_key, builtin_pool, reading and | 1 | 54 | 27 (27, 0) | - | 54/54 | image |  |
| S02 | No other member than those, the modes, result_maps, fixture_key, builtin_pool, reading and | 2 | 18 | 18 (18, 18) | 18 | 18/18 |  |  |
| S02 | No other member than those, the modes, result_maps, fixture_key, builtin_pool, reading and | 3 | 24 | 24 (24, 24) | 24 | 24/24 |  |  |
| S03 | batch and start are strings | 1 | 108 | 108 (108, 0) | - | 108/108 |  |  |
| S03 | batch and start are strings | 2 | 36 | 36 (36, 0) | 36 | 36/36 |  |  |
| S03 | batch and start are strings | 3 | 48 | 48 (48, 0) | 48 | 48/48 |  |  |
| S04 | context has exactly its eight members, strings but for descriptors and schedule | 1 | 549 | 72 (72, 72) | - | 549/549 | image |  |
| S04 | context has exactly its eight members, strings but for descriptors and schedule | 2 | 183 | 132 (132, 132) | 183 | 183/183 |  |  |
| S04 | context has exactly its eight members, strings but for descriptors and schedule | 3 | 244 | 176 (176, 176) | 244 | 244/244 |  |  |
| S05 | descriptors has exactly canonical, hash and profile, all strings | 1 | 270 | 99 (99, 99) | - | 270/270 | image |  |
| S05 | descriptors has exactly canonical, hash and profile, all strings | 2 | 90 | 66 (66, 66) | 90 | 90/90 |  |  |
| S05 | descriptors has exactly canonical, hash and profile, all strings | 3 | 120 | 88 (88, 88) | 120 | 120/120 |  |  |
| S06 | canonical is K0 and hash is H0 | 3 | 32 | 0 (0, 0) | 32 | 32/32 |  |  |
| S07 | admission_mode, rule_mode, guard_mode | 1 | 99 | 0 (0, 0) | - | 99/99 | image |  |
| S07 | admission_mode, rule_mode, guard_mode | 2 | 30 | 30 (30, 30) | 30 | 30/30 |  |  |
| S07 | admission_mode, rule_mode, guard_mode | 3 | 40 | 40 (40, 40) | 40 | 40/40 |  |  |
| S08 | result_maps and (without a reading) fixture_key belong to guard_mode | 1 | 21 | 4 (4, 0) | - | 21/21 | image |  |
| S08 | result_maps and (without a reading) fixture_key belong to guard_mode | 2 | 12 | 12 (12, 12) | 12 | 12/12 |  |  |
| S08 | result_maps and (without a reading) fixture_key belong to guard_mode | 3 | 16 | 16 (16, 16) | 16 | 16/16 |  |  |
| S09 | builtin_pool | 1 | 36 | 0 (0, 0) | - | 36/36 | image |  |
| S09 | builtin_pool | 2 | 12 | 12 (12, 12) | 12 | 12/12 |  |  |
| S09 | builtin_pool | 3 | 60 | 60 (60, 60) | 60 | 60/60 |  |  |
| S10 | reading is metered, A or B, a string | 1 | 59 | 58 (39, 53) | - | 59/59 | image |  |
| S10 | reading is metered, A or B, a string | 2 | 3 | 3 (3, 3) | 3 | 3/3 |  |  |
| S10 | reading is metered, A or B, a string | 3 | 4 | 4 (4, 4) | 4 | 4/4 |  |  |
| S11 | statement only and always with a reading | 1 | 148 | 0 (0, 0) | - | 148/148 | image |  |
| S11 | statement only and always with a reading | 2 | 9 | 9 (9, 9) | 9 | 9/9 |  |  |
| S11 | statement only and always with a reading | 3 | 12 | 12 (12, 12) | 12 | 12/12 |  |  |
| S12 | fixture_key is there with a reading, a string | 1 | 43 | 35 (35, 0) | - | 43/43 | image |  |
| S12 | fixture_key is there with a reading, a string | 2 | 3 | 3 (3, 3) | 3 | 3/3 |  |  |
| S12 | fixture_key is there with a reading, a string | 3 | 4 | 4 (4, 4) | 4 | 4/4 |  |  |
| S13 | schedule is a string or, in 3 and with a reading, an object of exactly selection, after, c | 1 | 69 | 0 (0, 0) | - | 69/69 | image |  |
| S13 | schedule is a string or, in 3 and with a reading, an object of exactly selection, after, c | 2 | 18 | 18 (18, 18) | 18 | 18/18 |  |  |
| S13 | schedule is a string or, in 3 and with a reading, an object of exactly selection, after, c | 3 | 42 | 18 (18, 18) | 42 | 42/42 |  |  |
| S14 | A scheduled selection is a triple of two strings and a natural | 1 | 4 | 0 (0, 0) | - | 4/4 | image |  |
| S14 | A scheduled selection is a triple of two strings and a natural | 3 | 4 | 0 (0, 0) | 4 | 4/4 |  |  |
| S15 | after is before-quote (1), or before-quote, hold or commit (3) | 1 | 6 | 0 (0, 0) | - | 6/6 | image |  |
| S15 | after is before-quote (1), or before-quote, hold or commit (3) | 3 | 4 | 0 (0, 0) | 4 | 4/4 |  |  |
| S16 | grant is an object with no other member than W and C, naturals | 1 | 225 | 9 (9, 9) | - | 225/225 | image |  |
| S16 | grant is an object with no other member than W and C, naturals | 2 | 75 | 3 (3, 3) | 75 | 75/75 |  |  |
| S16 | grant is an object with no other member than W and C, naturals | 3 | 100 | 4 (4, 4) | 100 | 100/100 |  |  |
| S17 | selection is a triple of two strings and a natural, for both observers | 1 | 150 | 0 (0, 0) | - | 150/150 | image |  |
| S17 | selection is a triple of two strings and a natural, for both observers | 2 | 51 | 0 (0, 0) | 51 | 51/51 |  |  |
| S17 | selection is a triple of two strings and a natural, for both observers | 3 | 68 | 0 (0, 0) | 68 | 68/68 |  |  |
| S18 | offered is a list of strings | 1 | 99 | 0 (0, 0) | - | 99/99 | image |  |
| S18 | offered is a list of strings | 2 | 33 | 21 (21, 21) | 33 | 33/33 |  |  |
| S18 | offered is a list of strings | 3 | 44 | 28 (28, 28) | 44 | 44/44 |  |  |
| S19 | admissions is an object of strings | 1 | 162 | 0 (0, 0) | - | 162/162 | image |  |
| S19 | admissions is an object of strings | 2 | 54 | 39 (39, 39) | 54 | 54/54 |  |  |
| S19 | admissions is an object of strings | 3 | 72 | 52 (52, 52) | 72 | 72/72 |  |  |
| S20 | declarations is an object of naturals, or a list of pairs of a string and a natural | 1 | 72 | 72 (72, 0) | - | 72/72 |  |  |
| S20 | declarations is an object of naturals, or a list of pairs of a string and a natural | 2 | 27 | 27 (27, 27) | 27 | 27/27 |  |  |
| S20 | declarations is an object of naturals, or a list of pairs of a string and a natural | 3 | 82 | 82 (82, 82) | 82 | 82/82 |  |  |
| S21 | program has exactly entry (a string) and definitions (an object) | 1 | 189 | 189 (99, 189) | - | - | writer | 27 |
| S21 | program has exactly entry (a string) and definitions (an object) | 2 | 63 | 63 (54, 63) | 63 | - |  |  |
| S21 | program has exactly entry (a string) and definitions (an object) | 3 | 84 | 84 (72, 84) | 84 | - |  |  |
| S22 | A definition has parameters, sites, and root or rules, and no other member | 1 | 120 | 120 (20, 120) | - | - | writer | 60 |
| S22 | A definition has parameters, sites, and root or rules, and no other member | 2 | 54 | 54 (27, 54) | 54 | - |  |  |
| S22 | A definition has parameters, sites, and root or rules, and no other member | 3 | 73 | 73 (37, 73) | 73 | - |  |  |
| S23 | parameters is a list of strings, sites an object, root a string, rules a list | 1 | 502 | 502 (200, 502) | - | - | writer | 3 |
| S23 | parameters is a list of strings, sites an object, root a string, rules a list | 2 | 231 | 231 (213, 231) | 231 | - |  |  |
| S23 | parameters is a list of strings, sites an object, root a string, rules a list | 3 | 314 | 314 (289, 314) | 314 | - |  |  |
| S24 | A rule has exactly patterns (a list) and body (a string) | 3 | 75 | 75 (64, 75) | 75 | - |  |  |
| S25 | A pattern is ["var", string] or ["con", string, natural, list] | 3 | 14 | 14 (14, 14) | 14 | - |  |  |
| S26 | A site is a list, not empty, that starts with a known form | 1 | 251 | 247 (36, 247) | - | - | no one of them alone |  |
| S26 | A site is a list, not empty, that starts with a known form | 2 | 70 | 69 (66, 69) | 70 | - | gate |  |
| S26 | A site is a list, not empty, that starts with a known form | 3 | 93 | 92 (88, 92) | 93 | - | gate |  |
| S27 | Each form has its number of parts, and each part its kind | 1 | 1673 | 1673 (146, 1673) | - | - | writer |  |
| S27 | Each form has its number of parts, and each part its kind | 2 | 703 | 703 (645, 703) | 703 | - |  |  |
| S27 | Each form has its number of parts, and each part its kind | 3 | 1156 | 1156 (1056, 1156) | 1156 | - |  |  |
| S28 | A pool entry is a natural, ["tuple", list of strings] or ["case", string, natural, natural | 1 | 306 | 306 (306, 18) | - | 306/306 |  |  |
| S28 | A pool entry is a natural, ["tuple", list of strings] or ["case", string, natural, natural | 2 | 144 | 144 (144, 144) | 144 | 144/144 |  |  |
| S28 | A pool entry is a natural, ["tuple", list of strings] or ["case", string, natural, natural | 3 | 276 | 239 (239, 239) | 276 | 276/276 |  |  |
| S29 | In ["natural", width, digits] the digits are 0 and 1, at least one, as many as the width s | 3 | 28 | 20 (20, 20) | 28 | 28/28 |  |  |
| T01 | A string has no escape sequence, also in a member's name | 1 | 153 | 153 (153, 153) | - | 99/99 | writer | 81 |
| T01 | A string has no escape sequence, also in a member's name | 2 | 51 | 51 (51, 51) | 51 | 33/33 |  |  |
| T01 | A string has no escape sequence, also in a member's name | 3 | 68 | 68 (68, 68) | 68 | 44/44 |  |  |
| T02 | No byte below 0x20 in a string | 1 | 108 | 108 (108, 108) | - | 72/72 | writer |  |
| T02 | No byte below 0x20 in a string | 2 | 36 | 36 (36, 36) | 36 | 24/24 |  |  |
| T02 | No byte below 0x20 in a string | 3 | 48 | 48 (48, 48) | 48 | 32/32 |  |  |
| T03 | Strings are strict UTF-8 | 1 | 189 | 189 (189, 189) | - | 126/126 | writer |  |
| T03 | Strings are strict UTF-8 | 2 | 63 | 63 (63, 63) | 63 | 42/42 |  |  |
| T03 | Strings are strict UTF-8 | 3 | 84 | 84 (84, 84) | 84 | 56/56 |  |  |
| T04 | A string ends | 1 | 9 | 9 (9, 9) | - | 9/9 |  |  |
| T04 | A string ends | 2 | 3 | 3 (3, 3) | 3 | 3/3 |  |  |
| T04 | A string ends | 3 | 4 | 4 (4, 4) | 4 | 4/4 |  |  |
| T05 | A natural has no leading zero | 1 | 36 | 36 (36, 36) | - | 36/36 |  |  |
| T05 | A natural has no leading zero | 2 | 9 | 9 (9, 9) | 9 | 9/9 |  |  |
| T05 | A natural has no leading zero | 3 | 34 | 34 (34, 34) | 34 | 29/29 |  |  |
| T06 | No sign, fraction or exponent, and neither `true` nor `false`, nor any other word than `nu | 1 | 365 | 311 (311, 293) | - | 365/365 | image |  |
| T06 | No sign, fraction or exponent, and neither `true` nor `false`, nor any other word than `nu | 2 | 93 | 81 (81, 81) | 93 | 93/93 |  |  |
| T06 | No sign, fraction or exponent, and neither `true` nor `false`, nor any other word than `nu | 3 | 343 | 321 (321, 321) | 343 | 294/294 | gate |  |
| T07 | No object has a member twice | 1 | 153 | 153 (153, 153) | - | 95/95 | writer |  |
| T07 | No object has a member twice | 2 | 54 | 54 (54, 54) | 54 | 30/30 |  |  |
| T07 | No object has a member twice | 3 | 76 | 76 (76, 76) | 76 | 42/42 |  |  |
| T08 | At most 64 open containers | 1 | 27 | 18 (9, 9) | - | 18/18 | no one of them alone |  |
| T08 | At most 64 open containers | 2 | 9 | 6 (6, 6) | 9 | 6/6 | gate |  |
| T08 | At most 64 open containers | 3 | 13 | 13 (13, 13) | 13 | 8/8 |  |  |
| T09 | Commas, colons and brackets are complete, and no comma stands before a closing bracket | 1 | 45 | 45 (45, 45) | - | 36/36 | writer |  |
| T09 | Commas, colons and brackets are complete, and no comma stands before a closing bracket | 2 | 15 | 15 (15, 15) | 15 | 12/12 |  |  |
| T09 | Commas, colons and brackets are complete, and no comma stands before a closing bracket | 3 | 20 | 20 (20, 20) | 20 | 16/16 |  |  |
| T10 | Only blanks follow the document, and there is one | 1 | 63 | 63 (63, 63) | - | 45/45 | writer |  |
| T10 | Only blanks follow the document, and there is one | 2 | 21 | 21 (21, 21) | 21 | 15/15 |  |  |
| T10 | Only blanks follow the document, and there is one | 3 | 28 | 28 (28, 28) | 28 | 20/20 |  |  |
| T11 | Blanks are space, tab, LF and CR only | 1 | 45 | 45 (45, 45) | - | 45/45 |  |  |
| T11 | Blanks are space, tab, LF and CR only | 2 | 15 | 15 (15, 15) | 15 | 15/15 |  |  |
| T11 | Blanks are space, tab, LF and CR only | 3 | 20 | 20 (20, 20) | 20 | 20/20 |  |  |
