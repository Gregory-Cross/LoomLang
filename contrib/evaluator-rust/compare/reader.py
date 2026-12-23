"""Texts for the JSON reader. Both evaluators have to refuse the same byte and name the same place.

    LOOM_REFERENCE=PATH python3 -B reader.py [TEXTS] [FIRST SEED]

PROGRAM-INPUT.md fixes that byte and its JSON Pointer. The first cases follow its sentences, and their
answers are written here. The other texts are small random JSON with a few changes. They are counted
by the message of this evaluator, and every message that its reader has must occur.
"""

import json
import random
import re
import sys
from collections import Counter
from multiprocessing import Pool

from evaluators import CRATE, RUST, execute, reference, rust

# The sign ^ marks the byte that is refused, or the end when more was needed.
CASES = {
    "the first byte after which no suffix could help": [
        ("^x", ""), ("[^x", "/0"), ("[1^x]", "/0"), ("[nul^x]", "/0"), ("[n^", "/0"), ("[null^x]", "/0"),
        ("[^true]", "/0"), ("[^-1]", "/0"), ("[^+1]", "/0"), ("[0^1]", "/0"), ("[1^.5]", "/0"), ("[1^e3]", "/0"),
        ('["a^\\n"]', "/0"), ('["a^\t"]', "/0"), ("^\ufeff[]", ""), ("[1,^\u00a02]", "/1"), ("^'a'", ""),
        ('[1 ^1,"', "/0"), ("[^\v1]", "/0"), ("^]", ""), ("[^,1]", "/0"), ("[^:", "/0"),
    ],
    "the same inside a character": [
        (b'["^\xff"]', "/0"), (b'["a^\x80"]', "/0"), (b'["^\xc0\x80"]', "/0"), (b'["^\xc1\xbf"]', "/0"),
        (b'["\xc3^"]', "/0"), (b'["\xc3\xa9^\xa9"]', "/0"), (b'["\xe0^\x9f\x80"]', "/0"),
        (b'["\xe2\x9f^\xc3\xa9"]', "/0"), (b'["\xed^\xa0\x80"]', "/0"), (b'["\xf0^\x8f\x80\x80"]', "/0"),
        (b'["\xf0\x9f\x98^x"]', "/0"), (b'["\xf4^\x90\x80\x80"]', "/0"), (b'["^\xf5\x80\x80\x80"]', "/0"),
        (b'{"a":1,"\xc3^\xff":2}', ""), (b'[1 ^1,"\xff"]', "/0"), (b"[^\xc3\xa9]", "/0"), (b"[1]^\xff", ""),
        (b'["^\n\xff"]', "/0"),
    ],
    "the end offset if the input ended too soon": [
        ("^", ""), (" \n^", ""), ("[^", "/0"), ("[1^", "/0"), ("[12 ^", "/0"), ("[1, ^", "/1"), ('["a^', "/0"),
        ("[nul^", "/0"), ("{^", ""), ('{"a^', ""), ('{"a"^', "/a"), ('{"a":^', "/a"), ('{"a":1^', "/a"), ('{"a":1,^', ""),
        (b'["\xe2\x9f^', "/0"), (b'{"a":{"\xf0^', "/a"),
    ],
    "the bytes are counted, not the characters": [('{"é⟨":^x', "/é⟨"), ('["é", ^x', "/1")],
    "before a member name closes: the object": [
        ("{^x", ""), ("{^1:1}", ""), ("{^,", ""), ('{"a":{^]', "/a"), ('{"a":[0,{^null', "/a/1"), ('{"a":1,^}', ""),
        ('{"a":{"b":1,"c^\\', "/a"),
    ],
    "the closing quote of a repeated name: the repeated child": [
        ('{"a":1,"a^":2}', "/a"), ('{"a":1,"a^"', "/a"), ('{"a":[{"b":1,"c":2,"b^":x', "/a/0/b"),
        ('{"":1,"^":2}', "/"), ('{"a":{"a":1},"b":{"a":1},"b^":1}', "/b"),
    ],
    "a missing colon or value: the pending child": [
        ('{"a"^}', "/a"), ('{"a" ^1', "/a"), ('{"a":^}', "/a"), ('{"a":1,"b":^,', "/b"), ('{"a":[1,{"b"^,', "/a/1/b"),
    ],
    "a bad delimiter: the completed child": [
        ("[1^}", "/0"), ('{"a":1^]', "/a"), ("[[1] ^2]", "/0"), ("[[1 ^2]]", "/0/0"), ('{"a":{}^:', "/a"), ('["a"^"b"]', "/0"),
        ("[1,[2,{}]^{", "/1"),
    ],
    "after a comma in an array: the next index": [("[1,^]", "/1"), ("[[],[],^x]", "/2"), ("[[1,2,^,", "/0/2")],
    "input after the end: the root": [("[1]^]", ""), ("{} ^{}", ""), ("1 ^2", ""), ('{"a":1}^,', ""), ('""^"', "")],
    "tilde and slash in a pointer": [('{"a/b~1":^x', "/a~1b~01"), ('{"/":{"~":[^x', "/~1/~0/0"), ('{"":{"":^x', "//")],
    "the opener 65": [
        ("[" * 64 + "^{", "/0" * 64), ("[" * 64 + "^[]" + "]" * 64, "/0" * 64), ('{"a":' * 64 + "^{", "/a" * 64),
        ("[1," * 63 + "[^[]", "/1" * 63 + "/0"),
    ],
}


