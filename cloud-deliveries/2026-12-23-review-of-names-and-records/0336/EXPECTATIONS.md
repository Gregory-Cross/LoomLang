# What I expect, written before opening the archive, the checker or the labels

(One exception: I had opened the author's READER.md, a report on 20 other questions, while listing the folder. My 60 records are chosen by a rule fixed below, not from it.)

A right record, for one start and one observer (SOURCE: EDITION.md, with the decided rule for names):

1. Bytes: one JSON object per line, keys sorted by UTF-8 bytes at every depth, compact, each line ending in one LF, naturals without leading zeros, nothing after the last LF. (E3-d, E3-e)
2. One ground before entry: exactly one line with batch, start, observer, kind and report. Several grounds, or an error of the document: no record at all.
3. Otherwise the first line is the entry, visit 1, cost (1,0), activation null. Then every reached event in written order, one each.
4. Prices follow the table of E3-b. The prefix goes up by one at each Commit. Available goes down by exactly the debit. A refusal pays nothing. Work is reported before construction.
5. The k-th value formed is ["formed",k], in Stage, Commit and in each later reference. No member "interned".
6. Bindings: a parameter read has bound_by_commit, any other read has bound_at_prefix, both with the right number. Origins name the paid event that gave the value.
7. Private lines (let, analysis, rules) come just where the page says, with the right activation and callee_activation.
8. The last line is the projection: result, stop axis or failure, then accesses in order. Only linked-exact has selected_debit and available.
9. A stop from outside gives the parts of terminal.stop, with the reservation released once.

Because the page fixes every byte (E3-e, "exact canonical record bytes"), there is at most one right record. So:
- no change of bytes is harmless: not key order, not spaces, not the last LF. A change is harmless only when the line stays equal byte for byte (for example "swapping" two equal parts, or renaming a value to its own name).
- a wrong record is any text differing from the one right record. Dangers for the labels: (a) a planted change that changes nothing, (b) an original that was itself not right (old names, "interned", K0/H0), (c) a record right for another start or observer but filed under the wrong one.
- "unknown" is right only for a question the start and page cannot settle. "Is this record right?" is never of that sort when start, observer and record are all given.

How a runner can be fooled: an empty or shortened list with exit 0; a missing record file skipped; one id twice; labels taken from the same file the checker sees (leak of the answer, also through the id's first letter); a checker that crashes or hangs and is counted as "wrong"; extra output ignored; exit code of the checker ignored; a constant answer passing because only a share is needed.

My sample of 60, fixed now: sort ids by sha256(id). Families are taken from the names of the wrong ids, not from the label column. Take the first 3 of each wrong family (12 x 3 = 36), the first 20 of the right ones, the first 4 unknown ones.
