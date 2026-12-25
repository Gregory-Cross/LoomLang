# 1. Run it

*How do I get something to run?*

There are two ways. The first takes a minute and needs only a browser. The second builds the reference evaluator, which decides together with the edition's rules what a program means. It needs Linux.

## In the browser, on any system

1. Get the files. With git: `git clone https://github.com/Gregory-Cross/LoomLang`. Without git: on the [project page](https://github.com/Gregory-Cross/LoomLang), press **Code**, then **Download ZIP**, and unpack the whole ZIP: the page needs the other files of its folder.
2. Open the file `playground/index.html` in a browser. It works from your disk and asks nothing of the network.
3. Under *Example*, choose "2. Adding two numbers". Press **Forward** until the end.

You see x + 2 computed for x = 5. Each step takes its price from two allowances: **work** pays for effort, **construction** pays for new values. Then choose example 3, the same program with less work. It stops before the addition, and says so.

To run a file of your own, open "Start document (JSON)" on the same page and choose your file beside **Open a file**. Take [first.json](first.json) as a trial: it is the same x + 2.

The playground is an outside contribution and a second evaluator, for looking and learning. ⟦1&!2⟧It runs edition 3 and refuses a file with the profile `a4-pair`, which is [edition 4](SHEET.md#edition-4-seven-more-operations): run that on Linux. ⟦/⟧⟦2⟧It runs edition 3 and [edition 4](SHEET.md#edition-4-seven-more-operations), and names the edition of each file; examples 18 and 19 are of edition 4. If it says "Not finished", the page met a limit of its own: no allowance ran out, and the evaluator on Linux may get further. ⟦/⟧It shows the steps but doesn't write [records](RECORD.md). If the two disagree, check the edition's rules and report the difference.

## The reference evaluator, on Linux

You need git, Python 3.10 or later, GCC and OCaml 4.14 or later. On Ubuntu or Debian:

```sh
sudo apt-get update
sudo apt-get install git python3 gcc ocaml
```

If none of them is there yet, this downloads about 250 MB. Run `ocamlopt -version` and check for 4.14 or later before building. If you get 4.13, you're outside the versions covered by these instructions.

Then, in a folder where you can create new ones:

```sh
git clone https://github.com/Gregory-Cross/LoomLang
cd LoomLang
python3 reference/ocaml/linux-quickstart.py ../loom-linux build
python3 reference/ocaml/linux-quickstart.py ../loom-linux run docs/start/first.json
```

`build` puts the evaluator into the new folder `loom-linux`, beside the clone. `run` takes any start document, and ends here with:

```text
Result: 7
Paid in all: 36 work and 3 construction.
```

The line after that says where the record of the run is. The next run replaces it, so copy a record that you want to keep, or make a [run sheet](RUN-SHEET.md), which records the program file fingerprint observed before and after the run. If your file breaks a rule, nothing is run. After `Refused:` the old record stays; after `Refused before the run:` a report of one line takes its place.

This isn't the authors' own build, which needs their exact Windows tools ([evaluator's README](../../reference/ocaml/README.md)). You can check that it writes the same records, byte for byte, on the 13 sets of test runs in this repository:

```sh
python3 reference/ocaml/linux-quickstart.py ../loom-linux suites
```

Expect 13 lines that end in `PASS`. Each gives the name of a set, its number of runs (936 in all), the size and fingerprint (SHA-256) of the records, and the time. Ten of the runs must be refused, and the script checks that they are. It takes a few seconds.

Tried on Ubuntu 24.04 only, from an empty system. On Windows and macOS, use the browser. On Windows the script can't start. For macOS it was only read, never run: `brew install git python ocaml` should bring the tools, but macOS may refuse the memory limit that the script sets.

## A program worth running

Do these equations have a solution in fractions?

```text
 x + 2y + 3z = 1
4x + 5y + 6z = 1
7x + 8y + 9z = 2
```

Somebody says no, and gives you the numbers 1, −2, 1. Multiply the equations by them and add. Each unknown disappears on the left, and the right side is 1 − 2 + 2 = 1. A solution would make 0 equal to 1, so there is none. Any other number than 0 on the right would do as well. The three numbers are a *certificate*. You can find such numbers by elimination whenever a system has no solution. To check them takes only a few products and sums, and you needn't trust whoever found them.

[no-solution.json](no-solution.json) holds these equations, the certificate and a Loom program that does the check. Run it either way. In the browser, press **To the end**. The answer is `contradiction.0(⟨⟩)`: the certificate is right, so there is no solution. It costs 6682 work and 455 construction.

Now find the line `"multipliers"` in the file, change the last `"+1"` to `"+2"`, and run it again. The answer is `truth.0(⟨⟩)`, which means *false*: the certificate is rejected. That says nothing about the equations, which still have no solution. The program has been tested, not proved.

⟦24⟧[Program 24 of the shelf](../../examples/24-linear-inequalities/README.md) answers the same question in edition 4, for inequalities too. There it is easier to ask about your own equations: you type them as rows of numbers, a script finds the certificate, and it is proved that the program's yes is right, by the written rules.

⟦/⟧<details><summary>Your own equations</summary>

Change only the pool, and keep the numbers from `zero` to `five`, `empty`, `none`, `true`, `false`, `solution` and `contradiction`: the program itself uses them. Don't write a value twice; use the name it has.

- `"system and certificate"` holds the number of equations, the number of unknowns, the left sides, the right sides and the certificate.
- The two counts are plain numbers. The numbers in the left sides, in the right sides and among the multipliers have a sign: `["case", "signed", 2, 0, "two"]` is 2, and with 1 in place of 0 it is −2. Zero is `["case", "signed", 2, 0, "zero"]`. Multiply fractions away first.
- To claim that there is a solution, use `["case", "certificate", 2, 0, "found"]`, where `found` is a tuple of two entries: first the common denominator, a plain number above 0, then a tuple of the numerators, with signs. If it is right, the answer is `solution.0(⟨⟩)`.

`truth.0(⟨⟩)` or `option.0(⟨⟩)` can also mean that the input has the wrong shape.

</details>

Next: ⟦!7⟧[write a program of your own](WRITE.md).⟦/⟧⟦7⟧[write a program of your own](WRITE.md). For long runs: [compile a program on Linux](COMPILE.md).⟦/⟧
