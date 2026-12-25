# The theorems in words

[README.md](README.md) explains *text*, *start*, *offer*, *record*, *report* and *supposition*. In brackets stands the name of the theorem, without `LoomText4.` before it, and its file in `Text/`. Every proof rests on Lean's three axioms at most.

*Accepted* means: the check `accepts text p` says yes. It is a computation on the characters of the text and on the program p. *Suitable* means here: a computer that satisfies the suppositions. The program is any that the check accepts: any number of definitions that call each other and themselves, each with one body, or with rules of which one fits every call.

## 1. The text

1. **Nothing in a text is overlooked** (`read_exact`, `CText`). If the reader gives a tree for a text, then the text is the print of this tree, character for character.
2. **What the check asks** (`accepts_iff`, `Source`). An accepted text has a tree, and it is the tree that the layout prescribes for the program.

## 2. The run

3. **The record is the prescribed one** (`text_right`, `Right`). Let a text be accepted for a program p, and let a suitable computer run it on an offer. Let the offer have the literals of p, let the edition admit it, and let the computer take it. Then:
    - if the exit is 0, the record is the one that the language prescribes for p, this input, this allowance and this plan (`outcome` in `LoomE4`);
    - if no limit of the computer or of the build was met, the compiled function `root` comes to its end and says that it is done (`M1_DONE`), and this same record is there. That the exit is then 0 is neither supposed nor said.

   A run that the allowance stops, or the plan, has a prescribed record too, with this end. So exit 0 doesn't mean that the program returned a value.
4. **For each text of `texts/`** (`Shelf.right`, `Zero.right` and sixteen others, with `Shelf.accepted` and so on). The kernel computes that the text is accepted, so 3 holds for it.

## 3. Whole starts

Theorem 3 has the words "admit" and "take". For a whole start they can be left out, since the last line tells whether a run took place.

5. **How one knows a run, and what it says** (`start_right`, `Begins`). Let a text be accepted for p, let the edition admit the program p itself, with the literals of the start, and let a suitable computer run the text on any start at all. If the exit is 0, then the last line is a report, or it closes a run. In the second case the record is the one that the language prescribes for the start's own input, allowance and plan.
   *Admit* speaks here, and in 3 and 7, of the program as Lean holds it, where variables have numbers in place of names. That the names are in order isn't asked: no rule with one variable twice in its head, no parameter twice, no name where the language forbids it. For such a document the language gives a report or refuses it, while an accepted text may run and end with exit 0. "The record that the language prescribes" is then that of the program without its names. The compiler writes no such text, and `textcheck4` refuses the document.
6. **Beforehand** (`start_runs`, `Begins`). If the exit is 0 and nothing in the start is a ground for a report (`grounds`), it is a run, and 5 holds.

## 4. The digest

A text carries the digest of the program for which it was made, a SHA-256 over a record of it. The check `accepts` doesn't look at it; `belongs` does.

7. **A text that belongs to a start** (`belongs_right`, `Digest`). `w` is a start as it is written, with its labels and in its order. If `belongs text w` says yes, `w` has a program, and for any start with which a run closes with exit 0: this start carries the digest of `w`, and its record is the one prescribed for the program of `w`.
8. **Another digest** (`foreign`, `Digest`). If an accepted text carries another digest than `w`, then a start with the digest of `w` never gets a run with exit 0 from it, only a report.

That two records with one digest are one record is not proved here, and it can't be: there are more records than digests.

## 5. The suppositions can be met

9. **There are such machines** (`model_assumed`, `Model`; `whole_starts`, `Begins`). Machines made of nothing but the memory that the theorem looks at satisfy all suppositions. One of them never meets a limit (`strong_limit`); others do, at a place that one can choose.
10. **They give both answers** (`whole_runs`, `whole_reports`, `Begins`; `Shelf.answers`, `Answers`). One such computer runs each start without a ground and reports each start with one. For the text of program 01 both happen, for two starts that the edition admits.

So 3 and 5 aren't true for want of a computer. That the real one is suitable is what the suppositions say, and nobody has proved it.

## 6. The suppositions, in groups

| Name | Says, in short |
|---|---|
| `c_run` | the compiled function does its lines one after another, or a limit is met |
| `c_enter`, `c_leave`, `c_follow` | what C does at a call and at a return: the arguments are passed on, a frame is new, the one below comes back |
| `r_begin` | at the beginning the frame is empty and the balances are the allowance |
| `r_step`, `r_call` | **one event: its price by the edition's table, its value, its line; or the refusal** |
| `r_open`, `r_close`, `r_receive`, `r_return`, `r_jump`, `r_hand` | the arguments and values of a call go into the right cells |
| `r_bind`, `r_enter`, `r_select`, `r_match` | `let`, choice, rules: the right path, the right rule, the variables get their values |
| `r_release`, `r_releaseResult`, `r_clean`, `r_abandon`, `r_move` | cells are emptied and moved, and nothing else changes |
| `r_project`, `r_projectStop` | the last line says the value or the stop |
| `r_limit`, `r_exit` | a limit that was met stays met; the exit is 0 only if `root` said that it is done and no limit was met |
| `s_last`, `s_run`, `s_report` | with exit 0: the last line is of one of two kinds; a run closes only if the start had no ground, and a report only if it had one |

Each speaks only of calls that occur in a run of an accepted text, in a state to which the text's own lines have led. The exact words are in `Assumed` (`Text/Assumed.lean`) and in `Starts` (`Text/Begins.lean`), each with a comment.
