# Handoff

**Status: SEALED — author desk evidence only.**

At the pinned public revision the 1,080 first-read traces agreed across a source-order model and a suffix/prefix table. An artifact-only check replayed their insertion recurrences and both reread projections. Six altered rules were detected; no native or real-fault evidence.

Authoring start UTC: 2026-12-21T22:46:02.277155282Z
Authoring end UTC: 2026-12-21T22:48:34.604633494Z

Read REPORT.md first. RESIDUE.json contains all source bytes, each first-read trace, shared-by-input reread records and the smallest witnesses. Replay in this folder with a 1 GiB limit: python -B check_residue.py --verify RESIDUE.json; python -B audit_residue.py RESIDUE.json. Run serially.

Lessons: Fetching a numeric lookahead is not consuming its literal; refusal returns no program but does not itself undo the earlier store operations. A failed modeled attempt can have no public location while its host-side trace does.

New ideas: Use a paired same-store/fresh-store check with explicit call-attempt and insert counters for any authorized native follow-up. Keep the success result and its byte spans separate from interner history.
