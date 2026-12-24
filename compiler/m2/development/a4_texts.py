"""Texts that edition 4's reader has to refuse and that no line of editions/E4/tests/starts.jsonl can hold, since they are no JSON or have a line feed inside (E4-a, Text and White space).
python -B a4_texts.py --cmd "./my-evaluator {key} {observer} program-stdin {bytes}"     the command as for editions/E4/tests/run.py; about two seconds
python -B a4_texts.py --writer                                                          the reader of the writer of compiled programs (machine/a1_emit.py)

All texts are made from one document of the set, row-local-read-hold, by one change of its bytes. A text with white space where the page allows it must give the record that the set has for the document.
Every other one must be refused: exit 2, nothing on standard output, and what run.py asks for on standard error. Each text goes to both observers. First two stand-ins show that this test can
fail: one that takes every text, one that refuses every text. Exit 0 only if all is as it must be."""
import argparse
import json
import lzma
from pathlib import Path
import runpy
import shlex
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
SET = HERE.parent / "editions/E4/tests"
NAME, OBSERVERS, MOST = "row-local-read-hold", ("ordinary", "linked-exact"), 8_000_000


def texts(line):
    """[(what, the bytes, are they a document?)]; line: the document without its line feed"""
    def put(old, new, refused=True):
        assert line.count(old) == 1, old
        return line.replace(old, new), not refused
    number = lambda what, digits: (what, *put(b'"x":5', b'"x":' + digits))
    inside = lambda what, new: (what, *put(b'"why"', b'"' + new + b'"'))
    between = lambda what, space, refused: (what, *put(b'"pool":{"x":5}', (b'"pool" : { "x" : 5 }').replace(b" ", space), refused))
    yield from (number("a zero before 5", b"05"), number("two zeros", b"00"), number("-00", b"-00"), number("a plus sign", b"+5"), number("a point and no digit after it", b"5."),
                number("a point and no digit before it", b".5"), number("sixteen as the base", b"0x5"), number("NaN", b"NaN"), number("Infinity", b"Infinity"), number("-Infinity", b"-Infinity"), number("a line between digits", b"5_0"),
                number("nothing where a value is due", b""), number("undefined", b"undefined"), number("a digit that isn't ASCII", "\u0665".encode()), number("a word without quotes", b"x"))
    yield "a zero before the visit of the selection", *put(b'"selection":["d","r",1],"start"', b'"selection":["d","r",01],"start"')
    yield from (inside("a line feed in a string", b"w\nhy"), inside("a tab in a string", b"w\thy"), inside("the byte 0 in a string", b"w\0hy"), inside("the byte 0x1F in a string", b"w\x1fhy"), inside("a string that isn't closed", b'why" ,"'),
                inside("0x80 alone", b"\x80"), inside("0x80 after a whole character", "\u00e9".encode() + b"\x80"), inside("a first byte without the rest", b"\xc3"), inside("two of three bytes", b"\xe2\x82"), inside("three of four bytes", b"\xf0\x9f\x98"),
                inside("a slash in two bytes", b"\xc0\xaf"), inside("a slash in three bytes", b"\xe0\x80\xaf"), inside("U+FFFF in four bytes", b"\xf0\x8f\xbf\xbf"), inside("half of a pair, U+D800", b"\xed\xa0\x80"), inside("half of a pair, U+DFFF", b"\xed\xbf\xbf"),
                inside("U+110000", b"\xf4\x90\x80\x80"), inside("the byte 0xF5", b"\xf5\x80\x80\x80"), inside("the byte 0xFF", b"\xff"), inside("Latin-1", b"\xe9"))
    yield from (between("spaces between the tokens", b" ", False), between("tabs", b"\t", False), between("line feeds", b"\n", False), between("CR and LF", b"\r\n", False), between("a form feed", b"\f", True), between("a vertical tab", b"\v", True),
                between("the byte 0", b"\0", True), between("a space of two bytes, U+00A0", "\u00a0".encode(), True), between("U+2028", "\u2028".encode(), True), between("the mark U+FEFF inside", "\ufeff".encode(), True))
    yield "white space before and after", b" \t\r\n" + line + b" \t\r\n\n", True
    yield from (("a comma after the last member", *put(b'"x":5}', b'"x":5,}')), ("a comma after the last item", *put(b'"offered":["h"]', b'"offered":["h",]')), ("a comma missing", *put(b'"offered":["h"],', b'"offered":["h"]')),
                ("single quotes", *put(b'"P"', b"'P'")), ("a comment", *put(b'"pool":', b'/* */"pool":')), ("a name without quotes", *put(b'"pool":', b"pool:")))
    yield from (("nothing at all", b"", False), ("white space alone", b" \n", False), ("the last brace is missing", line[:-1], False), ("one brace too many", line + b"}", False), ("two documents", line + b"\n" + line, False), ("a word after the document", line + b" x", False),
                ("a list around the document", b"[" + line + b"]", False), ("a number", b"5", False), ("null", b"null", False), ("UTF-16", line.decode().encode("utf-16"), False))
    yield f"{MOST:,} bytes, its line feed included", line + b" " * (MOST - len(line) - 1), True
    yield f"{MOST + 1:,} bytes", line + b" " * (MOST - len(line)), False


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--cmd")
    parser.add_argument("--writer", action="store_true")
    parser.add_argument("--seconds", type=float, default=30)
    args = parser.parse_args()
    if bool(args.cmd) == args.writer:
        parser.error("either --cmd or --writer")
    runner = runpy.run_path(str(SET / "run.py"))
    judge, wrong = runner["judge"], runner["whole"](str(SET))
    if wrong:
        raise SystemExit("editions/E4/tests isn't whole: " + "; ".join(wrong[:5]))
    line = next(x for x in (SET / "starts.jsonl").read_bytes().split(b"\n") if b'"start":"%s"' % NAME.encode() in x)
    with lzma.open(SET / "records.jsonl.xz", "rt", encoding="utf-8", newline="\n") as f:
        record = {o: t.encode() for n, o, t in map(json.loads, f) if n == NAME}
    due = {(o, True): (int(e), int(b), h) for n, o, e, b, h in (y.split("\t") for y in (SET / "expected.tsv").read_text(encoding="utf-8").splitlines()[1:]) if n == NAME}
    due.update({(o, False): (2, 0, "") for o in OBSERVERS})
    key = "/".join(json.loads(line)[x] for x in ("batch", "start"))

    def program(data, observer):
        with tempfile.TemporaryDirectory() as folder:
            file = Path(folder) / "start.json"
            if "{file}" in args.cmd:
                file.write_bytes(data)
            command = shlex.split(args.cmd)
            for k, v in {"{observer}": observer, "{key}": key, "{bytes}": str(len(data)), "{file}": str(file)}.items():
                command = [c.replace(k, v) for c in command]
            try:
                p = subprocess.run(command, input=data, capture_output=True, timeout=args.seconds)
            except subprocess.TimeoutExpired:
                return None, b"", b""
            return p.returncode, p.stdout, p.stderr

    def writer(data, observer):
        try:
            emit.prepare(data, observer)
        except ValueError as why:
            return 2, b"", b"refused: " + str(why).encode()
        except (KeyError, IndexError, TypeError) as why:  # it broke off: no program comes of it, but that is no refusal in words
            return 1, b"", type(why).__name__.encode()
        return 0, record[observer], b""

    if args.writer:
        sys.path[:0] = [str(HERE.parent / "machine"), str(HERE.parent)]
        import a1_emit as emit
    cases = list(texts(line))
    if len({x for _, x, _ in cases}) != len(cases):
        raise SystemExit("two of the texts are the same")

    def failures(ask):
        for what, data, right in cases:
            for observer in OBSERVERS:
                word, why = judge(due[observer, right], *ask(data + (b"\n" if data else b""), observer))
                if word != "match":
                    yield what, observer, word, why

    allowed = sum(right for _, _, right in cases)
    taken, refused = len(list(failures(lambda data, o: (0, record[o], b"")))), len(list(failures(lambda data, o: (2, b"", b"refused: no"))))
    if (taken, refused) != (2 * (len(cases) - allowed), 2 * allowed) or not taken or not refused:
        raise SystemExit("the stand-ins aren't told apart: this test can't be trusted")
    failed = list(failures(writer if args.writer else program))
    print("".join(f"{word}: {what}, {observer}: {why}\n" for what, observer, word, why in failed), end="")
    print(f"{len(cases)} texts, {allowed} of them with white space that is allowed: {2 * len(cases) - len(failed)} of {2 * len(cases)} runs as they must be")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
