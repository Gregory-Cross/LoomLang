# Frozen before the patches were opened: the table for a judge

SOURCE: E4-e, E4-f and E4-g of the page after all patches. E: the expected record, made and bound before the run. O: all bytes of standard output. X: the exit.
"Prefix" means byte for byte, also in the middle of a line or of a character.

| No | Expected | Written | Ended | Verdict |
|---|---|---|---|---|
| 1 | lines | O = E | X = 0 | match |
| 2 | lines | O = E | X ≠ 0, a signal or a time limit | no answer |
| 3 | lines | O a strict prefix, or nothing | X = 0 | difference |
| 4 | lines | O a strict prefix, not empty | any X ≠ 0, 2 included | no answer |
| 5 | lines | nothing | X = 2 and standard error says that the document is refused | difference |
| 6 | lines | nothing | X = 2 without such a message | no answer |
| 7 | lines | nothing | X neither 0 nor 2 | no answer |
| 8 | lines | bytes that aren't a prefix; E and more after it | any X | difference |
| 9 | lines | right lines, then the build's own stop at an event of E (`stack guard`, `memory guard`), exactly the hold form, with the right lines after it | any X, 0 included | no answer |
| 10 | lines | as 9, broken off within or after the stop line | any X | no answer |
| 11 | lines | as 9, but a byte before, in or after the stop line is wrong | any X | difference |
| 12 | lines with an ordered stop whose cause is `stack guard` | O = E | X = 0 | match, not "own stop" |
| 13 | refusal (exit 2, no line) | nothing | X = 2 and says refused | match |
| 14 | refusal | nothing | X = 2, silent or another message | no answer |
| 15 | refusal | nothing | X = 0 | difference |
| 16 | refusal | nothing | another X | no answer |
| 17 | refusal | anything | any X | difference |
| 18 | any | no record of the output or of the exit; expected file missing or empty; the run is of another start, observer, image; the digests don't fit | – | doesn't count |

18 may be an error of the judge's own (a stop with a message) but never a match, never a silent "no answer" that would be added to a total as if the run had been made.
Left open by the page (not to be held against a judge): an own stop at an event that E shows as refused.
