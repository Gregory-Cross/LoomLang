# Addition and its allowance

The program adds 2 to a number.

For 3, entering the program and the two reads cost 1 work each. 3 and 2 have two binary digits each, and 5 has three, so the addition costs 29 work and 3 construction.

The second input is the same 3 with 31 work instead of 32. The first three steps are paid, but what is left doesn't cover the addition. The run stops without a sum. A stop isn't the number 0.

Try 4 in place of 3. The sum would be 6, but 4 has three binary digits, so with 32 work the run stops. With 40 work it finishes.

| Input | Ending | Paid |
|---|---|---|
| [input-1.json](input-1.json) | `Result: 5` | 32 work and 3 construction |
| [input-2.json](input-2.json) | `Stopped: work ran out` | 3 work and 0 construction |

```sh
python3 examples/run.py 01-add-and-budget
```

That it does this for every number is proved, and [this page](../../docs/start/PROVED.md) shows how.

Back to [the shelf](../README.md).
