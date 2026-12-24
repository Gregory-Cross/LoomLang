# The two lists side by side

Left: [01-functions.md](01-functions.md), written from the code. Right: `lean/Text/Assumed.lean` at e49638c7. SOURCE for the wording of the sentences; the last column is INFERENCE from reading, and is tried in part 2.

The 22 are 11 about C (`c_body`, `c_orStop`, `c_orInvalid`, `c_projectOrStop`, `c_return`, `c_ifFault`, `c_sweep_end`, `c_sweep`, `c_abandon`, `c_ifShort`, `c_returnProject`) and 11 about the runtime (`r_begin`, `r_step`, `r_release`, `r_releaseResult`, `r_clean`, `r_abandon`, `r_move`, `r_project`, `r_projectStop`, `r_limit`, `r_exit`).

| Sentence | What it supposes | What the code asks for beyond that | Expected |
|---|---|---|---|
| `r_begin` | a text and an offer that the runtime took | nothing | true |
| `r_step` | nothing refused, wrong or closed; row i has what it needs; its cell is empty | **the entry's event comes first and only once.** Tickets carry the activation that `f` had when they were made: 0 before the entry, another number after each entry. After an entry every older cell fails `owner` ("holder pair"). **And each literal's row stands in `written`:** the image check only counts the list | false as written, in both respects |
| `r_release`, `r_releaseResult`, `r_move` | the cell is full, no fault | the cell must be owned by `f`: same activation | false after an entry that came late or twice |
| `r_clean` | no fault. **No bound for i** | i below the length of the frame, else the call reads behind the array; and the same as `r_release` | false for i = length |
| `r_abandon` | nothing | nothing for a text without calls: no argument set is ever open | true |
| `r_project` | nothing refused, wrong or closed; the result is full | nothing | true |
| `r_projectStop` | the event was refused, its line is sent | nothing | true |
| `r_limit` | a limit was met | nothing: `limit` isn't a variable of the runtime. It is true because the proof's author remembers it. The runtime itself forgets a memory guard as soon as another event is paid | true as a definition; what matters lies in `r_exit` |
| `r_exit` | any text of the kind | a fault makes the exit 2 whatever `root` returned, and a fault isn't a limit; and a memory guard followed by a paid event leaves exit 0 | false for texts whose lines behind `stop:` are others |

## What only my list has

1. A step counts the visit even if it is then cancelled, cut or stopped.
2. A plan to stop before the quote acts before the operands are looked at. A cut wins over a stop under the hold and after the commit.
3. After a stop after the commit, the value is in its cell although the answer is false. (The sentence says so in words: "What the cells hold then isn't said".)
4. No function looks at how the run stands. A step after the end pays again.
5. In production a full destination is overwritten and its ticket is lost; `r_step` and `r_move` suppose it empty, so they are right not to speak of it.
6. Owners, tickets, generations, names, `published`, `sampled`, `latest`: see part 4.

## What only the sentences have

`limit`: a word for all the reasons that no program causes. In the code these are three different things: `resource`, `transport_stop`, and a handful of texts in `fault` ("ticket table", "commit ordinal", "activation", "site visit", "account capacity", "quote capacity", "stage size", "retain overflow"), besides HOST with the cause "memory guard".
`record`: once the last line is sent. The code has no such mark, and `a1_project` can be called again.
