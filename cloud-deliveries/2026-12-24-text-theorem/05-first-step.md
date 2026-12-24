# 5 to 7. The first step: a theorem about texts that the emitter really wrote

Files: [lean/](lean) (new folder `reference/lean/E3-text`, the same as [E3-text.patch](E3-text.patch)). It stands on `reference/lean/E3`, edition 3, and changes no file. Build and audit from nothing: 40 s ([log](logs/fresh.txt)), only Lean's three axioms, `leanchecker` passed.

## What it says

`text_right`, in words:

> Let T be a text (characters) and p a program with one definition, one parameter, and a body made of the parameter, literals and `add`, `sub`, `compare`, one in the other to any depth. Let `accepts T p` compute to true. Then for every computer that satisfies the suppositions below, every pool that has p's literals, **every input, every allowance and every schedule of the host** for which the runtime takes the offer: if the image ends with exit 0, its record is that of p's run in `LoomE3`; and unless a limit of the computer is met, it does end with exit 0.

- **The text is a list of characters.** `text_file` takes the emitter's file byte for byte into Lean; the kernel compares.
- **The reader** (`CText.lean`) guesses a tree and then writes it out again: it accepts only if every character comes back (`read_exact`). So how it guesses need not be trusted. Whoever wants to know what a tree means as C reads `print`.
- **`accepts`** (`Source.lean`): the tree must be the one that the layout gives for p, with rows, places, arrays, frame, calls. Free are the digest of the document and the order of the list `written`.
- **The proof** (`Right.lean`, 440 lines) is an induction over the body: the calls of a form, before whatever comes next, do what its evaluation does before whatever waits. Refusals, host stops and storage failures are in it.
- **Not empty** (`Model.lean`): there is a machine for which all suppositions hold together.

## What is taken for granted

All in `Assumed.lean`, each once, as a member of the structure `Assumed`: 22, each about one line of C or one call. No axiom.

| Name | In plain words |
|---|---|
| `c_body` | Calling the function `root` means doing its lines from the first, with an empty frame. |
| `c_orStop` | `if(!f(...)) goto stop;`: call f; true: next line; false: go on behind `stop:`. |
| `c_orInvalid` | `if(!f(...)) return M1_INVALID;`: call f; true: next line; false: return this status. |
| `c_projectOrStop` | The line around `a1_project`: true: next line; false: behind `stop:` if transport or storage failed, else return M1_INVALID. |
| `c_return` | `return M1_DONE;` ends the function with this status. |
| `c_ifFault` | `if(r->fault) return M1_INVALID;` looks at the fault and does just this. |
| `c_sweep_end`, `c_sweep` | The loop `for(size_t i=n;i-->0;)` calls for n-1, then goes on from n-1; from 0 it does nothing. |
| `c_abandon` | `a1_abandon(r,&f);` is the call, then comes the next line. |
| `c_ifShort` | The line on `transport_stop` and `resource`: if one is set, empty the result and return M1_INCOMPLETE; else next line. |
| `c_returnProject` | `return a1_project(r)?M1_DONE:M1_INCOMPLETE;` |
| `r_begin` | At the start the cells are empty, no line is sent, the balances are the allowance. |
| `r_step` | `a1_step(r,&f,i)`, if row i finds its operands and its cell is empty, does this *one* event by the edition's rule for one payment. Paid: value into the cell, a line, true. Refused or stopped: the line that says so, false. |
| `r_release` | `a1_release(r,&f,i,false)` empties a full cell and gives true. |
| `r_releaseResult` | The same for the result. |
| `r_clean` | `a1_release(r,&f,i,true)` gives true on full and empty cells and changes only cells. |
| `r_abandon` | `a1_abandon` changes nothing that is looked at here. |
| `r_move` | `a1_move(r,&f,i)` takes the value of a full cell into the empty result. |
| `r_project` | `a1_project(r)` writes the last line with the result. |
| `r_projectStop` | After a refused event it writes the last line with the stop. |
| `r_limit` | A limit that was met stays met. |
| `r_exit` | Exit 0 means: status M1_DONE and no limit. |

