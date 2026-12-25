"""faults in the weakened suppositions and in the join: does the proof stop?"""
import subprocess,sys; from pathlib import Path
A,B,F="Text/Assumed.lean","Text/Begins.lean","Text/FromFile.lean"
R=[("c_run: no status",A," ∧ (M.run text o).2 = r.2"," ∧ (M.run text o).2 = (M.run text o).2","Right"),
("c_run: nothing of the memory",A,"M.view (M.run text o).1 = M.view r.1 ∧","M.view (M.run text o).1 = M.view (M.run text o).1 ∧","Right"),
("c_follow: nothing of pass",A,"M.pass s' j = some v → M.pass (M.follow text o s') j = some v","M.pass s' j = some v → M.pass s' j = some v","Right"),
("r_receive: the later places may change",A,"k ≠ j → M.pass s k = some w","k = j → M.pass s k = some w","Right"),
("s_report: nothing of a ground",B,"= some .report → t.grounds s ≠ 0","= some .report → t.grounds s = t.grounds s","Begins"),
("s_run: a run may begin with a ground",B,"t.orderly s = true ∧ t.grounds s = 0 ∧ ∃ o","t.orderly s = true ∧ ∃ o","Begins"),
("join: another input than the document's",F,"if l = \"input\" then some (.nat 3)","if l = \"input\" then some (.nat 4)","FromFile"),
("join: another allowance",F,"work := some 32","work := some 33","FromFile"),
("join: the start need not be the document's",F,"(same : ∀ o, s.offer = some o → FileSays bytes (s.said p o))","(same : ∀ o, s.offer = some o → s.offer = some o)","FromFile")]
H=Path(sys.argv[1]); part=sys.argv[2:]
for w,f,a,b,due in R:
    if due not in part: continue
    p=H/f; s=p.read_text(); assert s.count(a)==1,(w,s.count(a))
    try:
        p.write_text(s.replace(a,b)); o=subprocess.run(["lake","build","Text."+due],cwd=H,capture_output=True,text=True); o=o.stdout+o.stderr
    finally: p.write_text(s)
    e=[l for l in o.splitlines() if l.startswith("error: Text/")]; print("noticed" if e and e[0].startswith("error: Text/"+due) else "NOT AS DUE",w,"|",e[0][:110] if e else o[-100:],flush=True)
