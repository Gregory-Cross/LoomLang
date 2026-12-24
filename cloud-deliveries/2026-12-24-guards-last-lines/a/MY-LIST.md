# A.1 My list of the words that the runtime reads

SOURCE unless marked, from `runtime/*.c`, `runtime/*.h`, `calls.py`, `a1_emit.py` of edition 4's tree. Made before I opened `late-words.patch` or `FIELDS.md`. **Not blind:** I had read that delivery's REPORT.md, which names twelve words.

"Reread today" means: `print_check`, `print_roots`, `print_first` or the check of a body compares the printed text. "Runtime" means: `valid` or the comparison with the offer refuses.

## Columns of `image`

| Column | Read by | Reread today | A wrong word gives |
|---|---|---|---|
| subject, profile | comparison with the offer | runtime | refusal |
| definition (entry's name) | `entry` and `claim` of the records, `first_cell_taken` | no | **wrong record** |
| binder (entry's parameter) | `binder` of the records | no | **wrong record** |
| nodes, count | everything | rows yes, the count only by `valid` | lower count: refused by tree and `written`; higher: read past the table |
| capacity (tickets) | table search | no | lower: a fault, no record; higher than the array: memory |
| tickets, visits, projection, sets, positions | storage | no | memory, or no link |
| set_count, position_count | storage | no | as capacity |
| written, written_count | roots of the literals | `print_roots`; the count by `valid` | refusal |
| choice_faults | grounds of the report | no | 0 for a program with a ground: `valid` refuses; another number above 1: **wrong count of grounds** |
| edition | spelling of E2's records | E3, E4: runtime | E2 printed as 3: **wrong record** |
| declared, count | comparison with the offer | runtime | refusal |
| choices, name and count | every tag in a record, limits of alternatives | no | **wrong record** |
| choice_count | list of choices in the records | no | too low, last choice unused: **wrong record** |
| spoiled, count | the grounds of a catalogue | no | **wrong cause or count** |
| report[0], report[1] | text of a sole ground | no | **wrong record** |
| first | counter and literal of a copy | `print_first` when printed; column itself no | NULL for `first`: copies count alone, **wrong record** (INFERENCE) |
| subjects, count | storage | no | as capacity |
| screened | stop before entry (S3 B14) | no | NULL: the run goes on, **wrong record**; other text: **wrong record** |
| ruled, count | list in the records | runtime: must be the RULES nodes in order | refusal |

## Columns of `node`, and what hangs on them

| Words | Reread today | A wrong word gives |
|---|---|---|
| all 20 columns, `args_`, `formals_`, `arms_`, `heads_`, `tags_` of an image that runs | `print_check` | stops the build |
| the same rows of an image that only reports: occ, site, literal, operation, definition | no | **wrong record**: a stop's target, a ground's place, a literal's root |
| `written` of an image that only reports | no | an index of a literal: `valid`; order or one twice: **wrong order of grounds** (INFERENCE) |
| rows and columns that `a1_emit.py` prints for E1 with one definition | rows by its own `print_check`; image columns no | entry, parameter: **wrong record** |

## Outside the tables

| Words | Reread today | A wrong word gives |
|---|---|---|
| bodies and drivers | `verify_body`, `verify_drivers` | stops the build |
| `a1_empty`, `a1_full`, `a1_cell_name`, `a1_cell_full` | no | another text of an internal fault; no complete record |
| sizes of the arrays in `lines` | no | memory |
| `A1_GUARD` lines, `fill`, `a1_root`, `a1_image` | no | no link, or the image check of the PC (INFERENCE) |

Plain data that can give a complete wrong record: entry, parameter, choices, count of choices, spoiled, edition of E2, both report texts, number of grounds, `first`, `screened`, and the rows and roots of an image that only reports.
