# What one must suppose, written before opening `Rules.lean`, `Begins.lean`, `Digest.lean`

Written 2026-12-25T01:12:03Z. SOURCE = read in the C text at main e2c7b8b8; INFERENCE = my conclusion.
Read for it: `a1.h`, `a1_rules.h`, `a1_analysis.h`, `a1_runtime.c`, `a1_records.c` (report, projection, transport), `child.c`, `machine/a2_subject.py`, one printed text with rules.
**Not wholly blind:** I had read the predecessor's REPORT, 01 to 05, its trial pages and its page on rules. So I knew names such as `r_match`, `s_last`, `s_run`, `s_report`, `belongs`, not what they say.

Edition 4's runtime is meant throughout. "Reader" is the checking program, which can test the C text; everything it can't test must be supposed.

## A definition by rules of which one fits every call

| | Must hold | Who can know it | A trap in wording it |
|---|---|---|---|
| M1 | `a1_match` gives the first k, in written order, whose head fits every parameter | supposed | "the rule that fits": several can |
| M2 | a place fits by walking inward: kind, choice, alternative, then slot 0; at the end a variable takes the block, `con0` wants the empty tuple | supposed | `con0` takes a payload `()` of any origin and refuses all others; a natural or a tuple fits no constructor |
| M3 | each variable's cell gets **the payload's block with a ticket of its own**. The ticket table grows by as many entries, the counts of the blocks go up, live counters move | supposed | **"nothing else changes" is false**: tickets, counts, one line of output. Only what the theorem's state shows may be called unchanged |
| M4 | the new tickets have **no payment**: ordinal 0, no `payer`, `assigned` false. A value in a variable is not a value that an event gave | supposed or left out | a sentence "every filled cell holds a paid ticket" is false after a search. `a1_return`, `a1_jump`, `a1_hand` and `check_call` want a payment, so a variable must first be read by `local` |
| M5 | asked for only with `f->bound==r->prefix`: right behind the entry, a jump or a received hand-over, with no event between | reader (`body:` stands before the search) and the entry's `bound` | the *search itself* doesn't move `prefix`. A supposition without this condition is false: the function then faults. Harmless only if a fault is one of the allowed answers |
| M6 | each parameter's ticket is `assigned` and has a `payer` | runtime: `a1_receive`, `a1_jump` | as M5 |
| M7 | the cells of the variables are empty at the search | reader: released before each jump; the frame is new otherwise | only `box` is asked. An emptied cell is `{0}`, but nobody promises more than `box==0` |
| M8 | the parameters keep their values and stay owned while the body runs | supposed | a payload lives as long as its parameter or its own ticket |
| M9 | variables of different rules share cells; so the cells of rule k's variables may hold nothing of rule j | reader | |
| M10 | no price, no visit, no prefix, no activation; one line, which the theorem's record must leave out | supposed | "the output is the same" is false |
| M11 | the ways out: fault (-1, exit 2), no room for a line or a failed write (-1, exit 3) | supposed | "gives k or a limit": -1 also for a dead block |
| M12 | k comes back as an `int`; the text compares it with 0, 1, ... | reader or arithmetic | above 2^31-1 rules the cast is not the number. No document reaches it (8,000,000 bytes) |
| M13 | the chain `if(b==0) {...} else if(b==1) {...}` covers all k that can come | reader: as many branches as rules | a missing last branch would go on without a value |
| M14 | the last closing row of `heads_`, `tags_` isn't read as a rule | reader: ALTERNATIVE and CHOICE in the row are the real numbers | |
| M15 | a rule that fits every call exists, else `a1_match` faults | reader; the image check `valid_rules` | "variables only", not "the rules cover all cases": covering is not looked for |

## The first and the last line

| | Must hold | Who | Trap |
|---|---|---|---|
| L1 | exit 0 exactly for `M1_DONE` and `M1_REPORT`; both only if neither `fault` nor `resource` nor `transport_stop` is set, and no uncontrolled guard | supposed | the exit is decided *after* the last line went out: **a last line `public-projection` without exit 0 exists**. So both must be asked |
| L2 | with exit 0 every line went out whole. SOURCE: `WriteFile` directly, no buffer that a later flush could lose | supposed; and the operating system's word that it wrote | "ends with exit 0" says nothing of a file on a full disk behind a pipe |
| L3 | "last line": the text behind the last but one line feed. No record contains a line feed: SOURCE, `string()` refuses bytes below 0x20 | supposed | names may contain the *words* `pre-entry`, but no quotation mark; so `"kind":"pre-entry"` with its quotation marks can only be the printer's |
| L4 | a report is the only line: nothing is sent before the grounds are counted | supposed | a run's first line is never `pre-entry` |
| L5 | the last line of a run carries the end: result or stop | supposed; part of the projection | in edition 4 no line follows it (`o->reading` is null) |
| L6 | the member `kind` is looked for in the outermost object. Other lines have inner members `"kind":"tuple"`, `"kind":"program"`... | who reads | "contains `"kind":"public-projection"`" is enough only by L3 |
| L7 | a run isn't started if there is a ground. Whether a *user* sees it: from the line | proved from L4 and the count | |
| L8 | between the reading of the document and `m1_program_run` the offer is what the document says: input, plan, grant, observer | supposed; `child.c` and, before it, the launcher's translation of the document to the wire | **the start that the image sees comes through `a1_emit.prepare`, Python**. A theorem about "run on a start" speaks of the wire's offer |

## The digest

| | Must hold | Who | Trap |
|---|---|---|---|
| D1 | the text's digest is SHA-256 of the subject record of the document that was read | reader computes it | the reader's SHA-256 and record are programs too. If the theorem's *statement* names them, they are definitions that a visitor must believe or compare |
| D2 | the image refuses an offer with another digest: `strcmp`, exit 2 | supposed | |
| D3 | **the image doesn't compute the offer's digest. It compares two texts.** SOURCE: `strcmp(o->subject_sha256,im->subject)`. Who offers a digest that isn't that of the offered program gets a run | whoever builds the offer | "runs only starts of this program" is true of the digest *that the offer names*, not of the program in the document. The offer holds no program: only its digest |
| D4 | equal digests, equal records: **false as mathematics** (more records than digests). It may never stand as a supposition for all records: one could prove everything from it | nobody; a belief about two given records | it must be a condition about *this* pair of records, or stay outside |
| D5 | equal records, equal programs: the encoding can be read back | could be proved | not needed for one document, needed for "the same program" |
| D6 | the record binds also the profile, the build and the admission names, the literals' values | definition | a start with another allowance, input or plan has the same digest; that must be so for "any start" |
| D7 | the digest stands in the text where the image takes it: first member of `program` | reader | |

## What I expect to be the next false one

INFERENCE, before reading. In this order:

1. An "equal" about **all cells** of a frame or **all of the state** behind a function (M3, M7, M10).
2. A supposition without the condition under which the real function was called in all trials (M5, M6): the image under test never asks otherwise.
3. An **unconditional** `true` of a function that can fail (`a1_receive`, `a1_close`, `a1_move`).
4. A supposition about **every start**, where the real program refuses, or where the start isn't one that can be written down (a natural above the machine's size, a label with a line feed, two equal labels).
5. A supposition about **every allowance**: above 2^64 the runtime's counters are cut (`clamped`), and it says that it stops by limits.
