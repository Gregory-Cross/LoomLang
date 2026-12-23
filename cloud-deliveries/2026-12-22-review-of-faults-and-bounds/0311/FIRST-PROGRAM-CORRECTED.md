# Your first Loom program

Loom is an unfinished research language for exact computations. A run gives more than an answer:
it gives a record of every step and of what each step cost, so that someone else can check it.
You give a run two allowances. **Work** pays for effort: looking something up, calling, adding.
**Construction** pays for the values that a step makes; a number costs its count of binary digits.
Both are counted by fixed rules. They are not seconds or bytes of memory. When a step costs more than is left, the run stops there.
Loom has no written syntax yet. You write a program as a JSON document.

What you need: for section 1 a browser. For the rest Linux with Git, GCC, Python 3.12 or later and OCaml 4.14.1,
and about 200 MB of disk. Windows and macOS: section 1 only (the rest was NOT RUN there).

## 1. See it run first (a few minutes, nothing to install)

```sh
git clone https://github.com/Gregory-Cross/LoomLang.git
```

Without Git: on <https://github.com/Gregory-Cross/LoomLang> press Code, then Download ZIP, and unpack it.
Open `LoomLang/playground/index.html` in your browser. Example 1 is already there; press Forward until the result comes.
Then choose example 3, "Running out of work".
The playground is a second program that follows the same rules. Where it differs from the reference evaluator below, that one decides.

## 2. The smallest program

A start document holds a program, its input and its allowances. This is [programs/hello.json](programs/hello.json).
You can paste it into the playground: open "Start document", replace the text, press "Run this document".

```json
{
  "batch": "first",
  "start": "hello",
  "context": {"admission":"demo","admission_map":"map","build":"tutorial","descriptors":{"canonical":"E3","hash":"tutorial","profile":"a3a-pair"},"export":"b","program":"hello","schedule":"no-external-interruption","scope":"serial-root"},
  "pool": {"two":2},
  "admissions": {"offer":"two"},
  "offered": ["offer"],
  "grant": {"W":2,"C":0},
  "declarations": [],
  "program": {"entry":"d","definitions":{"d":{"parameters":["x"],"root":"read","sites":{"read":["local","d.x"]}}}},
  "selection": ["d","read",1],
  "builtin_pool": []
}
```

The parts that matter today:
- **pool**: values with names. Here "two" is the number 2.
- **offered**, **admissions**: which value goes in. offered says "offer", admissions says offer is "two", the pool says "two" is 2.
- **grant**: the allowances, two units of work (W) and no construction (C).
- **program**: one function d with one parameter x. Each expression in it has a name of its own and is called a **site**.
  The only site is "read". ["local","d.x"] reads the parameter x of d. "root" names the site that gives the function's answer.

The parts to copy as they are:
- **batch** and **start** name this run. In **context**, the profile a3a-pair chooses the set of prices and operations; the rest are labels and fixed settings.
- **selection** picks one step for a closer look: in d, the site read, the first time it is reached (visit 1).
- **declarations** (choices of your own, see section 6) and **builtin_pool** may be empty.

## 3. Get the reference evaluator

This is the small program that decides what a Loom program means. On Ubuntu 24.04 the packages are:

```sh
sudo apt install git gcc python3 ocaml-nox
ocamlopt -version
```

