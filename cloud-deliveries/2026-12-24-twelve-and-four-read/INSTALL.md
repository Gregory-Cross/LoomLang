# Install

PROPOSED. For each patch: `git apply --index PATCH`, then `git commit -F MESSAGE`; the message has the patch's name with `.msg`. Digests are in [SHA256SUMS](SHA256SUMS).

**Now: package A.** On `main` at `8ba9ad83` with the eleven patches of way A of [three-proofs-read](https://github.com/Gregory-Cross/LoomLang/tree/claude/cloud-2026-12-24-three-proofs-read/cloud-deliveries/2026-12-24-three-proofs-read): `a/01` to `a/08`, in order. Afterwards the tree of `reference/lean` is `a5c80c1ad58d0f0b9400255ab5934bd90ae3b727`. Then, in `reference/lean/E3-shelf`:

~~~
python3 -B checks/check.py --fresh
python3 -B checks/check.py --faults
~~~

**After edition 4's freeze: packages B and C.** First the eight patches of `last-lines-four/series`, then `b/01` to `b/04`, then `c/01` to `c/04`. C needs B. Both need the folder `E3-shelf`, but not package A. With A in, the tree of `reference/lean` is then `b3933dbac69c4264de4a858e4cc0010693cda4db`; in every case that of `reference/lean/E4-shelf` is `7bf7752cd7c629b5fc7886f1f3e7fe403140307f`. The same two commands, in `reference/lean/E4-shelf`. If the freeze changes a rule or a price of edition 4, the build or the check stops: then these packages must be fitted, not forced.

**Public sentences**, each only if the owner says yes, and after A:

| Sentence | Patch |
|---|---|
| page of program 12: its yes is proved | `public/page-12` |
| page of the shelf: also for program 12 | `public/shelf-12-after-shelf`, after `public/shelf` of three-proofs-read |

SOURCE: this order was applied from these files, and the three trees are the ones above. NOT RUN: Windows.
