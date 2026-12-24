"""mend.py TREE : the five mends of the page of edition 4 (04-page.md). Run tools/seal.py TREE after it."""
import sys
from pathlib import Path
E=Path(sys.argv[1])/"compiler/m2/editions/E4"
def put(name,pairs):
    s=(E/name).read_bytes().decode()
    for a,b in pairs:
        assert s.count(a)==1,(name,s.count(a),a); s=s.replace(a,b)
    (E/name).write_bytes(s.encode())
put("EDITION.md",[
 ("For any other limit no order is fixed.","The bound on open calls is met only at a call. It comes after a refusal of that call and after a stop ordered before its quote or at its `hold`, and before its Commit. `memory guard` doesn't come before a stop ordered at `hold` of the same event. For any other limit no order is fixed."),
 ("the refusal ends the run and the schedule has no effect.","the refusal ends the run and the schedule has no effect. A stop before the quote comes before every refusal of its event, the certified one too."),
 ("The names are taken and the pair is paid |","The names are taken and the pair is paid. The run ends here, also if this was its last event or a call that no rule fits: the projection has the cause, and neither `result` nor `failure` |"),
 ("There is one exception. Two limits of a compiled program can be told in the record itself:","So the record ends before the limit and says nothing of it, with one exception. Two limits of a compiled program can be told in the record itself:")])
put("MEMBERS.md",[
 ("or is *stopped* by the schedule of the start (E4-e).","or is *stopped* by the schedule of the start or by one of two limits of the build (E4-e)."),
 ("of the schedule: `before-quote`, `hold` or `commit` |","of the schedule: `before-quote`, `hold` or `commit`; for a stop of the build `hold` |")])
