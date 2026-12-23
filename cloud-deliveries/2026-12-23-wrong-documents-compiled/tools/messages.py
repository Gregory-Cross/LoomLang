"""python3 messages.py RESULT.jsonl...    every refusal and report in the reader's text, and how often the documents met it

A refusal is a text after `fail`, `bad` or `Scan_error`'s fail in json_in.ml and program.ml; a report's detail stands after `report`, `located...`, `flat...`, `fault` or `"detail", str`."""
import json, re, sys
from collections import Counter
from pathlib import Path
SRC = Path(__file__).resolve().parents[3] / "reference/ocaml/src"
TEXT = r'"((?:[^"\\]|\\.)*)"'


def bare(text):
    """The source without what only the probe image runs."""
    text = re.sub(r"\(\* probe only \*\).*?\(\* end probe only \*\)", " ", text, flags=re.S)
    text = re.sub(r"\(\* B15 probe \*\).*?\(\* end probe \*\)", " ", text, flags=re.S)
    return re.sub(r"\(\*.*?\*\)", " ", text, flags=re.S)


def found(name, text):
    """Counter of the refusals in one file."""
    text, out = bare(text), Counter()
    stop = text.find("module Values") if name == "program.ml" else len(text)  # after it a run has begun
    end = text.find("let evaluate") if name == "program.ml" else 0
    for part in (text[:stop], text[end:] if end else ""):
        for m in re.finditer(r"\b(?:fail|fail_at|bad)\b", part):
            rest = part[m.end():m.end() + 900]
            nxt = re.search(r"\b(?:fail|fail_at|bad)\b", rest)
            texts = [t for t in re.findall(TEXT, rest[:nxt.start()] if nxt else rest) if " " in t or t in ("trailing bytes",)]
            if texts:
                out[texts[0]] += 1
        for m in re.finditer(r'(?:\b(?:located_only|flat_only|fault|at|note|located "\w+"|report "\w+"|report|structural \(\) = \[report "admission"|configuration) |"detail", str |else |\btrue -> |here )"([a-z0-9]+(?:-[a-z0-9]+)+)"', part):
            out["report: " + m[1]] += 1
    return out


def pattern(message):
    """A regular expression for what the message becomes once printed."""
    return re.compile(".*?".join(map(re.escape, re.split(r"%(?:s|d|c|S)", message.replace('\\"', '"')))))


if __name__ == "__main__":
    said, rules = Counter(), {}
    for f in sys.argv[1:]:
        for line in open(f):
            r = json.loads(line)
            for x in r["ref"].values():
                if x[3]:
                    m = re.sub(r"\s+", " ", x[3])
                    said[m] += 1
                    rules.setdefault(m, set()).add(r["rule"])
    for name in ("json_in.ml", "program.ml"):
        for message, n in found(name, (SRC / name).read_text(encoding="utf-8")).items():
            if message.startswith("report: "):
                continue
            p = pattern(message)
            hits = [m for m in said if p.search(m)]
            print(f"{sum(said[m] for m in hits):6} {n:2} {name:10} {message[:110]}   {','.join(sorted(set().union(*(rules[m] for m in hits)) ))[:60] if hits else ''}")
