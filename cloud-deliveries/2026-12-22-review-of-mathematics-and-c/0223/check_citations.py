"""Do the cited lines hold what the report says? For each citation, words that must stand inside the range.
usage: python3 -B check_citations.py <compiler/m2 at one commit> [--plant]   (--plant moves each range by 60 lines)"""
import sys
from pathlib import Path
m2 = Path(sys.argv[1]); off = 60 if "--plant" in sys.argv else 0
F = dict(C="machine/calls.py", E="machine/a1_emit.py", A="machine/arms.py", B="machine/a1_bundle.py", H="runtime/a1.h", R="runtime/a1_runtime.c")
rows = """C 1047 1058 def print_body
C 1059 1071 "stopped_project"
C 1076 1079 goto body;
C 1080 1083 a1_receive
C 1084 1087 i-->0
C 1088 1094 cell pass[
C 425 469 def lower_body
C 342 350 != "E3"
C 638 736 temporaries
C 739 757 def row
C 913 935 def literal_roots
C 943 947 (void)pass;
C 1117 1146 def print_diagnostics
C 1198 1204 loom_a1_sets
C 1205 1212 formals_
C 1227 1232 written
C 1238 1245 static bool definition_
E 310 330 def uses_calls
E 345 365 static const node nodes
E 383 387 a1_move(r,&f,%d) || !a1_release
E 389 395 stop:
E 396 406 a1_empty
B 9 25 #define LOOM_A1 1
A 103 142 def carried
A 289 303 a1_select
H 7 11 A1_GUARD(site,...)
H 100 125 binder_site
H 214 239 bool a1_step
R 614 629 owner(r,f,c,i,"release")
R 631 638 bool a1_move
R 640 657 bool a1_open
R 659 677 void a1_close
R 678 679 void a1_abandon
R 681 688 bool a1_bind
R 708 731 static bool check_call
R 733 740 bool a1_receive
R 742 761 bool a1_return
R 778 799 bool a1_jump
R 828 895 static void commit
R 936 1046 static bool arith
R 1060 1085 static bool form
R 1090 1113 static bool choose
R 1116 1143 static bool measure
R 1164 1225 static bool event_step
R 1176 1214 before
R 1281 1308 commit(r,f,&e
R 1324 1346 r->stop=e.state
R 1348 1350 bool a1_tail""".split("\n")
good = 0
for row in rows:
    f, a, b, word = row.split(" ", 3); text = "\n".join((m2 / F[f]).read_text(encoding="utf-8").split("\n")[int(a) - 1 + off:int(b) + off])
    good += word in text
    if word not in text and not off: print("NOT THERE", row)
print("citations", len(rows), "hold", good)