class Texts:
    """Random JSON and random changes of its bytes."""

    NAMES = ["a", "a", "b", "", "é", "/", "~", "a/b~c", "⟨x⟩", " ", "}", "0"]

    def __init__(self, seed):
        self.r = random.Random(f"reader/{seed}")

    def value(self, depth):
        r = self.r
        kind = r.choice(["list", "object", "object"] if depth else ["number", "text", "null", "empty"])
        if depth and r.random() < 0.3:
            return self.value(0)
        if kind == "number":
            return str(r.choice([0, 1, 7, 10, 100, 10**20]))
        if kind == "text":
            return '"' + r.choice(self.NAMES) + '"'
        if kind == "null":
            return "null"
        if kind == "empty":
            return r.choice(["[]", "{}", "[ ]", "{ }"])
        comma, colon = r.choice([",", ",", ", ", " ,"]), r.choice([":", ":", ": ", " :"])
        parts = [self.value(depth - 1) for _ in range(r.randrange(1, 4))]
        if kind == "list":
            return "[" + comma.join(parts) + "]"
        # A name is seldom repeated, but the changes can make two names equal.
        names = r.sample(sorted(set(self.NAMES)), len(parts)) if r.random() < 0.9 else r.choices(self.NAMES, k=len(parts))
        return "{" + comma.join(f'"{name}"{colon}{part}' for name, part in zip(names, parts)) + "}"

    def text(self):
        r = self.r
        text = self.value(r.choice([1, 2, 3, 4])).encode()
        if r.random() < 0.06:
            # Around the limit of the open arrays and objects.
            opener, closer = r.choice([(b"[", b"]"), (b'{"a":', b"}"), (b'[1,{"b":', b"}]")])
            count = r.choice([28, 29, 30, 31, 32, 60, 61, 62, 63, 64, 65])
            text = opener * count + text + closer * count
        for _ in range(r.choice([1, 1, 1, 2, 3])):
            i = r.randrange(len(text) + 1)
            j = min(len(text), i + r.choice([1, 1, 1, 2, 5]))
            text = r.choice([
                lambda: text[:i] + text[j:],
                lambda: text[:i] + r.choice(b"[]{},:\"01-.enul tx\\/~\n\x00\x7f").to_bytes(1, "big") + text[i:],
                lambda: text[:i] + r.choice(b"[]{},:\"01-.enul tx\\/~\n\x00\x7f").to_bytes(1, "big") + text[j:],
                lambda: text[:i] + bytes([r.randrange(128, 256)]) + text[r.choice([i, j]):],
                lambda: text[:i] + r.choice(["é", "⟨", "😀"]).encode()[:r.choice([1, 2, 3, 4])] + text[i:],
                lambda: text[:i] + text[i:j] * 2 + text[j:],
                lambda: text[:i],
            ])()
        return text


def answers(text):
    ours, theirs = rust(text), reference(text)[0]
    words = ours["why"]
    if words == "reader":
        message = execute([RUST], text).stderr.decode()
        words = re.match(r"reader: (.*) at byte ", message)[1]
        words += ", at the end" * (ours["byte"] == len(text))
    return ours, theirs, words


def cases(seed):
    """As in random_programs.py: (title, document, linked-exact or not, the reference's answer, its records)."""
    text = Texts(seed).text()
    yield "text", text, False, *reference(text)


def compare(seed):
    text = Texts(seed).text()
    return text, *answers(text)


def main():
    count = int(sys.argv[1]) if len(sys.argv) > 1 else 10000
    first = int(sys.argv[2]) if len(sys.argv) > 2 else 0
    faults, seen, outcomes = [], set(), Counter()
    with Pool() as pool:
        for rule, texts in CASES.items():
            marked = [text if isinstance(text, bytes) else text.encode() for text, _ in texts]
            good = 0
            for text, (_, pointer), (ours, theirs, words) in zip(
                    marked, texts, pool.imap(answers, [text.replace(b"^", b"", 1) for text in marked])):
                wanted = {"end": "refused", "why": "reader", "byte": text.index(b"^"), "pointer": pointer}
                good += ours == wanted == theirs
                seen.add(words)
                if not ours == wanted == theirs:
                    faults.append((text, wanted, ours, theirs))
            print(f"{'pass' if good == len(texts) else 'FAIL'}  {good:2} of {len(texts):2}  {rule}")
        texts = set()
        for text, ours, theirs, words in pool.imap(compare, range(first, first + count), chunksize=32):
            if text in texts:
                continue
            texts.add(text)
            seen.add(words)
            outcomes[words] += 1
            if ours != theirs:
                faults.append((text, "the same answer", ours, theirs))
    print("\nDifferent random texts:", len(texts))
    for words, number in sorted(outcomes.items()):
        print(f"{number:7}  {words}")
    messages = set(re.findall(r'fail\("(.*?)"\)', (CRATE / "src/json.rs").read_text()))
    unseen = {message for message in messages if not any(words.startswith(message) for words in seen)}
    print(f"\nMessages of the reader that occurred: {len(messages) - len(unseen)} of {len(messages)}", *unseen)
    print("Differences:", len(faults))
    for text, wanted, ours, theirs in faults[:12]:
        print(f"  {text[:150]!r}\n    wanted     {wanted}\n    here       {ours}\n    reference  {theirs}")
    sys.exit(1 if faults or unseen or not messages or not texts else 0)


if __name__ == "__main__":
    main()
