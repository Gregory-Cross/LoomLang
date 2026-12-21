# Status: SEALED (bounded author desk evidence)

Card 0170, public LoomLang pin `0f6015e48b41d4b4fd397a8b2576f6c147934bb1`. Eight public inputs were SHA-256 and Git blob checked. Both actual-operand controls pass. All 240 labelled cells reconciled with the exact tariff and store models, with 8/0/8 disagreements in fixed/joint/reader-only. Six deliberately altered models were detected using full evidence. No native run or outward write made by this author.

Predictions frozen: 2026-12-21T23:39:22.837097630Z
Author completion: 2026-12-21T23:42:00.722418329Z

From the packet's parent directory, under `ulimit -v 1048576`:
- `python -B out/check_products.py --public-root public --manifest out/INPUT_BINDINGS.json --check out/PRODUCTS.json` (the public snapshot must contain exactly the bound inputs).
- `python -B out/audit_products.py out/PRODUCTS.json` (packet-only numerical and matrix check).

Lessons: Neither an exact invoice nor a correct insertion count establishes the value of a paid product; both shortfall and independent result contents need controls.
New ideas: Preserve one bounded product/header witness and a separately sourced expected invoice when adding native evidence, with the one-less no-construction case kept as an explicit negative.
