# Earlier selected local reads in B6 and B14

A *start* fixes a resolved program and its initial data. A *purchase* is one start under one observer. A *selection* is a definition, occurrence and positive visit number. A *Commit* spends the event's debit.

Each row copies the whole named base start, including its program, offers, admission map, grants, descriptor, export and schedule. Give the copy the new start ID and replace only the selection. Use a fresh copy for each observer, ordinary first and linked-exact second. Qualify each new family/start key by the edition of this supplement. The base keys continue to identify their original selections. [B6 inputs](CASES-ANALYSIS-CHOICE.md) · [B14 inputs](CASES-MATCH.md)

| Family | New start | Bound base key | Program | Offered | Map | Grant (W,C) | Selection (definition, occurrence, visit) | Schedule |
|---|---|---|---|---|---|---|---|---|
| B6 | G39 | B6/G01@4de7612e44af | P01 | h0 | A01 | (4,0) | (d0,n3,1) | no external interruption |
| B14 | G44 | B14/G08@8e98301e796c | P04 | h0 | A01 | (6,0) | (d0,n3,1) | no external interruption |

Both runs commit the selected local read for (1,0). At that Commit the cumulative debit is (2,0). The available pair is (2,0) in B6/G39 and (4,0) in B14/G44. Both end with (0,0) available. Ordinary returns 2 in B6 and `ch1.0(5)` in B14, with empty actions and later-readable state. Linked-exact returns the same value and additionally buys the selected event's (1,0) debit and its corresponding available pair. [Linked-exact](LINKED-EXACT.md)

These are expectations derived from the earlier local events of the base runs. Freeze the four new purchases after independent replay and verification of their own recorded intervals. The [purchase lookup](B21-COVERAGE-REGISTER.md#purchase-byte-lookup) identifies the base evidence. Keep examples whose failure or witness layout is unresolved as directed controls until a page fixes their expected records.
