"""The four points that go beyond the owner's five rules. usage: points.py TREE [NUMBER ...]
Afterwards the page and its files have the words of the points that are named, and of no others. Nothing else changes but the digests."""
import subprocess, sys
from pathlib import Path
E, W, R = "EDITION.md", "WORDS.md", "tests/README.md"
# point, file, the words with it, the words without it
WORDS = [
 (1, E, "Two limits of a compiled program can be told in the record itself: its bound on open calls (E3-g), and a lack of storage for the line of an event. Then", "One limit of a compiled program can be told in the record itself: its bound on open calls (E3-g). Then"),
 (1, E, "in place of the line of that call or event, in the form of a stop at `hold` with the cause `stack guard` or `memory guard`,", "in place of the line of that call, in the form of a stop at `hold` with the cause `stack guard`,"),
 (1, E, "For the two stops of the build in E4-e compare", "For the stop of the build in E4-e compare"),
 (1, E, "Exit 0 claims a whole answer except for those two stops.", "Exit 0 claims a whole answer except for that stop."),
 (1, E, "except for the two compiled stops of E4-e.", "except for the compiled stop of E4-e."),
 (1, W, "except for the two stops of a compiled program in E4-e.", "except for the stop of a compiled program in E4-e."),
 (1, R, "that stopped for lack of room and says so in the record, with the cause `stack guard` or `memory guard`,", "that stopped at its bound on open calls and says so in the record, with the cause `stack guard`,"),
 (2, E, "even part of a line or the whole record.", "even part of a line."),
 (2, E, "incomplete and never a match, even with a whole projection.", "incomplete and never a match."),
 (2, E, " A whole right record with an exit other than 0 is incomplete.", ""),
 (3, E, " A refusal where the page allows the document is a difference.", ""),
 (4, E, " It writes no line, its exit is neither 0 nor 2, and such a run is incomplete.", "")]
ANCHOR = {(2, " A whole"): "A short answer with that claim is a difference.", (3, " A refus"): "saying that the program refuses it.", (4, " It writ"): "with an operation that needs one of them."}
def put(tree, wanted):
    for p, f, yes, no in WORDS:
        path = Path(tree)/"compiler/m2/editions/E4"/f; t = path.read_bytes().decode(); a = ANCHOR.get((p, yes[:8]), ""); yes, no = a+yes, a+no
        new, old = (yes, no) if p in wanted else (no, yes)
        if t.count(yes) == 1: t = t.replace(yes, new)
        elif t.count(no) == 1: t = t.replace(no, new)
        else: raise SystemExit("point %d: the place isn't there once in %s: %s" % (p, f, yes[:60]))
        path.write_bytes(t.encode())
if __name__ == "__main__":
    put(sys.argv[1], {int(x) for x in sys.argv[2:]})
    subprocess.run([sys.executable, "-B", str(Path(__file__).with_name("seal.py")), sys.argv[1]], check=True)
    print("points on the page:", sys.argv[2:] or "none")
