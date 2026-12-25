# 5. How a run can end

*Did my program finish, and if not, what did it pay?*

A run has four endings, and there are two cases without one. The first column is what the Linux script of [Run it](RUN.md#the-reference-evaluator-on-linux) prints; the page in the browser says the same in words of its own.

| It says | What happened | Was anything paid? |
|---|---|---|
| `Result:` | The program ran to its end. | yes, every step |
| `Stopped:` | The next price didn't fit into what was left. | the steps before it |
| `No rule fits:` | A definition by [rules](SHEET.md#choosing) was called with a value that none of its rules takes. | the steps before it, and the call |
| `Ended:` | The start asked for a cut at one step. | the steps before it, and that step too if the cut comes after its payment |
| `Refused:`, `Refused before the run:` | The start breaks a rule, so nothing was run. [What the messages say](MESSAGES.md) | no |
| `No answer:` | The run was broken off from outside, for example because it took too long. | unknown |

The first four are proper endings: the same start always gives the same one. `No answer:` tells you nothing about the program.

## Result or stop

A price that uses up exactly what is left is still paid. [first.json](first.json) computes 5 + 2 and needs 36 work and 3 construction. Change `grant` in a copy and run it:

| `W` | `C` | It says | Paid |
|---|---|---|---|
| 37 | 4 | `Result: 7` | 36 work, 3 construction |
| 36 | 3 | `Result: 7` | 36 work, 3 construction |
| 35 | 3 | `Stopped: work ran out at main.sum` | 3 work, 0 construction |
| 36 | 2 | `Stopped: construction ran out at main.sum` | 3 work, 0 construction |
| 35 | 2 | `Stopped: work ran out at main.sum` | 3 work, 0 construction |

The 3 work are for entering `main` and for the two reads. Nothing is taken for a step that isn't covered, and no later step is tried. If both allowances are too small, the message names work.

`option.0(⟨⟩)`, called *none*, is a result, not a stop. You get it, for example, when you add something that isn't a number.

A loop that never ends stops too, because each call costs work. With a very large allowance you may meet `No answer:` first.

**A proved cap** tells you before the run how much is always enough. A time limit can't do that: if it runs out, you don't know whether one more second would have done, and on another day or computer it may end elsewhere. With a cap you know that your question gets an answer, right evidence or wrong, and the same price everywhere; if you allow that much and the run stops all the same, something is broken. A cap doesn't promise seconds, nor memory, nor how long the record gets: `run.py` may still end with `No answer:` at its own limits. It speaks of the written rules; that the evaluator follows them is tested, not proved. And it says nothing about whether the answer will be yes. For five programs of the shelf `run.py` prints one, for example with `python3 examples/run.py 23-refutation --cap`.

## No rule fits

[unmatched.json](unmatched.json) calls a definition whose only rule takes `option.1(…)`, and gives it the number 5:

```sh
python3 reference/ocaml/linux-quickstart.py ../loom-linux run docs/start/unmatched.json
```

```text
No rule fits: {"held": [], "payload": {"arguments": [5], "definition": "unpack"}}
Paid in all: 3 work and 0 construction.
```

It names the definition and the arguments. The 3 work are for entering `main`, for reading x and for the call.

## Cut off on purpose

[interrupted.json](interrupted.json) is first.json with a new name and one change: its `schedule` asks for a cut right after the addition is paid:

```sh
python3 reference/ocaml/linux-quickstart.py ../loom-linux run docs/start/interrupted.json
```

```text
Ended: {"later_readable_state": {}, "public_actions": [], "stop": {"cause": "cut off on purpose"}}
Paid in all: 36 work and 3 construction.
```

The addition was paid, but the program gave no result. You won't need this for programs of your own. It is there to test what is left behind when a run is cut off.

Next: [everything on one page](SHEET.md).
