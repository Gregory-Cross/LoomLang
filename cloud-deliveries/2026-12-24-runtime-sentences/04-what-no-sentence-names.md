# What the functions do that no sentence names

SOURCE: the code; the right column is INFERENCE, tried where a log is named. "Record" is that of `LoomE3`: events, prices, balances, end. "Line" is the whole JSON line.

| What | Function | Needed for the record? | Needed for the whole line? | Only the account of storage? |
|---|---|---|---|---|
| counts the visit, also if the event is refused | `a1_step` | **yes, hidden:** the visit of a planned stop is compared with this count, `pay` counts paid events. The two agree because nothing is stepped after a refusal | yes, `visit` | |
| gives the activation a number, and every ticket that number | `a1_step`, entry | **yes, hidden:** this is what makes `r_release` false | yes, `activation` | |
| ordinal, site and visit in the ticket | `a1_step` | no; with calls yes, the check of the arguments compares ordinals | yes, `paid_event` | |
| `formed` + 1 if the value is new | `a1_step` | no | yes, the name `["formed",n]` | |
| keeps the last debit | `a1_step` | no | yes, `latest_debit` | |
| keeps cost and balance of the selected event | `a1_step` | no | yes, with the linked observer | |
| the owners of a block, its end, its storage | `a1_step`, `a1_release` | no: a forgotten release changes neither record nor exit (the first delivery's log) | no | **yes** |
| the generation of a ticket | `a1_release` | no, and nothing notices if it is missing (part 7) | no | no: a guard against faults of the emitter |
| leaves the value in its cell after a stop after the commit | `a1_step` | no; the sweep must find it | no | yes |
| counts the lines, and the bytes taken | `a1_step`, `a1_project` | no | no | the live record |
| sets `cause` to "memory guard" on every event, also a paid one | `a1_step` | no: it is read only at a stop by the host | no | |
| changes the place of an argument, if the row is one | `a1_step` | not here; with calls yes | | |

So a theorem about records needs two of these, both about the *order* of the calls: the entry first and once, nothing after a refusal. The theorem's text gives both; the sentences should say it.
A theorem about whole lines needs six more, and all are functions of what is there already: the events so far, and which values were formed. A theorem about storage needs the owners, and there the sentences say nothing: `r_clean` would be true of a function that empties the cell and loses the block.
