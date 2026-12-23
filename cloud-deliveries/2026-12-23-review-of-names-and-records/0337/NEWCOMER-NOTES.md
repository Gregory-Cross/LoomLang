# 0337, notes from a first reading

Written before opening EDITION.md, the brief, or the author's report. One caveat: the repository's AGENTS.md was
already in my session's context, so I was not perfectly ignorant; I used nothing from it. Files opened: the page,
tuple.json, cut.json, check.py, tuple-linked-exact.jsonl, tuple-ordinary.jsonl, cut-linked-exact.jsonl.

## Where I stumble, by page line

- 3: "the first-program tutorial" has no link. I have not read it and cannot find it from here.
- 3: "without installing anything" is true for reading; section 2 needs Python, which is not said here.
- 4: "natural number", "tuple": fine. 5: "in tuple.json the function is named d": fine once the file is open, but the
  file is one long line and the page never shows the program part (sites `read` and `pair`), which every later line uses.
- 6: "which action to observe": observe how? Answered only at line 40.
- 7: "logical effort", "logical cells": no size of either is given until line 47. Acceptable.
- 11: "linked-exact" in the file name, explained only at line 40.
- **13: "real old-evaluator captures translated to the decided name rule for this example (see report)". First stop.**
  What is an evaluator? Which is old? What rule was decided? Which report (no link)? I have not seen one record line yet
  and am told that it is not quite real.
- 14: "formation" is defined, but the word has not been used yet. 15: "the new rule", "committed": new compared to what?
- 17: `["formed",1]` and "old equality flag" come before any record has been shown. I cannot use this sentence.
- 18: "the translator here", "the forthcoming evaluator": the project's history, not something about reading a record.
- 20-25: the table is good. This is where the page should begin. "site d.read" is used at 23, defined at 28.
- 27: `private-event` / `public-projection`: clear.
- 28: "first reached instance": means first time this expression is reached. OK.
- 31: `pending_construction`, `source`: OK once I search the line for them; hard to see in a 1,500-character line.
- 32-34: the list of phases is understandable. "WorkCheck because their construction charge is zero", then line 35
  gives another reason for WorkCheck (size not yet known). Two reasons for one name; are both right?
- 35: "Natural Add and Sub": not in this program; a digression I cannot check.
- 37: "The hold is not a second payment": useful. "committed prefixes": undefined (number of payments so far?).
- 40-43: observer explained late, and "adds no separate paid event here".
- 46: "Binary 10 is two digits wide": good.
- 47: "The edition": undefined. Rules of the language, I guess; no link.
- 50: which event_debit? Line 3 also has `latest_debit`, `attempted_debit`, and `debit` twice. The name is exact, fine.
  "Copy into a new file": name not given; line 52 then runs `tuple-edited-copy.jsonl`, which already ships in the folder.
  So following the page I either overwrite the shipped file or check somebody else's edit, not mine.
- 52: "in this folder": which? If I read this on GitHub I have only the page. "Without installing anything" ends here.
- 53: "exits successfully" is silent: the first command prints nothing. "Rejects" is an AssertionError traceback with no
  words about what is wrong. A beginner could take that for a broken script.
- 59: "cut.json" fine. Running check.py on the refusal record also fails (its start is fixed at [6,2]). Not said.
- 62: `"event_debit":[0,0]`: clear and well explained.
- 68-72: good. "separate binding": unusual word; "must be checked separately"?
- 76: the lines are very long; the names I need (`event_debit`, `settled`) are hard to find by eye.

## Where I would stop reading

Line 13, for the reason above. If I skip 13-18 I get to the end without another stop.

## Exercise, without looking into the shipped edited copy

Order of work, to be exact: I had already opened check.py (the page invites it), and I wrote these notes after the runs.

Expected: line 1 [6,2]-[1,0]=[5,2]; line 2 leaves [4,2]; line 3 costs W=2+1+1=4, C=1+1=2, leaves [0,0]. With event_debit
[3,2] the remainder would be [1,0], but `settled` says [0,0]; the record must be rejected.
I changed only `"event_debit":[4,2]` on line 3. My file has the same bytes as the shipped tuple-edited-copy.jsonl.
`python check.py tuple-linked-exact.jsonl`: exit 0, no output. `python check.py tuple-edited-copy.jsonl`: exit 1, AssertionError
at check.py line 6. Copying the record out of the page's code block also gives the shipped file's bytes.

## Changes of my own

- accepted: result says <3>
- accepted: new tuple named formed 7 on line 3 only
- accepted: slot refers to three
- accepted: nested debit in Commit fragment
- accepted: latest_debit
- accepted: committed_pair
- accepted: initial
- rejected: requested
- rejected: settled line2
- rejected: selected_debit
- rejected: deleted line 2
- accepted: Commit phase -> Banana
- accepted: site d.read->d.nowhere
