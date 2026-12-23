# 3. Read a record

*What does the record of a run say, and what can I check in it?*

For a complete admitted run the reference evaluator writes a **record**: one line for each reached priced step, also a step stopped before payment, then one ending projection. A single pre-entry refusal instead writes only its report; a document error writes no canonical record. An incomplete attempt can lack an ending. A `case_of`, let or choice among rules adds lines without a price; the table below leaves them out, so its line numbers can have gaps. It is meant for programs, so the lines are long. After you have run [first.json](first.json) as in [Run it](RUN.md), this prints the record as a table. The example below is the expected table for the current edition; it was observed before the name change, whose rule does not change these fields.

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
The sums agree.
```

Each pair is work, then construction. The run begins with [40, 5]. It enters `main`, reads x, reads the 2, adds, and ends with 7.

## What a line holds

Open `record.jsonl` in an editor and look at line 4. The names to look for, as members of the line itself; some stand again further inside:

| Member | In line 4 | Meaning |
|---|---|---|
| `event`, `site`, `visit` | `"add"`, `"main.sum"`, `1` | what was done, where in the program, and for which time |
| `balances_before` | `[37,5]` | what was left before the step |
| `requested` | `[33,3]` | the requested price; it or its construction part may be unknown on a stop |
| `event_debit` | `[33,3]` | what was paid: the whole price, or nothing |
| `settled` | `[4,2]` | what is left after it |
| `committed_pair` | `[36,3]` | paid so far in the whole run |
| `reference`, inside `publication` | `["formed",1]` | the name of the new value |

The step made a new value, 7. Its name `["formed",1]` says that it is the first value formed in this run. Values from the pool keep their pool names, such as `five`; only a pool entry with the value 0 is always called `["canonical","natural-zero"]`.

The k-th committed formation is named ["formed",k], even if an equal value already exists or existed before. Equal names imply equal contents; different names do not imply unequal contents. Reads, calls and get only hand on an obtained name. A stopped unpaid formation takes no number; a stop after commit keeps it. Edition 3 no longer has the member interned; earlier editions retain it. This is the current edition’s rule, not a new native replay.

## A run that stops

Set `W` to 35 in a copy of first.json and run that. The table now ends:

```text
   4  add          main.sum             [0, 0]        [32, 5]
```

The addition costs 33 work, and 32 was left. Nothing was paid and no value was made. In the record, line 4 says how much was missing: `"deficits":[1,0]`.

## What you can check

The helper read_record.py checks balances and sum of debits. It accepts a debit of zero or the price written on that row. It does not establish that the written price was right. The script checks the last line’s kind, not whether the ending is true or the run complete. Try it: copy the record, change `"event_debit":[33,3]` in line 4 to `[32,3]`, and run the script on your copy.

You can check more by hand. The [price list](SHEET.md#expressions-and-prices) gives the price of every step: 5 has three binary digits and 2 has two, so the addition costs 33 work, and 3 construction because 7 has three.

What agreement of the sums doesn't show:

- that each price is the right one, that no step is missing just before the end, or that 7 is the right answer; the script doesn't look;
- that the names of steps, sites and values are right, or anything in the lines that the table leaves out;
- which program ran: the record has the labels from the start, not the program, so keep the start with it;
- that the run took place at all: somebody could write a record by hand.

These pages do not supply a program that checks a whole record against its start.

If refused before entry, there are no paid rows to check: see [what the messages say](MESSAGES.md).
