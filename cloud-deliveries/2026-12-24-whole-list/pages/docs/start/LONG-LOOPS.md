# Write a long loop

*How do I go through a list, also a long one?*

Loom has no word for a loop. A definition calls itself, and each call is one round. This page goes through a list of numbers and adds them up. You need [Run it](RUN.md) and [Write a program](WRITE.md) first.

## A loop that adds up a list

In words:

```text
walk(i, sum, list, n) = if i < n then walk(i + 1, sum + list[i], list, n) else sum
main(list)            = walk(0, 0, list, length of list)
```

`i` is the position, counted from 0, and `sum` is the sum of the entries before it. In the file, `case_of` makes the choice: `[[0, "again"]]` means that for answer 0 it goes on with the site `again`, and for every other answer with `done`. `compare` answers 0 for less, 1 for equal and 2 for greater, and `"order"` is the name of this kind of answer: it stands in each `case_of` that asks a `compare`. This is the whole file, [sum-4.json](sum-4.json), for the list 0, 1, 2, 3:

```json
{
"batch": "long", "start": "sum-4",
"context": {"admission": "A0", "admission_map": "M0", "build": "B0",
  "descriptors": {"canonical": "K0", "hash": "H0", "profile": "a3b-pair"},
  "export": "b", "program": "P0", "schedule": "no-external-interruption", "scope": "serial-root"},
"pool": {"zero": 0, "one": 1, "two": 2, "three": 3,
  "empty": ["tuple", []],
  "list": ["tuple", ["zero", "one", "two", "three"]]},
"admissions": {"input": "list"}, "offered": ["input"],
"grant": {"W": 20000, "C": 2000},
"declarations": [], "builtin_pool": [], "selection": ["main", "go", 1],
"program": {"entry": "main", "definitions": {
  "main": {"parameters": ["list"], "root": "go", "sites": {
    "go": ["call", "walk", ["i0", "sum0", "list1", "count"]],
    "i0": ["literal", "zero"], "sum0": ["literal", "zero"], "list1": ["local", "main.list"],
    "count": ["length", "list2"], "list2": ["local", "main.list"]}},
  "walk": {"parameters": ["i", "sum", "list", "n"], "root": "look", "sites": {
    "look": ["case_of", "test", "order", [[0, "again"]], "done"],
    "test": ["prim", "compare", ["i1", "n1"]], "i1": ["local", "walk.i"], "n1": ["local", "walk.n"],
    "done": ["local", "walk.sum"],
    "again": ["call", "walk", ["next", "newsum", "list1", "n2"]],
    "next": ["prim", "add", ["i2", "one"]], "i2": ["local", "walk.i"], "one": ["literal", "one"],
    "newsum": ["prim", "add", ["sum1", "field"]], "sum1": ["local", "walk.sum"],
    "field": ["get", "list2", "i3"], "list2": ["local", "walk.list"], "i3": ["local", "walk.i"],
    "list1": ["local", "walk.list"], "n2": ["local", "walk.n"]}}}}
}
```

