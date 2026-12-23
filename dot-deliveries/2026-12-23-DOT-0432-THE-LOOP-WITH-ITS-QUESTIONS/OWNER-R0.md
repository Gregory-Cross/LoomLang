# Six yes/no choices to fix one ordinary counted loop (PROPOSED)
All six yes answers fit together. These are choices for you, not changes I have made to Loom.

1. **One price rule?** A row costs one unit to start, then pays for each place when its value is ready. An empty row costs (1 work,1 construction) beyond input reads, rather than (3,1) by reserving places first. Yes keeps pay-as-you-go. No could fail a large unaffordable row earlier, but needs a different price and record. **Lean yes.**
2. **Should an unfinished row use its name?** Give the row its fresh number when its header is paid; a one-place row is number 1, index number 2. If it stops before filling, no row is returned, but number 1 was used. No could delay naming until the end, at the cost of another naming rule. **Lean yes.**
3. **Three separately named checkpoints?** Give start-row, turn and append separate locations. A request to see the second turn identifies that turn even if formatting changes later. No could number all three actions together, shortening locations but tying requests to the price rule. **Lean yes.**
4. **Know which earlier payment provided the answer?** Empty row points to row-start; a filled row to last append; a last-value loop to final body's payment or seed payment when empty. A non-number count points to the payment supplying that count even if a seed was read later. No could add an extra paid return operation, simpler but more expensive. **Lean yes.**
5. **Reject a last-value loop with no starting value before it runs?** Yes means malformed even if the writer hopes there will be a turn. No could allow a nonempty loop without seed but needs an empty case and different carry binding. **Lean yes.**
6. **Explicit scopes?** A loop has count, optional seed, body and one of last or row. Index and optional carry are local to body; inner loop can read an outer index by its separate name. No may prefer general binder syntax, needing more admission work. **Lean yes.**

Yes to all selects a proposal for testing/review, not compiler completion or proof. Earlier paid work is never erased; interrupted rows never return partial results.
