# Every column of every table: who reads it, what compares it

Written from `a1.h`, `a1_runtime.c`, `a1_records.c`, `a1_analysis.h`, `a1_case.h` at `c6ef29ca` and from `checker.py`, and committed **before** HOLES.md and TOKENS.md of the author were opened. SOURCE unless marked. Line numbers are those of `checker.py`.

"Valid" is the runtime's test of the tables before a run (`valid`, `valid_tag`, `valid_analysis`, `valid_copies`). A text that fails it prints nothing.

## `nodes`, 20 columns

| # | Column | Read by | Compared by | Closed? |
|---|---|---|---|---|
| 0 | `occ` | valid (entry only); every record; the stop and the selection of an offer | row 0: the word `entry` (98). Others: rows grouped by it are exactly the source's sites, and the children agree by it (171, 176) | yes |
| 1 | `site` | records; valid_copies; binder of a let | is definition + `.` + occ (98) | yes |
| 2 | `literal` | valid; `check_roots` through `written`; the source of a literal | present only for LITERAL (116), equals the source (177) | yes |
| 3 | `op` | everything | closed list (95), one ENTRY (117), source (176) | yes |
| 4, 5 | `left`, `right` | valid: must be 0 | `0` (95) | yes |
| 6 | `parent` | valid; `landing`; pending lists of a record; `arm_source` | children to parent (103), parent to children (126), row 0 (98) | yes |
| 7 | `position` | the same | the same | yes |
| 8 | `definition` | valid; records; stop and selection; `first_cell_taken` | children (103), one root for each definition (125), source (164, 171) | yes |
| 9 | `callee` | valid; records; `first_cell_taken` | only for CALL (109, 110), source (178) | yes |
| 10 | `arity` | valid; every loop over arguments | number of children (102), operation (111) | yes |
| 11 | `binding` | LOCAL: the cell read. LET: the cell bound, and the body's release | 0 elsewhere (99). LOCAL: source (181, 186). LET: free, but every LOCAL of it and the release agree, and the run is simulated | yes for the path that runs |
| 12 | `dest` | the cell of every result; `cell_name` | row 0 (117); last parts (113); capacity (333); else free, and the run is simulated | yes for the path that runs |
| 13 | `args` | valid; every child | name of the table, its content (100 to 103), NULL exactly at arity 0 | yes |
| 14 | `formals` | records of a call and of a parameter read | name and number of the callee, content (109, 178) | yes |
| 15 | `binder_site` | records of a LOCAL; for another op only a plant | 0 elsewhere (99), source (181, 185) | yes |
| 16 | `choice` | CASE and ANALYSIS; valid_tag: 0 elsewhere | 0 elsewhere (99), source (188, 190) | yes |
| 17 | `alternative` | CASE: the tag. ANALYSIS: **the number of arms**, which chooses the path | 0 elsewhere, source (188), number of arms (115) | yes |
| 18 | `arms` | ANALYSIS only | name of the table; only for ANALYSIS (106) | yes |
| 19 | `heads` | rules only | `NULL` (95) | yes |

## The other tables

| Table | Column | Read by | Compared by | Closed? |
|---|---|---|---|---|
| `args_N` | child | valid, all | 102, 103, 176 | yes |
| `arms_N` | number | `a1_select`, valid_analysis | source (190) | yes |
| | cell | `a1_select`; `arm_source`; valid: 0 is refused if cell 0 is a parameter | LOCAL (186), release (body), at least the number of parameters (190), simulated | yes for the path that runs |
| | name | `binding` of a record | source (190) | yes |
| `formals_N` | name | records | source (178) | yes |
| `written` | node | catalogue, walk of the literal roots, `literals[]`, valid (count) | order and content (331) | yes |
| `declared` | name, count | `same_declarations`, as texts | names; the count as a decimal without leading zero (31), equal to the start | yes |
| `choices` | name, count | tags of a record, the context, valid_tag, the catalogue's search by order | the three built in, then the declared ones by code point, which is the order of the bytes (212) | yes |
| `spoiled` | name | catalogue | must be `{NULL}`, count 0 | yes, by refusing the rest |
| `first` | node | counters, literals, valid_copies | whole table from the source (329); without it every row must be its own first | yes |
| `loom_a1_tickets`, `visits`, `sets`, `positions`, `subjects` | size | capacity tests | `{0}`, the size in the head equals the image's (81 to 83), that one equals the calculation (346) | yes |
| `loom_a1_projection` | | result cell | `{0}` | yes |

## `program`, 31 columns

| # | Column | Read by | Compared by |
|---|---|---|---|
| 0 | `subject` | equal to the offer's | SHA-256 of the source record |
| 1 | `profile` | equal to the offer's; the offer's is printed | context |
| 2, 3 | `definition`, `binder` | reports, context, selection; record of the entry | rows and source |
| 4, 7, 8, 9 | pointers | all | fixed names |
| 5, 6 | `count`, `capacity` | loops; ticket table | rows; calculation |
| 10 to 13 | sets, positions and counts | call tables | fixed names, NULL exactly at 0; calculation |
| 14, 15 | `written` | above | above |
| 16, 17 | `choice_faults`, `edition` | everything | `0`, `3` |
| 18 to 21 | `declared`, `choices` | above | above |
| 22, 23 | `spoiled` | above | above |
| 24 | `report` | valid; reports | `{NULL,NULL}` |
| 25 | `first` | above | above |
| 26, 27 | subjects | `a1_enter` | fixed name, NULL exactly at 0; calculation |
| 28 | `screened` | ends the run without a record | `NULL`. A program that needs one is refused by the evaluator, so "admitted" covers it |
| 29, 30 | `ruled` | rules | `NULL`, `0` |

## What isn't a table

| Thing | Read by | Compared by |
|---|---|---|
| the five `#define`s | the shape of every struct; `A1_DEPTH`: the end at 64 frames; `A1_FILL`: the development build | closed list, all five or none (64, 65). **None** is an answer about the text after the build has put them in front |
| frame length `F` | the sweep after a stop; the stack | largest cell + 1 (334) |
| bodies | the run | token by token against the text that the checker writes itself |
| strings of `a1_empty`, `a1_full`, `a1_cell_name`, `a1_cell_full` | a fault's words. `a1_cell_full` is also **called in a right run** (`a1_records.c:150`), and 17 is added to its answer | beginning `full destination `, so 17 bytes are always there; never printed |

INFERENCE: no column is read by the runtime and left free, but `binding` of a let, `dest` and the cell of an arm on a path that doesn't run. There the yes stays right for this start.

Two things to try, since the table can't settle them: names of definitions and sites that contain a dot (the table `first` and the checker's own search go by the joined name), and how long a line may get that the runtime prepares but doesn't print.
