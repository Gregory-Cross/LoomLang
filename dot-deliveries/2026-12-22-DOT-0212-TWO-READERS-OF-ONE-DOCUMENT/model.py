"""0212: miniature natural-map language only; no Loom imports or execution.

A map of labels to distinct modest naturals, a shared *fragment* of a
catalogue or declaration map. Such a map is not a complete start or offer.
No transport, concrete reader or admission assertion follows from this test.
"""
from pathlib import Path
import hashlib
import json
import re
from collections import Counter

OUT = Path(__file__).parent
N = 6000
VALID = 5000
# Ordinary Unicode scalars including canonically equivalent spellings.
LABELS = ("number", "café", "cafe\u0301", "猫", "δ", "alpha", "é", "e\u0301")
BLANKS = ("", " ", "\t", "\r")

def documents():
    for case in range(N):
        blank = BLANKS[case % len(BLANKS)]
        labels = ("count", LABELS[(case // 4) % len(LABELS)], "total")
        vals = (case, case + N, case + N * 2)
        pairs = list(zip(labels, vals))
        if case % 3 == 1:
            pairs = pairs[1:] + pairs[:1]
        elif case % 3 == 2:
            pairs.reverse()
        # Unique decimal identity in every document, even after missing brace.
        members = [
            json.dumps(k, ensure_ascii=False) + blank + ":" + blank + str(v)
            for k, v in pairs
        ]
        body = blank + "{" + blank + ("," + blank).join(members)
        good = case < VALID
        if good:
            body += blank + "}" + blank
        # Routine unfinished documents in the remaining cases: missing closing brace.
        yield case, body.encode("utf-8"), good, tuple(pairs) if good else None

def valid_label(label):
    return (isinstance(label, str) and
            all(ord(c) >= 32 and c not in '"\\' and
                not 0xD800 <= ord(c) <= 0xDFFF for c in label))

def page_expected(raw):
    """Independent mathematical page-contract baseline via a standard JSON decoder.

    Extra fragment restrictions, no claim about the actual reference lexer.
    """
    def pairs(entries):
        if len({key for key, _ in entries}) != len(entries):
            raise ValueError("unique map names")
        return tuple(entries)
    def integer(s):
        if not re.fullmatch(r"0|[1-9][0-9]*", s):
            raise ValueError("canonical natural")
        return int(s)
    def unsupported(_):
        raise ValueError("not a natural")
    try:
        source = raw.decode("utf-8")
        if "\\" in source:
            return None
        data = json.loads(source, object_pairs_hook=pairs, parse_int=integer,
                          parse_float=unsupported, parse_constant=unsupported)
        if not isinstance(data, tuple):
            return None
        if not all(valid_label(k) and type(v) is int and v >= 0 for k, v in data):
            return None
        return data
    except (ValueError, UnicodeError):
        return None

def reference_assumed(raw):
    """Token model for Json_in's *specified* plain-map path; Json_in is opaque.

    Separate regex scanner, digit accumulator, and ordered list of bindings.
    Only the projection of the typed program reader is characterized.
    """
    try:
        source = raw.decode("utf-8")
    except UnicodeError:
        return None
    pattern = re.compile(r'[ \t\r]*("(?:[^"\\\x00-\x1f])*"|0|[1-9][0-9]*|[{}:,])')
    pos, ts = 0, []
    while pos < len(source):
        match = pattern.match(source, pos)
        if match is None:
            if source[pos:].strip(" \t\r") == "":
                break
            return None
        ts.append(match.group(1))
        pos = match.end()
    if len(ts) < 2 or ts[0] != "{" or ts[-1] != "}":
        return None
    if ts == ["{", "}"]:
        return ()
    result = []
    j = 1
    while j < len(ts) - 1:
        if j + 2 >= len(ts) - 1:
            return None
        key, delim, number = ts[j:j+3]
        if not key.startswith('"') or delim != ":" or not number.isascii() or not number.isdecimal():
            return None
        label = key[1:-1]
        if not valid_label(label) or any(label == x for x, _ in result):
            return None
        value = 0
        for digit in number:
            value = 10 * value + ord(digit) - ord("0")
        result.append((label, value))
        j += 3
        if j == len(ts) - 1:
            return tuple(result)
        if ts[j] != ",":
            return None
        j += 1
    return None

def child_a2_fragment(raw):
    """Independent byte cursor for the normal LOOM_A2 natural-map fragment.

    After ordinary token reading we enforce the *contract's* unique map
    labels, not an assertion about the unlisted runtime's checks.
    Transport LF is represented separately, outside this fragment.
    """
    k = 0
    def space():
        nonlocal k
        while k < len(raw) and raw[k] in (32, 9, 13):
            k += 1
    def take(b):
        nonlocal k
        space()
        if k == len(raw) or raw[k] != b:
            return False
        k += 1
        return True
    def label():
        nonlocal k
        if not take(34):
            raise ValueError("quote")
        begin = k
        while k < len(raw) and raw[k] != 34:
            if raw[k] < 32 or raw[k] == 92:
                raise ValueError("literal string")
            k += 1
        if k == len(raw):
            raise ValueError("unfinished string")
        value = raw[begin:k].decode("utf-8")
        k += 1
        return value
    def nat():
        nonlocal k
        space()
        begin = k
        while k < len(raw) and 48 <= raw[k] <= 57:
            k += 1
        token = raw[begin:k]
        if not token or (token.startswith(b"0") and len(token) != 1):
            raise ValueError("natural")
        # C stores decimal text; exact natural value is the required
        # downstream interpretation, not established by child.c alone.
        return int(token)
    try:
        if not take(123):
            return None
        pairs = []
        if not take(125):
            while True:
                name = label()
                if not take(58):
                    return None
                value = nat()
                if any(name == x for x, _ in pairs):
                    return None
                pairs.append((name, value))
                if take(125):
                    break
                if not take(44):
                    return None
        space()
        return tuple(pairs) if k == len(raw) else None
    except (ValueError, UnicodeError):
        return None

def python_typed(raw):
    """Standard JSON baseline plus the visible typed choice-declaration rules.

    This is not calls.decode/start (unlisted); choice maps are E3, not
    E2 image offers. Only common label/natural meanings are compared.
    """
    try:
        items = json.loads(raw.decode("utf-8"),
                           object_pairs_hook=lambda p: tuple(p))
        if not isinstance(items, tuple):
            return None
        if not all(type(k) is str and not any(c in k for c in ".(),⟨⟩")
                   and type(v) is int and v >= 0 for k, v in items):
            return None
        return items
    except (ValueError, UnicodeError):
        return None

def main():
    counts = Counter()
    digests = set()
    buffers = [[] for _ in range(4)]
    for case, raw, good, expected in documents():
        digest = hashlib.sha256(raw).hexdigest()
        assert digest not in digests
        digests.add(digest)
        results = (page_expected(raw), reference_assumed(raw),
                   python_typed(raw), child_a2_fragment(raw))
        if any(x != expected for x in results):
            counts["difference"] += 1
        else:
            counts["agree"] += 1
        counts["valid" if good else "unfinished"] += 1
        buffers[case // 1500].append(digest)
    for i, lines in enumerate(buffers):
        (OUT / f"DIGESTS-{i:02}.txt").write_text("\n".join(lines) + "\n", encoding="ascii")
    print("panel size", N, "unique digests", len(digests), "counts", dict(counts))
    print("Each of the four interpretations compared against generator's independent ordered-pair oracle.")
    print("No whole starts, actual reader, transport, admission, compiler or runtime executed.")
    assert counts == {"agree": N, "valid": VALID, "unfinished": N - VALID}
    # Deliberately non-normalized labels are distinct; no adversarial syntax here.
    a, b = LABELS[6:8]
    assert a != b and a.encode("utf-8") != b.encode("utf-8")
    print("literal composed and decomposed labels preserve distinct spelling")
    print("max payload bytes", max(len(raw) for _, raw, _, _ in documents()))
    print("model PASS")

if __name__ == "__main__":
    main()
