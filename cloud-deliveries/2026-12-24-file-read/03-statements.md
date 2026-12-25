# 3. What the theorems say, and what they suppose

SOURCE unless marked: read in the Lean text of patches 20 and 21, tried where it says so.

| Theorem | Says what the report says? | Supposed, and not said there |
|---|---|---|
| `right` | **Yes.** For all bytes and starts: `Admits bytes a → FileSays bytes (start a)`. `Admits` is: the reader hands over a document, with no ground, and its start | `start` drops the names that a record gives to values. So nothing here speaks of a *record* |
| `one` | **Yes**: `FileSays bytes s → FileSays bytes s' → s = s'`, places and planned interruption included | "at most one". The report's sentence for users says "says one program": a forbidden file mostly says none, and some forbidden files say one ([02](02-written.md)) |
| `exactly` | **Yes**, under `Admits` | – |
| `run_of_file` | **Yes.** `FileRuns` is: the reader takes the bytes, and the outcome is that of `Runs` in edition 4's Lean text | that a run exists isn't in it. For a file that is taken there is exactly one (`run_exactly_one`) |
| `read_iff`, `file_iff` | **Yes**, both directions, for letters. 64 open brackets are in it, 8,000,000 bytes aren't | – |
| `prime_any`, `pell_any`, `code_any` | **Yes, with one named change.** For every file that `Carries` the program, whatever run: from the yes follows that the file's input is a question, and its claim is true | **The document had to ask for a profile other than `a4-pair`** (`Carries … false`). Neither the report nor the page said it. Mended in patch 35: any profile that the reader takes |
| `sum_file`, `run08` | **Yes** | exact bytes |
| `prime_file`, `pell_file`, `code_file` | **True, but idle as statements** | see below |
| `says08`, `says10`, `says13` | **Yes**: the named bytes say this program, this input, this allowance, no interruption | exact bytes; that they are those on the disk is compared by `checks/Audit.lean` |

## Idle

"If a run of this file returns the yes, 7 is prime" ends in a closed truth. It holds for any bytes and without a yes: [checks/idle.lean](checks/idle.lean) proves this for `prime_file` and `pell_file` (for `code_file` it is INFERENCE, the same form). Lean's proof goes through the file, but the *statement* doesn't show it, and a fingerprint only holds a statement. What binds 7 to the file is `says08` together with `prime_any`. `sum_file` isn't idle: it speaks of the outcome of the run. Patch 35 says this in the README and in `FromFile.lean`.

## What is supposed in silence?

| | For any file (`…_any`) | For a single file (`…_file`, `says…`) |
|---|---|---|
| **Order of members** | free for the document, its context, grant, pool and admissions. **Fixed inside `program` and `declarations`:** the order of the definitions and even that of the sites must be that of `program.json`. A document that a tool has sorted (`jq -S`) says the same program, is taken, and falls outside these theorems. `Reorder.same_runs` covers definitions, isn't joined, and says nothing on sites | as `run.py` writes them |
| **Planned interruption** | allowed. A stopped run returns no yes, so the theorem is right and empty there | the tool refuses such a file |
| **Blanks** | allowed | none: the tool refuses them. The files of `run.py` have none, and no LF at the end |
| **Letters** | any | ASCII only |
| **Length** | any, also above 8,000,000 bytes, which the page forbids and the Lean reader takes ([02](02-written.md), 14) | – |
| **Other labels in the pool** | allowed, so `run.py` can add the input | – |
| **Numbers of the pool written as digits** | `["natural",3,"011"]` for a constant of the program is another entry than `6`: outside. For the input: allowed | the tool refuses it; its header doesn't say so |
| **Observer, selection, labels** | without effect on an outcome | – |

**The documents of the shelf ask for edition 3.** `run.py` writes `"profile":"a3b-pair"` for all five programs with such a theorem. The report says "by the rules of edition 4". What is proved is: by edition 4's *Lean text*, which runs such documents as edition 3's does (`Edition3/Same.lean`; the proof of `prime_any` itself goes back to a run of edition 3, `returned_back`). Edition 4's page leaves these starts with edition 3. "By the written rules" is right for both.

**Program 10 has three versions** once the owner's question 3 has a yes: `program.json`, `edition-3-faster/` and `edition-4/`. `pell_any` speaks of the first alone.

**Do the real documents carry the program?** Tried in Python: for 03, 06, 08, 10 and 13 both inputs, `run.py` of the series and of the tree with every yes: 20 of 20 have `program`, `declarations` and the pool's labels unchanged.
