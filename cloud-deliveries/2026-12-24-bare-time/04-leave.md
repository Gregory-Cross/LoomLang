# What I would leave alone, though it costs time

INFERENCE where I say why; the per cents are from the profile (mean of the twelve runs, and the range).

| What | Costs | Why it stays |
|---|---:|---|
| `owner`: seven tests at each use of a value (cell, ticket, generation, holder, block, alive) | 4 % (0 to 8), with `live` 6 | Every planted fault about owners in the kept tests is caught here. It is what turns a wrong runtime into a stop instead of a wrong answer |
| The live counters count each owner twice (`acquired` and `final_acquired`, and the same for releases) | about 2 % | The second number could be worked out at the end. But `compare.py` checks that both agree, and `a1_release.py` reads both. Worked out, that check would say nothing |
| `check_call` compares each argument with each other one | 1 % | The holder test before it already implies it (a comment at `a1_jump` says so). It guards against a wrong table in the compiled text, which is just the thing that isn't proved |
| The search for the lowest free ticket | 3 % | A list of free ones would be quicker. That tickets go by the lowest number is a simple sentence, and the proof about texts sizes its tables by it |
| `landing`: where does this value go? Asked at each payment by climbing the program's tree | 2 % | It could stand in the text as a number. Then the compiler's text changes, and with it the proof about texts (its layout rule). Not for 2 % |
| A sum is worked out twice, once for its width and once for its digits | little after patch 1 | The edition says so: the width is paid for before the number exists. The two passes are also the two places where a run may stop |
| `event_step` as one long function | 9 % | It is the order of the page, step by step, and the sentence `r_step` of the proof speaks of just this function |
| Two requests for memory for each number | 2 % | It is cheap, and that each block is given back once is easy to see |
| The digit loop in edition 3 **with** a record | part of the record | The record lists each digit, so there each digit must be touched |
