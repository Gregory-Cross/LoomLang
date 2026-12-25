# 3. Read a record

*What does the record of a run say, and what can I check in it?*

The reference evaluator writes a **record** of each run: one line for each priced step, also for one that could not be paid, then one line for the ending. A `let`, a `case_of` or a choice among rules adds lines without a price; the table below leaves them out, so its line numbers can have gaps. It is meant for programs, so the lines are long. After you have run [first.json](first.json) on Linux as in [Run it](RUN.md), this prints the record as a table:

```sh
python3 docs/start/read_record.py ../loom-linux/record.jsonl
```

```text
line  step         site                   paid           left
   1  entry        main.entry           [1, 0]        [39, 5]
   2  local        main.left            [1, 0]        [38, 5]
   3  literal      main.right           [1, 0]        [37, 5]
   4  add          main.sum            [33, 3]         [4, 2]
last line: {"later_readable_state": {}, "public_actions": [], "result": 7}
The sums agree. Not checked: the prices, the result, and which program ran.
```

Each pair is work, then construction. The run begins with [40, 5]. It enters `main`, reads x, reads the 2, adds, and ends with 7.

## What a line holds

Open `record.jsonl` in an editor and look at line 4. The names to look for, as members of the line itself; some stand again further inside:

| Member | In line 4 | Meaning |
|---|---|---|
| `event`, `site`, `visit` | `"add"`, `"main.sum"`, `1` | what was done, where in the program, and for which time |
| `balances_before` | `[37,5]` | what was left before the step |
| `requested` | `[33,3]` | the price |
| `event_debit` | `[33,3]` | what was paid: the whole price, or nothing |
| `settled` | `[4,2]` | what is left after it |
| `committed_pair` | `[36,3]` | paid so far in the whole run |
| `reference`, inside `publication` | `["formed",1]` | the name of the new value |

The step made a new value, 7. Its name `["formed",1]` says that it is the first value formed in this run. Values from the pool keep their pool names, such as `five`; only a pool entry with the value 0 is always called `["canonical","natural-zero"]`.

The k-th value formed in a run is value k, also when it equals an earlier one. So the same name always means the same value, but two values with different names can be equal too. A step that only reads or picks out a value makes none and passes on the old name.

## How much was held at once

Work and construction say how much a run did in all. How much it held at one time, [alive.py](alive.py) works out from the start and its record:

```sh
python3 docs/start/alive.py docs/start/first.json ../loom-linux/record.jsonl --picture
```

```text
Peak: 4, at step 4 of 4 (add at main.sum). The run ended: result.
```

Below that it names the four parts: digits and list places still held, unfinished calls, names that waiting calls keep, and what the step asks for. It is a count, not bytes, and the input is free. No edition limits it, and the rules of counting are a draft; `--help` shows the open choices. `--svg FILE` draws it. The [playground](../../playground/README.md) shows the same numbers step by step.

Keep the start for this too. Two programs can write the same record, byte for byte, and hold different amounts, because no line says where a `let` ends: [round.json](alive/round.json) and [waits.json](alive/waits.json) reach 3 and 99. (Both would never end; their allowance of 100 work stops them. With more, the second reaches more.)

## A run that stops

Set `W` to 35 in a copy of first.json and run that. The table now ends:

```text
   4  add          main.sum             [0, 0]        [32, 5]
```

The addition costs 33 work, and 32 was left. Nothing was paid and no value was made. In the record, line 4 says how much was missing: `"deficits":[1,0]`. The second number, or the second part of `requested`, can be `null`: when the work isn't covered, the evaluator doesn't always go on to find the construction price.

## What you can check

`read_record.py` checks sums: each step starts from what the last one left, what was paid is what is missing, and it is the price that the line names. The last line must be there. Try it: copy the record, change `"event_debit":[33,3]` in line 4 to `[32,3]`, and run the script on your copy.

You can check more by hand. The [price list](SHEET.md#expressions-and-prices) gives the price of every step: 5 has three binary digits and 2 has two, so the addition costs 33 work, and 3 construction because 7 has three.

What agreement of the sums doesn't show:

- that each price is the right one, that no step is missing just before the end, or that 7 is the right answer; the script doesn't look;
- that the names of steps, sites and values are right, or anything in the lines that the table leaves out;
- which program ran: the record has the labels from the start, not the program, so keep the start with it, best with a [run sheet](RUN-SHEET.md) to record the observed file fingerprints;
- that the run took place at all: somebody could write a record by hand.

If you have the start, you can run it again and compare: the same start gives the same record, byte for byte. Then the record is the right one for this start, if the evaluator is right. Where it came from the bytes don't show. A program that checks a whole record against its start, without running it again, is not in this repository.

If a run was refused, there is no such table: see [what the messages say](MESSAGES.md).