`limit` stands for: no storage, a line that isn't taken, a stop by a guard, a number or a counter beyond the build's 64 bits. With it `r_step`, `r_project` and `r_projectStop` promise only that it is noted. The suppositions hold only for texts whose numbers stay inside their arrays and whose sites all differ; `accepts` checks that (`CText.sound`).

Also trusted: that `print` shows a tree as the C that these sentences mean; the header `a1.h`; GCC; Lean's kernel; and that `LoomE3` says what edition 3 says (its README names the grounds for that).

**None of the 22 is proved of the real runtime.** What speaks for them (SOURCE, [panel](logs/panel.txt)): 27 programs compiled with GCC on Linux, 592 starts, both observers: 1,184 of 1,184 records equal the evaluator's **byte for byte**, among them 404 cuts and 636 host stops.

## What the record is here (the printing step)

The theorem's record is an `Outcome` of `LoomE3`: each paid event with place, visit, row and price, the end with its members (value; or row, sizes, balances and operands of a cut; or place and cause of a stop), and the balances left. **The printing step** from there to JSON is that of `e3run` (`Main.lean`), compared by `checks/compare.py` of E3: 592 of these starts, 3,381 events, no difference. It isn't proved. **Outside of the theorem** are the other members of a line: `site` in one word, `fragments`, `pending_primitives`, accesses, `start_context`, and the names of formed values.

## 6. Three real texts

Written by the emitter, not touched ([lean/texts](lean/texts)); `accepts` is computed by the kernel (`Real.lean`).

| | Program | At x = 5, allowance 1000/1000 | Price | Record of the image |
|---|---|---|---|---|
| `sum` | x + 2 | 7 | 36 / 3 | equal, 8,949 bytes |
| `nested` | (n + 2) − (3 − n) | 7 | 100 / 7 | equal, 21,153 bytes |
| `deep` | compare(((x + x) + 7) + x, 100 − (x + 1)) | `order.0(⟨⟩)` | 255 / 26 | equal, 40,167 bytes |

"Equal": the compiled image's record is the evaluator's, byte for byte, for both observers ([log](logs/three.txt)). That is a measurement. The theorem says it up to the printing step, for every offer. The audit reads the three start documents with edition 3's reader and finds the programs of the theorems.

Beyond the three: for 240 random programs of the kind (0 to 11 operations, their sites in random order) `accepts` takes the emitter's text each time.

## 7. Six changes

`python3 -B checks/check.py --faults`, each in a copy ([log](logs/faults.txt)); the three texts were also compiled and run ([log](logs/step7.txt)). All on `nested`.

| Change | What notices | The image's record then |
|---|---|---|
| text: a `#define a1_move ...` on top | `Real.lean`: the kernel computes `accepts` to false (nothing is read) | 5 instead of 7, one event more |
| text: row a has the place of b | the same (read, but another program's tree) | 7, an event at a wrong place |
| text: the first two reads exchanged | the same | 7, two events exchanged |
| statement: `left` with its operands exchanged | `Real.lean`, the same | – |
| statement: the record of a run with 1 more work | `Right.lean`: the proof doesn't close | – |
| statement: one more supposition that contradicts the others | **not the theorem**: it still builds. `Model.lean` notices | – |

The first two are those that 0619's script let pass. The last one shows why the model must stay in the build.

**Every small change of the three texts** (`textcheck --changes`; compiled Lean, not the kernel): each line left out, doubled, or exchanged with the next; each character replaced by `0`, `7` and `b`. 38,969 texts. Still accepted: 550, all with one character of the document's digest changed ([log](logs/changes.txt)). The runtime compares this digest itself and doesn't take the offer then.

## What it doesn't see

- **Cells that are left full.** Without a line `a1_release` the record is the same and the exit is 0; only the separate live account notices ([log](logs/leak.txt): the image itself ends with exit 0; "none" is the verdict of the test bench). `accepts` refuses such a text, but by the layout, not since the theorem needed it.
- **What comes before `root`:** that the runtime takes the offer is a condition (`taken`). Reports and refusals are outside.
- **Names with signs other than letters, digits, blank, `_`, `.`, `-`:** the emitter writes them in octal, the reader refuses them. So also: declared choices, one site at both places of a `prim`, edition 4's texts.
