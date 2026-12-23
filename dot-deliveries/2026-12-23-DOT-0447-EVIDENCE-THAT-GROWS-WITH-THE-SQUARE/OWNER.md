# Evidence without the repeated pages
1. Today each event prints its full current evidence.
2. That includes the work already done inside unfinished calls.
3. With 256 tuple parts this can exceed eleven megabytes.
4. The answer can still be just one number.
5. We need to preserve the truth of every previous read.
6. We do not need to spell that read again at every child.
7. My first option records exactly what changed.
8. Each line says which previous line it depends on.
9. The first line starts the record.
10. A changed value is written in full.
11. An unchanged value is not written again.
12. A newly completed child is appended to the proper list.
13. A finished frame is removed from that list.
14. The reader rebuilds the old record if asked.
15. It must get exactly the same bytes.
16. It still checks the program and all the evidence.
17. A short record alone cannot prove a correct run.
18. A second option keeps a numbered table of repeated pieces.
19. That may shrink more, but needs more memory.
20. A third option predicts the next record and writes differences.
21. That needs a much more complete independent checker.
22. Keeping the old format makes each line easier to inspect alone.
23. The new form would need a reader that can restore old context.
24. I lean toward the first option for the next edition only.
25. Shall the next edition let a complete stream depend on its previous lines?
