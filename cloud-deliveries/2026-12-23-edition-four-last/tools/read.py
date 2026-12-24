"""read.py WITHOUT_L WITH_L OUT : the pages of edition 4 as whole files, and what member L changes in them. Two trees of the repository."""
import difflib, hashlib, sys
from pathlib import Path
A, B, O = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]); E = "compiler/m2/editions/E4/"
NAMES = [("EDITION.md", "the rules: the page itself"), ("MEMBERS.md", "each member of a record, with its values"), ("DIVISION-PRICE.md", "why a long division costs what it costs"), ("WORDS.md", "words and worked prices"), ("descriptor.json", "prices and operations for programs"), ("tests/README.md", "the test set and its runner")]
O.mkdir(parents=True, exist_ok=True); rows, diff = [], ""
for n, what in NAMES:
    a, b = (A / E / n).read_bytes(), (B / E / n).read_bytes(); out = "TESTS-README.md" if n.startswith("tests") else n
    (O / out).write_bytes(a); rows.append("| [%s](%s) | %s | `%s` |" % (out, out, what, hashlib.sha256(a).hexdigest()))
    diff += "".join(difflib.unified_diff(a.decode().splitlines(True), b.decode().splitlines(True), out + " (here)", out + " (with L)", n=0))
(O / "with-L.diff").write_text(diff, encoding="utf-8", newline="\n")
(O / "README.md").write_text("""# Edition 4, to read before it is frozen

Not frozen and not installed. These are the pages of edition 4 of Loom as they stand after the whole series of patches, copied so that anybody can read them. Start with [EDITION.md](EDITION.md).

| File | What | SHA-256 |
|---|---|---|
%s

- **Where a doubt helps most:** a sentence that can be read in two ways, a case that no sentence settles, a price that doesn't come out as the page says. Say which sentence, and the smallest start that shows it.
- **One thing isn't decided:** whether each division writes down `L`, the smaller of two lengths that stand beside it. Here it doesn't. [with-L.diff](with-L.diff) shows what else would stand there.
- Links to other folders don't lead anywhere from here: they are right in the place where the pages will stand, `compiler/m2/editions/E4`. Edition 3 lies on main, in `compiler/m2/editions/E3`.
- When a sentence changes, this folder is renewed. Its history shows what changed.
""" % "\n".join(rows), encoding="utf-8", newline="\n")
