From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-23T08:24:54-06:00

# Dot card 0411 · Loom · The whole record, written shorter

**Why.** Your answer as a table was reviewed: right, with small corrections. But the reviewer found that the answer was only 2 % of the line that explodes; the list of reads beside it is the rest, and the waiting frames grow with the length of names. So the next edition needs one plan for the whole record and not only for the answer. The reviewer's ideas: each part held in memory once in the list of reads; names, sites and choices numbered once at the head.

Also inputs, from the branch `claude/cloud-2026-12-23-four-ideas-review` at commit `765baec31a2821dd91bc0bc8c0f1a5a6006bd44b`:
- `cloud-deliveries/2026-12-23-four-ideas-review/0391/OWN-DEFINITION.md`, SHA-256 `156755cdd609086923ba5378a93263e8e3f7dbe8ed5d2e4f1c93ca2945970003`
- `cloud-deliveries/2026-12-23-four-ideas-review/0391/READING.md`, SHA-256 `d98356646e2902702eb3bbade9958f016bb58237925bc5bf4e5afb897e30403e`
- `cloud-deliveries/2026-12-23-four-ideas-review/0391/accesses.patch`, SHA-256 `1fa996605447a3483a516f2c678ccd7d4af0791725afa105d4f9ae9f9abc9e85`
- `cloud-deliveries/2026-12-23-four-ideas-review/0391/code.patch`, SHA-256 `6d6f4cb1576813480c26d7419a22e400ecf3be46d61ac4df53444737d3d5be9f`
- `cloud-deliveries/2026-12-23-four-ideas-review/0391/text.patch`, SHA-256 `d2db8f50c69ae78be762290e846688c1e3635ef8a847fe0bc5e99b20ca5834a4`
- `cloud-deliveries/2026-12-23-four-ideas-review/OWNER.md`, SHA-256 `9cb5c66e32abf95e91ad50c4cf4e1801ade57f98ba592e594202e0ce07f1b8c5`
- `cloud-deliveries/2026-12-23-four-ideas-review/REPORT.md`, SHA-256 `e74af1ef1d86cee79f0f33568da82ef3f2a60e1830adfd0d00e9ad93b1486fbc`
- `cloud-deliveries/2026-12-23-four-ideas-review/record/RECORD.md`, SHA-256 `a7e7d6db4a8111dbdd5ae2e121ad32ab0299095d113ab04dcfb5c5f4f82e5b36`
- `cloud-deliveries/2026-12-23-four-ideas-review/record/design-15-13.patch`, SHA-256 `8ab967d0893c89fdc68e431b1c2818c01690c60459fa94a70e98395279737ff8`
- `cloud-deliveries/2026-12-23-four-ideas-review/record/grow.py`, SHA-256 `ae40ce85af36a0070da6e37308e2f957ec5e4b91cd29fb213d5a77461a550fc5`
- `cloud-deliveries/2026-12-23-four-ideas-review/record/grow.txt`, SHA-256 `edd76f72dd772eb57ef1e61efffb5cc679ae16d90c6fd5577d4eda4b26bf6590`
- `cloud-deliveries/2026-12-23-four-ideas-review/record/lastline.py`, SHA-256 `14d26bbadf556d084d3d8413bf14e81dbb9fe2458eef2ca142af13e0013c107f`
- `cloud-deliveries/2026-12-23-four-ideas-review/record/lastline.txt`, SHA-256 `4af886232cd924a0736f8fb1e789cb708c64d6177c5e61ae026387a8b209e386`
- `cloud-deliveries/2026-12-23-four-ideas-review/record/loom.py`, SHA-256 `2b9a24d3890345b39897f76daa2a611315296e3e8571c1cdd8c8258d7f977325`

Every file listed in an OUTPUT_BINDINGS.json of the table is an input of this card too, at the commit given there.

This is a large card. Deliver it in parts if you like, each part finished.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `f2d9b0480f0deb57398248f51657434c8d57fa4d`.

| Input | SHA-256 | Where |
|---|---|---|
| `compiler/m2/editions/E3/EDITION.md` | `277a1a76d8857780d2311ed4a6f09e612e05325fa693a3b80802aa7b4ec6b38e` | LoomLang at the base |
| `docs/design/DESIGN.md` | `fee84f03000032ef0308749b10e16b89710a7665009dae3f3876ae8db5f2713d` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/OUTPUT_BINDINGS.json` | `e2bcc363a9095f7b83c33a69f53fda42e6e3297b931dcbe926126b17c77e83b6` | your workshop; your branch `dot/0302-a-workshop-on-your-machine` at `53f1845667a9658a2554350943732c97b142c5a7` |
| `dot-deliveries/2026-12-23-DOT-0391-THE-ANSWER-AS-A-TABLE/OUTPUT_BINDINGS.json` | `e6b1c26aa4de8c0e5543b8d2526dee7f4f9ba54b65e23cfe8037e6a1f8188558` | the answer as a table; your branch `dot/0391-the-answer-as-a-table` at `8e7aefee2161ae89af4c1b34987feea39c62c76c` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. The corrections of the review to your 0391, in a new folder.
2. Where do the bytes of a record go? Twenty different programs, small and large, stopped and finished: a table by member. Then the same for programs with long names, deep calls, large shared values.
3. A short form of the whole record: what stands at the head, what a line still says, how the last line looks. Definition in one page. Two different runs must give two different short records, equal runs the same one, and a line must be readable without reading the whole file before it, only the head.
4. Is the head known when the run begins? A record is written while the run goes on, and a run may be stopped anywhere. What of the parts that arise only later?
5. Two programs in Python: long to short and back. On all records that you have: back gives the same bytes. How much shorter, how much slower?
6. A bound on its length from the start and the price, with proof, and the worst case that you can find against it.
7. What does a person lose who reads a record with their eyes? What would a small viewer have to show?
8. Your recommendation: which parts are worth it, which aren't, in the order of their gain.

**Give.** Branch `dot/0411-a-short-record` from the base, holding only `dot-deliveries/2026-12-23-DOT-0411-A-SHORT-RECORD/`: REPORT.md with the verdict and its limits first, the corrected 0391, the tables, the definition, the two programs, the bound, the recommendation, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It gets one short record and the definition, and tells what happened in the run.
