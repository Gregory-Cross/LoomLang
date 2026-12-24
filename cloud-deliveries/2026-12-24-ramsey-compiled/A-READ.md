# The one-command delivery, read

Read: `PAGE-FINAL.md`, `compile-linux-r4.py`, its tests, table and logs at `8a276511`. Its headline numbers hold: its logs give 1,686 different offers, and the four classes as it counts them ([results/logs-0611.txt](results/logs-0611.txt)).

## 1. As a stranger

A helper who knew nothing of the delivery began in an empty folder with the page. **It works, but not from the page alone.** With the inputs in place the page's command ran unchanged: `MATCH`, 115,001 bytes, 3.9 s. An own program (x·x + 3) matched for both observers.

| | Where one has to guess | What helped |
|---|---|---|
| 1 | **"place exact base/patch files … under INPUTS"**: 1,013 files from two commits, and no command, address or commit on the page | two `git archive` lines, below |
| 2 | which patches: the package has 20 of its own, and the eight wanted ones are elsewhere | the script |
| 3 | **a failed first try spoils WORK**: the repeated command then says "work tree not made by this source binding" | delete WORK. It makes `tree/` before it looks at the inputs |
| 4 | "Verify this sealed package": no command, and the one `.sha256` file tried names paths that aren't there | OUTPUT_BINDINGS.json, with an own script |
| 5 | `--kind`, `--profile`: no word in `--help` | `examples/run.py` |
| 6 | an allowance that runs out gives `INCOMPLETE` and exit 2, though both records are whole and equal | REPORT.md; the page is silent |
| 7 | the script copied alone fails | it needs four files beside it |

```sh
git archive 8ba9ad8342462a56fa6176ba742d27f7528db4ee compiler reference examples | tar -x -C INPUTS
git archive 86e5a53b640eac849ce8ce3668b90aee4043cf39 cloud-deliveries/2026-12-24-last-lines-four/series | tar -x -C INPUTS
```

Its messages for a missing gcc and for a changed input file are clear. INPUTS is read only once; later runs use WORK, whose files are checked each time.

## 2. The script, line by line

**Can it say MATCH when nothing was compared? No** (lines 219–229): it needs more than 0 compared bytes, both lengths equal to that number, equal digests, and an ending on both sides. **When one side ended early? No**: `DIFFERENCE` or `INCOMPLETE`. I tried both with made-up children ([tools/fakes_0611.py](tools/fakes_0611.py), [results/fakes-0611.txt](results/fakes-0611.txt)). But three neighbours of the question aren't right:

1. **A real difference can hide under INCOMPLETE** (line 229). Two runs that both stop, with *another step* before the stop, get `INCOMPLETE`, the very word that 746 equal pairs get. So does a program that breaks off after a wrong step. E4-f calls both a difference: what is written must agree with the beginning of the expected record. The field `first_difference` has it, but no word and no exit code does. Its own test `partial-mismatch` expects this. **In its 756 there is no such case**: I looked at every one in the logs.
2. **It says "all is well" (exit 0) when nothing was compared**, three ways: both sides refuse the document (131 offers), for whatever reasons, which aren't compared; a run without `--compare`; and `--panel --lo 900`, which selects nothing, prints nothing and exits 0. AGENTS.md: "missing or zero selections fail".
3. **It can't take a long run**: 60 seconds and 2 GiB are the most it allows (line 372). The 42 points need about three minutes and 6.5 GB.

Smaller: it compiles in one step, so each program has room for 64 open calls whatever it needs; the evaluator is built only after the C program, so a missing `ocamlopt` is told late.

## 3. The 756 "incomplete"

| Offers | In plain words |
|---:|---|
| **746** | The start grants less than the run needs, on purpose: the edition's tests ask *where* a run stops. Both programs ran to that point, wrote the line that says so, and ended with exit 0. **All bytes are equal.** Nothing is missing |
| 6 | The compiled program met a limit of its own (a shift by a 65-digit binary number) and broke off. What it wrote agrees |
| 4 | Nothing ran: the start uses labels that the offer maker doesn't take |

**Another name would be more honest: `MATCH`, with the ending beside it ("both stopped: work ran out").** A cites E4-f for its choice, but E4-f says it differently: compare "all bytes of the standard output, and the exit". It calls *incomplete* only a run that a limit of the *build* broke off. A stop at the allowance is an answer of the edition, as good as a result.
So the honest line of its table is: 1,686 offers; **1,309 whole records, all equal** (500 results, 746 stops, 63 reports before the run); 131 refused by both; 6 broken off with an equal beginning; 4 not started; 236 not compiled. The present table makes the delivery look *worse* than it is, and at the same time hides where a real fault would show.
