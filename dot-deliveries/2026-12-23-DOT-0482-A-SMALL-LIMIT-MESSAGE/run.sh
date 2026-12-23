#!/bin/bash
set -e
cd "$(dirname "$0")/.."
p=$(realpath delivery/limit.patch)
git -C source apply -R "$p"
trap 'git -C source apply "$p" 2>/dev/null || true' EXIT
python -B delivery/panel.py >delivery/OLD.jsonl 2>work-old.log
python -B delivery/supplement.py >delivery/OLD-SUPP.jsonl 2>>work-old.log
git -C source apply "$p"; trap - EXIT
python -B delivery/panel.py >delivery/NEW.jsonl 2>work-new.log
python -B delivery/supplement.py >delivery/NEW-SUPP.jsonl 2>>work-new.log
