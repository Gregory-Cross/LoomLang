# The judge, line by line

SOURCE unless marked: `E3/checks/Judge.lean`, `judge.py`, `Export.lean`, `fingerprints.py` as patch 21 makes them; Lean 4.34.0's own `Lean/Replay.lean`,
`Lean/Environment.lean`, `Lean/Util/FoldConsts.lean`. Lean's kernel is C++ and its text doesn't come with the download, so what it does was **tried**, not read.
Letters and numbers in brackets are those of [01](01-WHAT-IT-MUST-DO.md). "Tried": a text in `texts.py` of the patch here.

**Verdict: no line was found through which a false text leads to a false theorem.** Three things that it says are more than it knows; they are mended (M1 to M3).

## What it takes from the text

| From the text | If it lies | Why (tried?) |
|---|---|---|
| name parts `NS`, `NI` | another name: a refusal, or a theorem of another name | the parts stay apart, `a.b`, `«a.b»`, `a.1`, `a.«1»` are four (tried) |
| a letter that is none | Lean puts its default letter there: another name or word | the fingerprint is made of what the kernel holds |
| level, term lines | another term, which the kernel reads | built by the ordinary constructors, so no note of the text gets in (3) |
| number of a variable, `EV` | refusal | the kernel refuses open terms; from 2^20 − 1 on Lean ends the whole program, exit 1 (4; tried at six sizes). I had expected that it goes on with a default note; it doesn't |
| a level 2^24 deep | refusal, the program ends | tried with Lean alone, not as a text |
| number of a part, `EJ` | refusal | tried at 2, 2^32, 2^64 |
| line number that isn't there yet | refusal | `part` (tried) |
| binder kind, `nd` | nothing for the kernel | the binder kind is in the fingerprint; `nd` too |
| `D`: hint | time | it only chooses what is unfolded first |
| `D` `T` `O`: `all` | a name more under the fingerprint, or "missing" | the kernel doesn't use it |
| `D` `T` `O`: kind | refusal, or a true and weaker thing | the kind is in the fingerprint (tried both ways) |
| safety | not taken: always safe | (11) an unsafe one sent as safe is checked as safe |
| `I`: **number of parameters** | **the kernel cuts it to 32 binary digits**: 2^32 + 1 passes as 1 (tried). No falsehood: it then holds 1, everywhere, and so does the fingerprint | but the judge says yes to a text that the kernel didn't take as written. **M1** |
| `I`: names in a block | refusal | the kernel looks for doubles among sorts, members and all recursors, `rec_1` too (eight texts) |
| `I`: positivity, universes, elimination | refusal | tried: one each, and the two ways to get data out of a proposition |
| recursors, rules, `k` | not in the text at all | (8) |
| `A` | refusal | always, whatever the name |
| `Q` | refusal | (9) Lean's library has it, and its four names are refused to others |
| `F` | empties the tables; the *name* isn't used | but `judge.py` counts these lines and says "N files passed": **the text's word for it. M3** |
| `W`, the wanted names | written by `judge.py`; Export writes to the same file, and a false Export could write over them | no harm: `fingerprints.py` looks each name up again and stops if it isn't there |
| what comes after `END` | not read | |
| a text that ends early | refusal | (tried) |

## What it does by itself

- **`put`** is the only place where something of ours comes in (one `addDeclCore`, checking on; the state's `env` is set there and in `fetch`, nowhere else). It refuses every name of Lean's
  library, for all names of a block. That closes the whole of part C at once: *every* constant that the kernel knows by name is in that library (I looked up 37 names, none is absent),
  so nobody else can say what `Nat.add`, `String.ofList` or `Lean.reduceBool` is. Better than a list of such names, since a list can miss one.
- **`fetch`** brings Lean's library through the kernel by Lean's own `replay`. It believes the terms as they lie in Lean's files, notes included. So the library is as good as the download, no better.
  A name that `fetch` doesn't find is passed over; the kernel then refuses what uses it.
- **The walk to the axioms** goes through types and values, theorems and hidden values included (`value? (allowOpaque := true)`), sorts to members, members to sorts.
  A computation rule isn't walked; it has only what its sort has. `clean` marks a constant before it is done, but any bad find ends the whole run.
- **`Lean.reduceBool`**, by which the kernel would run compiled code: its body names the axiom `trustCompiler`, so the walk stops it; and the kernel has no code here: "unknown declaration" (tried).
- **`again`**, the second proof of a theorem: read by the kernel under another name, walked for axioms too (tried: a false one, one with an axiom, one with another statement).
- **`_nested…`**, names that the kernel uses for itself: a text may declare one. The kernel then takes the next free number; one that is used inside a block is refused; one that is used through
  a second definition is treated rightly (tried, recursors looked at).
- **The end.** Wanted names are looked up in the kernel's environment, must be theorems, must not be Lean's.

## Around it, `judge.py`

- Exit code, missing answer: refused. **What Judge.lean prints while it says yes was thrown away.** A Lean `panic!` prints, goes on with a made-up value and ends well. No such place is known in the judge; now any word is a no. **M2**
- **Which Lean?** `lean` is what stands first on the path. With `elan` that is the one of `lean-toolchain`; without it, any. Nothing compared the two: the list's first line is compared with the *file* `lean-toolchain`, not with the program.
  Another version has another kernel, perhaps one with a known hole. **M2** compares.
- Path and variables: cleaned, empty folder, full path of `lean`. Good.
- **What stays**: building the proofs runs their code, on the same machine, before the judge. Code that rewrites Lean's own files in the download, or the machine's Python, isn't noticed (INFERENCE, NOT RUN).
  Against mistakes, and against cheating inside the proof files, the check holds; against somebody who attacks the machine only a second machine helps: copy the *text* there and judge it. The page in the patch says so.
