"""The start documents of edition 3 that the repository keeps outside compiler/m2/editions/E3."""

import json

from evaluators import EDITION, REPOSITORY, canonical

LEAN = REPOSITORY / "reference/lean/E3/checks"

# This start calls itself inside an argument, without end. The reference needs 40 seconds for a grant
# of 5,000 and more than twice as long for each doubling, so here its grant is not 100,000 but this.
LESS_WORK = {"deep": 1000}


def starts(value):
    """The start documents of edition 3 inside a JSON value. Kept records can stand around them, which
    have a context too but no program."""
    if isinstance(value, dict) and {"context", "program"} <= value.keys():
        if value["context"]["descriptors"]["profile"] in ("a3a-pair", "a3b-pair"):
            yield value
    elif isinstance(value, (dict, list)):
        for part in value.values() if isinstance(value, dict) else value:
            yield from starts(part)


def elsewhere():
    """Gives (file, bytes of a document). Those of the Lean checks come first, in their order."""
    for line in (LEAN / "starts.jsonl").read_bytes().splitlines():
        yield "Lean checks", line
    # The last of these files has the slowest start, so they are taken from the back.
    for file in [*sorted((REPOSITORY / "compiler/m2/development").glob("*.json"), reverse=True),
                 REPOSITORY / "reference/ocaml/a3b-program-starts.json"]:
        for start in starts(json.loads(file.read_bytes())):
            if start["start"] in LESS_WORK:
                start["grant"]["W"] = LESS_WORK[start["start"]]
            yield file.name, canonical(start)
    for line in (EDITION / "EDITION.md").read_bytes().splitlines():
        if line.startswith(b'{"admissions"'):
            yield "EDITION.md", line
