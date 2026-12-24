"""check_pins.py learns the digests that edition 4 brings in code. usage: late2.py TREE"""
import sys; from pathlib import Path
R = Path(sys.argv[1]); p = R/"compiler/check_pins.py"; t = p.read_bytes().decode()
a = '        (c / "m2/integration/p2_verify_test.py", ("RECORD_DIGESTS",), "SHA-256 of three written subject records"),\n'; assert t.count(a) == 1
t = t.replace(a, a+'        (c / "m2/development/a4_ends.py", ("REFERENCE",), "SHA-256 of the evaluator\'s streams at its limits"),\n')
if (R/"reference/lean/E4/checks/later.py").exists():
    a = '    classify(gate, "guard_tree", rows, "BLAKE2b-256 of declaration slices")\n'; assert t.count(a) == 1
    t = t.replace(a, a+'    later = root / "reference/lean/E4/checks/later.py"\n    classify(later, "evaluator", HEX.findall(read(later).decode()), "SHA-256 of the evaluator source that gave the stored answers")\n')
p.write_bytes(t.encode())
