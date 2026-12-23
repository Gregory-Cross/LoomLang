#!/usr/bin/env python3
"""ten.py CHECKS-FOLDER: ten faults of the fourth reader, planted with the machinery of checks/faults.py. Proofs that a fault touches
are mended, so that only a check can notice it. Each is run through every check, not only the one that it is for."""
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, sys.argv.pop(1))
import faults as F
P, M, D, A, T, R, B = "LoomE3/Price.lean", "Main.lean", "LoomE3/Decode.lean", "LoomE3/Admission.lean", "LoomE3/Edition3/Text.lean", "LoomE3/Names/Run.lean", "build"
late = "edition3" if "KEPT" in (F.HERE / "checks/edition3.py").read_text() else "all"
F.FAULTS = [
 (late, "1 the profile a3a-pair may have rules, in the copy and today alike", F.HERE, A, "(d.body matches .plain _) &&", "(d.body matches .plain _ || true) &&", T, "(d.body matches .plain _) &&", "(d.body matches .plain _ || true) &&"),
 ("later", "2 a far right shift counts two steps", F.HERE, P, "(if b ≤ bits a then b + R else 1), cons", "(if b ≤ bits a then b + R else 2), cons"),
 ("later", "3 the working space of a left shift is reckoned from R + 1", F.HERE, P, "4 * bits (2 * (R + 2)) + (b + 1 + R)", "4 * bits (2 * (R + 1)) + (b + 1 + R)"),
 ("later", "4 the reader exchanges the operands of a right shift", F.HERE, D, "let left ← expr cx d scope l\n", "let (l, r) := if op == .shr then (r, l) else (l, r)\n    let left ← expr cx d scope l\n"),
 ("later", "5 xor of a wrong kind is printed as or", F.HERE, M, '("xor.wrong-kind", "xor")', '("or.wrong-kind", "or")'),
 ("later", "6 a right shift short of construction is said to stop at WorkCheck", F.HERE, M, " | [.shlNatural] | [.shrNatural] => true", " | [.shlNatural] => true"),
 ("later", "7 the new profile has neither analyses nor rules", F.HERE, D, '"a4-pair" => pure (true, true)', '"a4-pair" => pure (false, true)'),
 ("later", "8 the profile a3a-pair takes the later operations", F.HERE, D, '"a3a-pair" => pure (false, false)', '"a3a-pair" => pure (false, true)'),
 ("later", "9 mul is read as a left shift instead of being refused", F.HERE, D, '("shr", .shr)]', '("shr", .shr), ("mul", .shl)]'),
 ("later", "10 a refused left shift writes its result first", F.HERE, R, *(("@[csimp] theorem nstep_eq_lazy", "theorem nstep_eq_lazy") if late != "all" else ("/-- It is the same step, so", "/-- It is the same step; so"))),
]
if late == "all":   # the first text has no check of the copy that runs by itself: all its checks together
    F.FAULTS[0] = ("compare",) + F.FAULTS[0][1:]
sys.exit(F.main())
