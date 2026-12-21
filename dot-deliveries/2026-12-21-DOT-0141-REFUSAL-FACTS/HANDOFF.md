# Handoff · 0141 refusal facts

SEALED (author evidence): 13/13 direct synthetic projection matches across 12 causes, 16/16 targeted negative controls caught, one reordered positive control accepted. No caps. Native and independent review were not run.

Open REPORT.md for the premise, source lines, and the difference between the fact contract and implementation order. FIXTURES.json and EXPECTED.json are handwritten. FACTS.json holds the checked results and exact control labels. To verify the model artifact without changing it, run `python3 -B check_facts.py` from this folder (the script enforces the memory ceiling). COMMANDS.log records the serial evidence commands and UTC times.

Lessons: Reject duplicate fact keys before reducing a pair list to named facts. An absent path, a present empty root path, and a present nested path are three different observations.
New ideas: If selected-error evidence is later requested, pair a single already-read body for a nested refusal with a precedence control, and keep those producer claims separate from projection fixtures.
