# Choices and faults, from implementing E5-PAGE.md blind

## Example that differs
E5-f, example 2: "For larger x it is the width of x − 1, and 3." True only for 2 ≤ x ≤ 5. The page counts only the compare
(bits(x−1)+1+0+2). The next subtraction, (x−1)−1, holds x−1 and asks for the width of x−2: bits(x−1)+1+0+bits(x−2).
So the greatest is bits(x−1) + 1 + max(2, bits(x−2)). x = 6: 7, page 6. x = 1000: 21, page 13. The printed x = 2 run agrees.
The code is not bent; test_blind.py keeps four DIFF lines (x = 8, 9, 100, 1000) for the page's sentence.

## Choices (words; chosen; other reading)
1. "the name of a branch" (E5-b). A chosen written branch is one place even if its content is the unformed empty tuple; the else
   has no name, so no place. The page never says the else has none (example 3 needs it). Other: a place for the else too.
2. "a parameter, also when rules have taken it apart" + "a variable of a rule". Both count, so a head that is one variable gives
   two places for one argument. Other: a variable-only head is the parameter's own place.
3. "1 for each place that a waiting open call keeps". Places of unformed values (pool, zero, none) count in names, with 0 cells.
   Examples 1 and 3 need it. Other: only owners of formed values.
4. "what is ready in it for the unfinished events around the call". Operands of every enclosing event of that open call, at any
   depth, also a let's first part or a subject that contains the call. Other: only the nearest event.
5. "The arguments of that call have moved and aren't among them", yet "operands and arguments are still owned" (E5-d). At the call's
   own check its arguments still hold their values (values), but are left out of g. Other: they are in neither, or in both.
6. "a waiting call, also one that no rule will fit". It has its check with the same g; after its Commit the run ends, so no further
   check sees whether an open call began. A last call that no rule fits has no check.
7. "The subject of an analysis" is a place, but no event stands between its value and the choice, so it can't be seen in any
   number. The same holds for "a result on its way".
8. "every event with construction c > 0: c". A sized row refused for construction has no LiveCheck; one refused for room has had
   its size pass, so c is known. Other: none seen.
9. Interruption `hold`: the LiveCheck that passed counts in largest_alive (E5-e.4). `before-quote`: the visit is counted, no check.
10. "greatest ... of the checks that passed": the refused sum is in `checks`, not in `largest`.
11. "By zero ... whose second slot owns the dividend": the slot owns it only if the dividend is formed; the first slot is unformed.

## Wrong, contradictory or missing
- Example 2's sentence for larger x (above).
- E5-e.4 and E5-h.1: the text leans on E5-c's event table for "a wrong kind", but E5-d's table has no line for work-only rows other
  than calls. Harmless (g = 0), but one line "every other row: as in E4" would close it.
- "Else" is not mentioned in E5-b (choice 1).
- E5-c, "The open call that is running has 0 here", while a waiting call's g already counts the places of the call that is still
  running. Consistent, but a reader must see that the caller turns from running to waiting inside its own check; say it.
- E5-d names no stand of an open call for the instant between a call's Commit and its first event; nothing depends on it.
- OWNER.md, PAGE.md and THEOREM.md are cited; I did not have them and needed none for the count.
