Stage from exact named public inputs with a new scratch directory:
```
python3 -B verify_inputs.py "$INPUTS" "$DELIVERY"
sh stage.sh "$INPUTS" "$WORK"
mkdir -p "$WORK/tree/reference/lean/E4-shelf/Carried"
cp Audit*.lean AllAxioms.lean "$WORK/tree/reference/lean/E4-shelf/Carried/"
python3 -B borrow.py "$WORK" "$LEAN434" "$LOCK" ORIGINALS.json --check
python3 -B borrow.py "$WORK" "$LEAN434" "$LOCK" ORIGINALS.json Carried.Audit14
python3 -B borrow.py "$WORK" "$LEAN434" "$LOCK" ORIGINALS.json Carried.Audit12
python3 -B borrow.py "$WORK" "$LEAN434" "$LOCK" ORIGINALS.json Carried.Audit09
python3 -B borrow.py "$WORK" "$LEAN434" "$LOCK" ORIGINALS.json Carried.Audit11
python3 -B borrow.py "$WORK" "$LEAN434" "$LOCK" ORIGINALS.json Carried.AllAxioms
```
All commands invoked before moving to next root; each child 8GiB/300s and shared lock 600s. For native, use only bound source-matched prior build as described in REPORT, check source/compiled artifact identities; regenerate panel from staged tree with make-panel.py then compare PANEL-FREEZE, run run-panel.py with work path (ref-build/evaluator exact checked) delivery path lock path and a new log path. Frozen starts provided as public program source inputs. Safe controls are documented in STATEMENT-CONTROLS.md; changed scratch texts only checked against ORIGINALS.json, never run.
