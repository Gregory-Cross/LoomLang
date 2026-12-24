"""Two late mends in the base. usage: late.py TREE"""
import sys; from pathlib import Path
R = Path(sys.argv[1])/"compiler/m2"
def edit(f, a, b): p = R/f; t = p.read_bytes().decode(); assert t.count(a) == 1, (f, t.count(a)); p.write_bytes(t.replace(a, b).encode())
edit("editions/E4/WORDS.md", "The price is fixed before the amount is read,", "The work is fixed before the amount is read,")
edit("development/broken_off_test.py", '    ("the program\'s own stop after a wrong line",', '    ("a stop of its own with a cause that isn\'t one of the two", BEFORE + STOP.replace(b\'"memory guard"\', b\'"tea"\'), 0, b"", WRONG),\n    ("the program\'s own stop after a wrong line",')
