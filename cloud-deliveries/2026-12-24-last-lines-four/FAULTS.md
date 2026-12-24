# My faults in the changed lines

SOURCE: `checks/faults.py` and `checks/ev_faults.sh`, each fault alone in a copy, with the kept tests that belong to the file ([results/faults.txt](results/faults.txt), and with the mends [results/faults-mended.txt](results/faults-mended.txt)). Fourteen that count. Each is a line that differs between the forerunner and the final series.

| Fault | Before | With the mends |
|---|---|---|
| the comparers don't know `document:` | **not seen** | seen |
| the comparers don't know `reader:` | **not seen** | seen |
| the comparers take `Refused:` | **not seen** | seen |
| the runner takes a blank before the colon | **not seen** | seen |
| `stream_compare` takes the selected event at any visit | **not seen** | seen |
| a definition goes on after a no of `a1_bind` | **not seen** | seen |
| the same after `a1_open` | **not seen** | seen |
| the same after `a1_receive` | **not seen** | seen |
| the writer takes a rule without a body | **not seen** | seen |
| an image says nothing of a refusal for an offer that it can't read | seen | – |
| the writer says nothing in words of bytes that are no text | seen | – |
| the evaluator refuses a text of just 8,000,000 bytes | seen by `a4_texts` | – |
| a wrong command ends with 2 | seen by `a4_ends --reference` | – |
| `L` is left out in the older profiles | seen by the suite `b8` | – |

Nine of fourteen passed at first. **No program of ours has any of them**: these are gaps in tests, not errors. The mends add ten rows and one test.

Three more changed nothing that can happen, so they don't count: an own stop that names `latest_debit` of the selected event (after a commit it is the same pair, MEMBERS); incomplete in place of a difference for a right record with words and another exit (the page says incomplete too); declarations that differ under the same subject (the subject's digest covers them).
