"""How the command ends when not the start is at fault, but something around it.

    python3 -B command.py

Only this evaluator runs here. The other scripts test what it says about a start.
"""

import resource
import subprocess
import sys
import tempfile
from pathlib import Path

from evaluators import RUST, canonical
from small_cases import plain, start

# This calls itself until the work is spent. Its record has 74 million bytes, more than 64 MiB.
ENDLESS = start({"d": plain(["p"], "c", c=["call", "d", ["a"]], a=["local", "d.p"])}, grant=(40_000, 0))


def call(arguments, source, target=subprocess.PIPE, memory=None):
    """Runs the command with a file as standard input, and with this many MiB of address space. Gives
    the exit code, the output and the message."""
    def limit():
        if memory:
            resource.setrlimit(resource.RLIMIT_AS, (memory << 20, memory << 20))

    with open(source, "rb") as file:
        run = subprocess.run([RUST, *arguments], stdin=file, stdout=target, stderr=subprocess.PIPE, preexec_fn=limit)
    return run.returncode, run.stdout, run.stderr.decode()


def record(document):
    """The arguments that ask for the record of a document."""
    return ["any/key", "ordinary", "program-stdin", str(len(document))]


def cases(folder):
    """Gives each case with what is found and what is wanted."""
    small, endless = folder / "small.json", folder / "endless.json"
    small.write_bytes(canonical(start()))
    for what, arguments in ("an answer", []), ("a record", record(canonical(start()))):
        for where, target, mode in (("that is only open for reading", "/dev/null", "rb"), ("on a full disk", "/dev/full", "wb")):
            with open(target, mode) as file:
                code, _, message = call(arguments, small, file)
            yield f"{what} for an output {where}", (code, message != ""), (1, True)

    count = len(canonical(start()))
    form = ["any/key", "ordinary", "program-stdin"]
    for bytes, words in (
        (count - 1, f"more than {count - 1} bytes on standard input"),
        (count + 1, f"{count} bytes on standard input, not {count + 1}"),
        *((other, f'BYTES has to be a plain number below 2^64, not "{other}"')
          for other in (f"0{count}", f"+{count}", f"-{count}", f"{count}.0", "abc", "", 2**64)),
    ):
        yield f"{count} bytes, and BYTES is {bytes}", call([*form, str(bytes)], small), (2, b"", words + "\n")
    yield "an input without end, and BYTES is 100", call([*form, "100"], "/dev/zero", memory=50), (
        2, b"", "more than 100 bytes on standard input\n")

    endless.write_bytes(canonical(ENDLESS))
    form = record(canonical(ENDLESS))
    code, whole, message = call(form, endless)
    yield "a long record", (code, len(whole) > 64 << 20, message), (0, True, "")
    yield "the same without room for it", call(form, endless, memory=50), (
        3, b"", "no record: there is not enough memory for it\n")
    # It needs little more than its own size: 71 MiB, not the 128 of a list that has doubled.
    yield "the same with room for it once", call(form, endless, memory=100), (0, whole, "")


def main():
    count = faults = 0
    with tempfile.TemporaryDirectory() as folder:
        for title, found, wanted in cases(Path(folder)):
            count, faults = count + 1, faults + (found != wanted)
            print(f"{'pass' if found == wanted else 'FAIL'}  {title}")
            if found != wanted:
                print(*(f"      {name:6} {str(it)[:300]}" for name, it in (("found", found), ("wanted", wanted))), sep="\n")
    print(f"{count} cases, {faults} failed")
    sys.exit(1 if faults or not count else 0)


if __name__ == "__main__":
    main()
