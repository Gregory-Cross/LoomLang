# 1. Run it

*How do I get something to run?*

There are two routes. The browser is for looking and learning. On Linux, the reference evaluator and the edition’s rules are the standard against which its behavior is compared. The new value-name rules are described here, but this build has not been rerun against their implementation.

## In the browser, on any system

1. Get the files. With git: `git clone https://github.com/Gregory-Cross/LoomLang`. Without git: on the [project page](https://github.com/Gregory-Cross/LoomLang), press **Code**, then **Download ZIP**, and unpack it.
2. Open the file `playground/index.html` in a browser. The earlier tested playground runs worked from disk without network requests. This was not rechecked on the current revision.
3. Under *Example*, choose "2. Adding two numbers". Press **Forward** until the end.

You see x + 2 computed for x = 5. Each step takes its price from two allowances: **work** pays for effort, **construction** pays for new values. Then choose example 3, the same program with less work. It stops before the addition, and says so.

To run a file of your own, open "Start document (JSON)" on the same page and press **Open a file**. Take [first.json](first.json) as a trial: it is the same x + 2.

The playground is an outside contribution and a second evaluator, for looking and learning. It doesn't write records. A difference is a fault to investigate against the edition’s rules and reference evaluator, not evidence that either alternative is automatically correct.

## The reference evaluator, on Linux

For the Linux quickstart used in earlier tests you needed git, Python 3.10 or later, GCC and OCaml 4.14 or later. On Ubuntu the packages were git, python3, gcc and ocaml. Install them via your system package manager if needed. This dependency list and the commands below still await a fresh build of the current revision.

Once these pages and the helper are published in the checkout, in a folder where you can create new ones:

```sh
git clone https://github.com/Gregory-Cross/LoomLang
cd LoomLang
python3 reference/ocaml/linux-quickstart.py ../loom-linux build
python3 reference/ocaml/linux-quickstart.py ../loom-linux run docs/start/first.json
```

The helper is intended to build the evaluator into a new folder loom-linux, beside the clone. For this start the edition’s rules predict the following result and payment (the previous evaluator produced these; new implementation not rerun):

```text
Result: 7
Paid in all: 36 work and 3 construction.
```

The line after that says where the record of the run is. A completed attempt, including a single refusal before entry, replaces it. A tool error, timeout or signal leaves the previous record alone. Copy records you want to keep, and check that the record belongs to your new attempt.

This isn't the authors' own build, which needs their exact Windows tools ([evaluator's README](../../reference/ocaml/README.md)). The helper has a suite check against the reference runner’s bound records. If using the current checkout, its own source and receipts govern expected fingerprints:

```sh
python3 reference/ocaml/linux-quickstart.py ../loom-linux suites
```

The earlier Linux test reported 13 PASS lines, 904 runs in total. The current suite inventory, record fingerprints and time have not been rechecked after the name change. A failure is not agreement and should not be ignored.

Earlier tests used Ubuntu 24.04. On Windows and macOS, the browser route avoids the Linux build; it has not been tested on those systems for this revision. The repository’s separate pinned Windows reference build requires the recorded OCaml/MinGW distribution; desktop OCaml alone is not enough.

## A program worth running

Do these equations have a solution in fractions?

```text
 x + 2y + 3z = 1
4x + 5y + 6z = 1
7x + 8y + 9z = 2
```

Somebody says no, and gives you the numbers 1, −2, 1. Multiply the equations by them and add. Each unknown disappears on the left, and the right side is 1 − 2 + 2 = 1. A solution would make 0 equal to 1, so there is none. Any other number than 0 on the right would do as well. The three numbers are a *certificate*. You can find such numbers by elimination whenever a system has no solution. To check them takes only a few products and sums, and you needn't trust whoever found them.

[no-solution.json](no-solution.json) holds these equations, the certificate and a Loom program that does the check. Run it either way. In the browser, press **To the end**. The earlier evaluator returned contradiction.0(⟨⟩), with 6682 work and 455 construction, and the arithmetic above independently shows why the certificate is right. The current edition preserves these prices and returned contents by its naming rule, but its implementation was not rerun here.

Now find the line `"multipliers"` in the file, change the last `"+1"` to `"+2"`, and run it again. The earlier evaluator returned truth.0(⟨⟩): the edited certificate is rejected. This current implementation result has not been rerun. That says nothing about the equations, which still have no solution. The program has been tested, not proved.

<details><summary>Your own equations</summary>

Change only the pool, and keep the numbers from `zero` to `five`, `empty`, `none`, `true`, `false`, `solution` and `contradiction`: the program itself uses them. Don't write a value twice; use the name it has.

- `"system and certificate"` holds the number of equations, the number of unknowns, the left sides, the right sides and the certificate.
- Each number in them has a sign: `["case", "signed", 2, 0, "two"]` is 2, and with 1 in place of 0 it is −2. Zero is `["case", "signed", 2, 0, "zero"]`. Multiply fractions away first.
- To claim that there is a solution, use `["case", "certificate", 2, 0, "found"]`, where `found` is a tuple of two entries: first the common denominator, a plain number above 0, then a tuple of the numerators, with signs. If it is right, the answer is `solution.0(⟨⟩)`.

`truth.0(⟨⟩)` or `option.0(⟨⟩)` can also mean that the input has the wrong shape.

</details>

Next: [write a program of your own](WRITE.md).
