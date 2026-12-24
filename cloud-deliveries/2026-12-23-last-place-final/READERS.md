# The sentence for edition 4's page, read by six who knew nothing

Each was a fresh subagent. It had one folder with the page of edition 4 (from the fourteen patches), the page and the descriptor of edition 3, and one row put in. Two readers for each text: one asked as a reader, one as somebody who has to write a compiler. None saw another's answer. SOURCE: their answers. The judgment is mine.

| Question | The sentence of patch 3 | My second text | My third text |
|---|---|---|---|
| May or must? | may, both | may, both | may, both |
| All such calls or some? | open: "none, some or all" is a guess from *may*; whether one place may change from run to run isn't said | one reading | one reading: "for each such place, once for all runs" |
| What does the build name? | **three readings**: the calls handed over, all in such a position, or each time one runs; where it does so isn't said | which file "manifest" is wasn't clear to either | one reading |
| "No record shows" | **false, both say**: a run that meets the bound on open calls shows it by its `stack guard` stop | not stated plainly enough | one reading |
| The old duty to report such calls in a cycle | does it still hold for calls that aren't handed over? Two answers | two answers | the list stands in its place |
| If the entry itself ends with such a call | nothing said, each guessed | nothing said, each guessed | the first frame hands nothing over |
| Is the stack promised? | no | no | no |

**Verdict: the sentence of patch 3 had more than one reading, so it is mended.** The third text left four small doubts. None of them changes a record:

1. A place in the list that is reached in the first frame: both took it for an ordinary call there, and wanted the words.
2. Is the list written if it is empty?
3. Is the depth tested at such a call? Both said no, from another line of the contract.
4. The first frame after a jump to itself is still the first: both thought so. Not changed.

The text in [patches/5-page.patch](patches/5-page.patch) says 1 to 3 in half a sentence each. **These three half sentences have not been read by a blind reader.**

'May' stays, and "This is no promise about the stack" ends the row.
