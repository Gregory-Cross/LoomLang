# Can it stand beside edition 4?

**Yes, wholly. No sentence of the page has to change.** SOURCE unless marked; the page is `EDITION.md` with digest `c6b16117…`.

| The page says | A program without a record |
|---|---|
| E4-f: "Exit 0 claims a whole answer. A short answer with that claim is a difference" | ends with **5**, never 0 |
| E4-f: every byte on standard output must agree with the beginning of the expected record | writes nothing there |
| E4-e: a run that breaks off is *incomplete*, "its exit isn't 0", and 2 is for refusals | 5 is neither |
| E4-e: a line that begins `refused:` and so on is a refusal | the note's lines begin with `loom note` |
| E4-e: "a build names its limits" | the note has the bound on open calls |

So **for the edition such a run is an incomplete one**, whose bytes agree with every beginning. That is honest: it is a run that shows nothing. I asked edition 4's own judge (`tests/run.py`, unchanged) about all 719 programs of its set that compile, both observers:

| Due | Exit | Judge |
|---|---:|---|
| a record, 1,301 runs | 5 | incomplete, never a match |
| a record, 6 runs | 3 | incomplete |
| a refusal, 131 runs | 2 | match: a refusal has no record in either form |

With exit 0 planted, the judge says **different** in 90 of 90 runs that owe a record. So the exit is what keeps the two apart.

**One place where a purist could object** (INFERENCE). E4-e says an incomplete run "says outside the record which limit it met". Ours met none. The page describes builds that try to give a record, and this tool doesn't; its first line says so. If the owner wants a sentence all the same, it belongs into a page of the compiler, for example: "A program made without a record is no build of an edition. Its note claims, and the record decides."

**DESIGN.md** needs no change either: the note is a note (§4.1), and §15.9 keeps its *run record* of lines, start and run sheet.
