# The form with the page's mends: the difference

PROPOSED, and **off by default**. Take it only if the owner's yes to the freeze is to name this form's digest. [INSTALL.md](INSTALL.md), [DAY.md](DAY.md) and [FREEZE.md](FREEZE.md) hold as they are, but for what stands here. What the mends say, and for whom anything changes: [04-page.md](04-page.md).

**In INSTALL 0**, after the block:

```powershell both
Sums "$P/page"                                                        # 1 OK
Copy-Item "$P/page/11-page-words.patch" "$P/$FORM"
```

**In INSTALL 1**, after the step `10-after-the-limit`:

```powershell both
Step '11-page-words' 'Say on the page of edition 4 what its programs already do at a stop and at a limit' ($SET + $TABLES + "$D/broken_off_test.py")
```

| | Without | With |
|---|---|---|
| INSTALL 1, last line of the table | `ee146c2`, `a2db4bd`, `e91b943`, `d90c98a`, `69f7669` | `11-page-words`: `b698d87`, the other four the same |
| INSTALL 1, `rev-list --count` | 10 | 11 |
| DAY row 1 | ten patches | eleven |
| DAY block 10 | `[9]`, patch 10 is the tenth commit | `[10]`, patch 11 is the eleventh |
| `E4/EDITION.md`, also in DAY row 2 and in the owner's yes | `c6b1611782c09210b44e793c97356f28dcd78823c37bbdcffb5d05c7a8f4f50a` | `fddf9d7dea2fd4344622e1055459ec63d9e76d45d62ea85bceec6a42b9259517` |
| `E4/MEMBERS.md`, which the page names | `39e18a14361c4aa9096349ac11d457a47d122ad76e9e2dc8590042eba00accc6` | `d64d8e32aa27c42a3a3fb385649b0c95f237285175168e7abb6d94466493ebfc` |

**In FREEZE.md, point 6**, before "And the price row of zero shifted left": "the order in which a limit on open calls, an ordered stop and a refusal come at one event, and what a run shows that is stopped after its last Commit (E4-e);". Without it the freeze would rest on sentences that nobody accepted by name.

**The same in both forms:** descriptor, DIVISION-PRICE, WORDS, the whole test set, `run.py`, the evaluator, the runtime, the comparers, the Lean text except its two pins. So what the PC has built for one form is good for the other, except receipts that bind the page or MEMBERS.