The second line must print 4.14.1. If your system has another version, section 9 says how to build this one.
Work in the folder where you ran `git clone` (section 1; the ZIP isn't enough here). Use one terminal for all that follows, since it keeps the names set here.

```sh
BASE="$PWD"
git -C LoomLang archive d792b867b08b381315fa38de1f5d9bf52577144b dot-deliveries/2026-12-22-DOT-0311-YOUR-FIRST-LOOM-PROGRAM | tar -xf -
git -C LoomLang archive 53f1845667a9658a2554350943732c97b142c5a7 dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE | tar -xf -
TUTORIAL="$BASE/dot-deliveries/2026-12-22-DOT-0311-YOUR-FIRST-LOOM-PROGRAM"
PACKET="$BASE/dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE"
python3 -B "$PACKET/evaluator/prepare.py" --git-dir "$BASE/LoomLang/.git" --out "$BASE/prepared"
bash "$PACKET/evaluator/build.sh" "$BASE/prepared" /usr "$BASE/build" "$BASE/build.lock"
EVALUATOR="$BASE/build/evaluator"
LOCK="$BASE/build.lock"
```

`prepare.py` prints "245 public dependency files verified or bound at PIN; 18 regular staged source locks match."
`build.sh` prints nothing when all is well, and takes a few seconds. /usr is where the system keeps OCaml.
LOCK is a file that keeps two runs from going at once.

## 4. Run it and read the record

```sh
cd "$TUTORIAL"
python3 -B replay.py "$EVALUATOR" hello --lock "$LOCK" --out hello-run
```

```text
hello ordinary: paid (2, 0); 2 commits; {"later_readable_state":{},"public_actions":[],"result":2}; MATCH
hello linked-exact: paid (2, 0); 2 commits; {"available":[0,0],"later_readable_state":{},"public_actions":[],"result":2,"selected_debit":[1,0]}; MATCH
2/2 exact capture identities and summaries agree
```

Pairs are always (work, construction). A **commit** is a step that was paid and took effect. Here there are two:
entering d costs (1,0) and reading x costs (1,0). The result is 2.
There are two lines because a run can be reported to two **observers**. "ordinary" sees the outcome only.
"linked-exact" sees also what the selected step paid (selected_debit) and what was left after it (available).
later_readable_state and public_actions are empty in every program of this page. MATCH means: byte for byte the record that the author got.

hello-run/hello-linked-exact.jsonl is the whole record, one line for each step and a last line for the outcome. In the line of the read look for
event_debit [1,0], what this step paid; committed_pair [2,0], paid in all so far; settled [0,0], what is left.
The --out folder must be new each time. If it exists you get FileExistsError: choose another name.

## 5. Spend too little

[programs/cut.json](programs/cut.json) is hello with one unit of work.

```sh
python3 -B replay.py "$EVALUATOR" cut --lock "$LOCK" --out cut-run
```

```text
cut ordinary: paid (1, 0); 1 commits; {"later_readable_state":{},"public_actions":[],"stop":{"axis":"work"}}; MATCH
cut linked-exact: paid (1, 0); 1 commits; {"available":[0,0],"later_readable_state":{},"public_actions":[],"selected_debit":[0,0],"stop":{"axis":"work"}}; MATCH
2/2 exact capture identities and summaries agree
```

There is no result. This is a stop, not a crash: entering was paid and stays paid, the read was not paid and did not happen.
In the record the read has event_debit [0,0] and deficits [1,0], what was missing.

Now make the edit yourself, on a copy (replay.py accepts only the files as delivered):

```sh
cp programs/hello.json hello-edit.json
```

Change "W":2 to "W":1 in hello-edit.json and run it:

```sh
python3 -B practice.py "$EVALUATOR" hello-edit.json --lock "$LOCK" --out practice-1
```

```text
{"available":[0,0],"later_readable_state":{},"public_actions":[],"selected_debit":[0,0],"stop":{"axis":"work"}}
Practice result only (no expected hash comparison).
```

If you made a mistake:

| What you did | What you see | Meaning |
|---|---|---|
| a comma is missing | a long Python message; its last line is `Expecting ',' delimiter: line 6 column 3` | not JSON; look just before that place |
| "W":"2" | `not complete: exit=2, diagnostic=program: expected a natural at /grant/W` | the document is wrong at the place after "at" |
| "too" in place of "two" in admissions | `... admission to an unknown pool reference too at /admissions/offer` | no value of that name in the pool |
| C left out of grant, a wrong name in offered, a wrong site in selection | `not a whole record` | the run was refused before its first step. The reason is after "cause" in practice-1/record.jsonl: missing-required-grant, unadmitted-handle, unknown-occurrence |
| the same --out again | `FileExistsError` | choose another name, such as practice-2 |

## 6. Add three numbers

[programs/list-add.json](programs/list-add.json) has as its input the tuple (a list of fixed length) 1, 2, 3.
["get","xs0","ix0"] picks one entry: the site xs0 gives the tuple, the site ix0 the position, counted from zero.
["prim","add",["get0","get1"]] adds what two sites give. A second add adds the third entry.

```sh
python3 -B replay.py "$EVALUATOR" list-add --lock "$LOCK" --out list-run
```

```text
list-add linked-exact: paid (74, 5); 12 commits; {"available":[0,0],"later_readable_state":{},"public_actions":[],"result":6,"selected_debit":[29,3]}; MATCH
```

From here on the page shows one of the lines printed. The prices come from the table in part E3-b of the
[edition](https://github.com/Gregory-Cross/LoomLang/blob/e674e4593585ad6bb6077faea7a2de9600e10587/compiler/m2/editions/E3/EDITION.md). Write bits(n) for the number of binary digits of n; bits(0) = 1.
- Reading a parameter or a constant of the program: 1 work.
- get: 2 + bits(position), beside the reads of the tuple and the position.
- add, for numbers of a and b digits, with m the larger of a and b and p = bits(2(a+b+2)):
  work a + b + (m+1) + 4p + 2(m+1), construction bits(sum). An add pays for the working space it needs, so it costs far more than a read.

| Part | Work | Construction |
|---|---:|---:|
| Enter d | 1 | 0 |
| Three times get with its two reads: (3+2), (3+2), (4+2) | 16 | 0 |
| 1+2: a=1, b=2, m=2, p=4, so 3 + 3 + 16 + 6 | 28 | 2 |
| 3+3: a=2, b=2, m=2, p=4, so 4 + 3 + 16 + 6 | 29 | 3 |
| Total | 74 | 5 |

**Try it.** Copy the file, change "three": 3 to "three": 10, and work out the grant that is just enough. Run it with your grant, then with one unit less.
Answer: 3+10 has a=2, b=4, m=4, p=5, so 6 + 5 + 20 + 10 = 41 work and 4 construction. In all W 86, C 6; the result is 13.

## 7. A function by rules

Some values say which of several cases they are. The built-in choice "option" has case 0, "nothing", and case 1, "this value".
In the pool, ["case","option",2,1,"two"] is: option, which has 2 cases, case 1, holding "two". It is printed option.1(2).
Nothing is option.0(⟨⟩), where ⟨⟩ is the empty tuple.

In [programs/rules.json](programs/rules.json) the function f has two **rules** instead of a root. A rule has a pattern for each parameter and a body. The first rule whose patterns fit is used.
- ["con","option",1,[["var","y"]]] fits option.1 and calls what it holds y. The body gives y.
- ["var","z"] fits everything. The body gives 0.

Rules, and the case_of of the next section, need the profile a3b-pair. Choosing a rule costs nothing extra.

```sh
python3 -B replay.py "$EVALUATOR" rules --lock "$LOCK" --out rules-run
python3 -B replay.py "$EVALUATOR" rules-fallback --lock "$LOCK" --out fallback-run
```

```text
rules ordinary: paid (4, 0); 4 commits; {"later_readable_state":{},"public_actions":[],"result":2}; MATCH
rules-fallback ordinary: paid (4, 0); 4 commits; {"later_readable_state":{},"public_actions":[],"result":0}; MATCH
```

[programs/rules-fallback.json](programs/rules-fallback.json) puts in option.0(⟨⟩), so the second rule is used.
The four units: enter d, read the argument, call f, read in the body.

## 8. A small search

[programs/search.json](programs/search.json) looks for a number n with n+n = 6, from n = 0 up.
f compares n+n with the target. The comparison gives order.0 (less), order.1 (equal) or order.2 (greater), and case_of goes on with the site written for that case:
less: call f again with n+1. Greater: give option.0(⟨⟩), nothing found. Equal: give the pair of n and a second comparison of n+n with the target.
That second comparison is the same computation done again, so that the answer shows it; it isn't a proof by other means.

```sh
python3 -B replay.py "$EVALUATOR" search --lock "$LOCK" --out search-run
python3 -B replay.py "$EVALUATOR" search-odd --lock "$LOCK" --out odd-run
```

```text
search ordinary: paid (406, 30); 46 commits; {"later_readable_state":{},"public_actions":[],"result":"⟨3,order.1(⟨⟩)⟩"}; MATCH
search-odd ordinary: paid (332, 22); 40 commits; {"later_readable_state":{},"public_actions":[],"result":"option.0(⟨⟩)"}; MATCH
```

Read the first result as: n is 3, and 3+3 compared with 6 is "equal".
[programs/search-odd.json](programs/search-odd.json) has the target 5: n+n goes from 4 to 6, so there is no such n.
A search that never ended would stop when its allowance, here (500, 50), is used up.

You have now run all seven programs. `all` in place of a name runs them again in one go and ends with "14/14 exact capture identities and summaries agree".
A changed record prints DIFF and the command ends with exit code 1. MATCH says that your record equals the author's. It does not say that the evaluator is right.

## 9. If you have no OCaml 4.14.1

`bash "$PACKET/install-tools.sh" "$BASE/tools"` downloads and builds OCaml in that new folder (it needs curl, make, and a command named `python`).
It also builds GMP, m4 and Zarith, which this page does not use. All of it took about 7 minutes in that packet's own log and can take much longer on a slower machine. It writes to tools/tools-build.log and shows nothing meanwhile.
Then use "$BASE/tools/prefix" in place of /usr in section 3. If a download fails, delete the tools folder before you try again.

Windows: [reference/ocaml/README.md](https://github.com/Gregory-Cross/LoomLang/blob/e674e4593585ad6bb6077faea7a2de9600e10587/reference/ocaml/README.md#build-and-run) builds the evaluator with one recorded OCaml 5.5.2 distribution. The scripts of this page run on Linux only.

## 10. Where to go next

- The other examples of the playground, each with an explanation.
- The [document format](https://github.com/Gregory-Cross/LoomLang/blob/e674e4593585ad6bb6077faea7a2de9600e10587/reference/ocaml/PROGRAM-INPUT.md), and the edition linked in section 6. Both are precise and hard to read.
- [Ten first tasks](https://github.com/Gregory-Cross/LoomLang/tree/dot/0300-ten-tasks-for-newcomers/dot-deliveries/2026-12-22-DOT-0300-TEN-TASKS-FOR-NEWCOMERS), draft ideas for those who want to help.