Run it from the folder `LoomLang`, on Linux as here or [in the browser](RUN.md#in-the-browser-on-any-system):

```sh
python3 reference/ocaml/linux-quickstart.py ../loom-linux run docs/start/sum-4.json
```

```text
Result: 6
Paid in all: 410 work and 28 construction.
```

## Change it

Copy the file to `my.json` in the folder `LoomLang` and change the copy. Leave `context`, `offered` and `selection` as they are. Each site is used in one place only: to read `i` twice, write two sites, like `i1` and `i2`.

- **Another list.** Give each new number a name in `pool`, and put the names into `"list"`. A name may stand in a list many times, but no two names may have the same value. The empty list already has a name here, `empty`. So don't write an empty `"list"`, which is refused: leave `list` as it is and write `{"input": "empty"}` in `admissions`. The answer is 0.
- **Trying one input after another.** Put them all into the pool. What isn't used does no harm. Then change only the name in `admissions` between runs.
- **Two values in one input**, such as two lists, or a list and a number, go in as one tuple: `"both": ["tuple", ["list", "three"]]`. `main` takes it apart with `get`, position 0 for the first and 1 for the second. [equal-10.json](loops/equal-10.json) does so with two lists. It names a part with `let`: after `"first": ["let", "a", "second"]`, `main.first` stands for the value of the site `a` in all that `second` does.
- **Another job.** What is done with an entry stands at `newsum`. Say you want to add only the entries above 1. So there is a branch for 2, greater, which adds the entry. In all other cases the old sum is passed on:

```json
"newsum": ["case_of", "above", "order", [[2, "more"]], "same"],
"above": ["prim", "compare", ["field", "one2"]], "one2": ["literal", "one"],
"field": ["get", "list2", "i3"], "list2": ["local", "walk.list"], "i3": ["local", "walk.i"],
"more": ["prim", "add", ["sum1", "field2"]], "sum1": ["local", "walk.sum"],
"field2": ["get", "list3", "i4"], "list3": ["local", "walk.list"], "i4": ["local", "walk.i"],
"same": ["local", "walk.sum"],
```

Take out the old lines for `newsum`, `sum1`, `field`, `list2` and `i3`, and put these in. The answer is then 5. A `case_of` may stand here because `newsum` is an argument of a call. A `case_of` can't be an operand of `add`, `sub`, `compare`, `get` or `length`.

- **Leave early.** A branch may be another `case_of`. In `equal-10.json` a round first asks whether the end is reached, then whether the two entries are the same. If they aren't, the answer is there at once, without another call.
- **The difference** of a and b, whichever is larger, is (a − b) + (b − a), because subtraction stops at 0. **The larger** of a and b is a + (b − a).

## If it goes wrong

- **It never ends.** Ask "is i less than n?", as above, not "is i equal to n?". Some loops begin with i = 1, for example to compare each entry with the one before, at i − 1, which is `["prim", "sub", ["i2", "one"]]`. With the empty list n is 0, so i is never equal to n. The loop then runs on, or ends with none if its answer hangs on an entry that isn't there. Also check that `i` grows in every branch that calls again.
- **Begin with a small grant.** A loop that never ends then stops with `Stopped: work ran out`. With a very large grant you get `No answer` instead, because the record grows too long.
- **`site name "entry" …`** A site or a parameter can't be called `entry`, and its name can't have a dot in it.
- **Positions.** `get` gives the entry itself. With a position outside the list it gives none, `option.0(⟨⟩)`. That is no error: the run goes on with none in place of the entry, and often ends with it.

Other messages: [what the messages say](MESSAGES.md).

## When the list is long

**Let nothing wait.** The loop above ends each round with the call: nothing is left to do after it. The loop in [times.json](times.json) is of another kind, `a + times(a, n − 1)`: each addition waits until all later rounds are done. The record, the file that a run writes, has a line for each step, and each line names all additions that wait. So the lines grow longer and longer. For a list of 200 numbers this makes a great difference, though the price is nearly the same:

| Loop | Work / construction | Record |
|---|---|---|
| carries the sum along | 36,192 / 3,600 | 8 million bytes |
| lets each addition wait | 36,050 / 3,617 | 102 million bytes |

So carry what you have so far as a parameter. Give each value a parameter of its own, too: if `i` and `sum` go together in one tuple, the record of the first loop has 15 million bytes, and the loop costs 43,195 work.

**What a round costs** grows with the binary digits of the numbers in it: here the position, the entry and the sum so far. ⟦!9⟧The sum of 4 entries costs about 100 work for each, of 40 about 145, of 200 about 180, of 2000 about 225. ⟦/⟧⟦9⟧With entries as small as here, the sum of 4 costs about 100 work for each, of 40 about 145, of 200 about 180, of 2000 about 225. With entries of 40 decimal digits, which are about 130 binary ones, it is about 740 and more. ⟦/⟧So try 10 entries, then 100, before you choose the grant for 10,000.

**The record** is often longer than the 64 million bytes that the `run` command allows. You then get `No answer`, however large the grant. ⟦1⟧A line for one step takes some 2,500 bytes in loops like these, so that is after about 25,000 lines, and one round of the loops on this page writes 16 to 21. ⟦/⟧This command counts the record in place of keeping it:

```sh
python3 docs/start/stream-loop.py ../loom-linux docs/start/loops/sum-2000.json
```

```text
Result: 11989
Paid in all: 450972 work and 49218 construction.
The record had 32014 lines and 85683884 bytes. It was not kept.
```

It takes a few seconds, and ends a run after 120. [equal-2000.json](loops/equal-2000.json) compares two lists of 2000 entries:

```sh
python3 docs/start/stream-loop.py ../loom-linux docs/start/loops/equal-2000.json
```

```text
Result: truth.1(⟨⟩)
Paid in all: 388183 work and 28001 construction.
The record had 42029 lines and 102150659 bytes. It was not kept.
```

`truth.1` means yes. A run of a program is a test, not a proof: try the empty list, a list of one entry, and one list for each branch, and say the results before you run it.

Next: [read the record](RECORD.md).
