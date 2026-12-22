"""Mechanical matched-feature LOC comparator only; not an independent oracle."""
from pathlib import Path
p=Path(__file__).parent
src=(p/"checker.py").read_text()
a=src.index("    def expect(")
b=src.index("    def width(",a)
src=src[:a]+'''    def expect(self, fields):
        # This comparator emits instead of consuming each derived row.
        if self.i >= MAX_LINES: raise Capped("record line count")
        self.lines.append(json.loads(serial(fields)))
        self.i += 1
        return fields

'''+src[b:]
a=src.index("def verify(")
src=src[:a]+'''def evaluate(start, observer="linked-exact"):
    lines=[]
    Verifier(start,lines,observer).run()
    return lines
'''
(p/"matched_evaluator.py").write_text(src)
