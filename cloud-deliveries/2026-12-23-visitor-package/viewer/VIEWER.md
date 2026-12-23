# The viewer, second reading: RETURN

SOURCE. Read: the whole page with `viewer.patch` in it. Run: 30 files in headless Chromium (`drive.cjs`, `drive.txt`), with the expectations written first; a record of 56 MB; and every whole number of two records changed by one, one at a time (`amounts.cjs`).

**Why RETURN.** Smallest case: in the record of `first.json`, line 4, change `requested` from [33,3] to [34,3]. The page shows both the price 34 and the payment 33, and says "No framing or basic continuity warnings … This page would not notice a changed result". A person will conclude that amounts are checked and only a result isn't. `read_record.py`, in the same package, reports this record: "the price is [34, 3], but [33, 3] was paid". The same silence follows a changed payment in the Commit part, a changed grant, and a payment changed together with all sums after it (picture: `price.png`).

| What was opened | What the page shows |
|---|---|
| a file that can't be read, a picture | "Not loaded", nothing of the old run. The first correction works |
| a record cut in a line or before its last line | the lines it could read, and "Outcome unavailable" |
| a record with the addition itself taken out | result 7 and no warning. `read_record.py` doesn't notice it either; page 3 says so |
| changed balance, payment or sum | a warning that names the line |
| changed price, grant or Commit payment | **no warning** |
| changed result | no warning, and the page says that it wouldn't notice |
| names that look like markup | plain text; nothing run, nothing loaded |
| duplicate name with a direction mark | the mark reaches the warning unescaped (small) |
| a failure, a stop, a refusal, a cut on purpose | shown as what they are |

**For a third reader:** `next.patch` (PROPOSED, on top of `viewer.patch`) compares price, payment, Commit and grant, and says plainly what the page doesn't notice. With it the same 30 cases leave three "not as wanted": the removed addition, a price changed inside the Quote part, and one expectation of mine that was wrong (the outcome of a file with no readable line is empty). On 26 genuine records it gives no false warning. If it passes, the words must still be joined: the page calls each *line* a "record", while our pages mean the whole run.

**Examples.** `add` and `compare`, captured again from today's evaluator, are here. The only difference from the old ones is the member `interned`. The other three are the same byte for byte.

NOT RUN: Firefox, Safari, a phone, a screen reader.
