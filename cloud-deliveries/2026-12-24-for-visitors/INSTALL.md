# Install

PROPOSED. **After the series of `claude/cloud-2026-12-24-third-reader` at `4577f843`**, with all its letters. I built and tested on `a6455a55`; since then only two of its page patches (b and l) changed, and mine go on there too. It had no report yet. The mends of `guard-exit` change no file that these touch; the two together were NOT RUN here.

| Patch | Needs there | Who decides |
|---|---|---|
| `series/21-roughly-how-many` | its series | review. Without it p and s don't fail, but the README counts too few faults |
| `owner/p-negative-numbers` | a (the page speaks of edition 4) | the owner |
| `owner/q-euclid-exercise` | i | the owner |
| `owner/r-two-price-sentences` | – | the owner |
| `owner/s-allowance-of-21` | k, and b | the owner |
| `owner/t-one-comparison-less` | b | the owner |
| `with-allow/allow-21.patch` | `examples/allow.py` of `claude/cloud-2026-12-24-allow-this-much` (its `owner/a-allow`), and s | goes with that question |

p to t can go in or stay out one by one: after 21 all 32 choices apply. In this order:

~~~
git apply --index series/21-roughly-how-many.patch
git commit -F series/21-roughly-how-many.msg
~~~

and so on. Digests are in `SHA256SUMS`. All of them give the tree in REPORT.md, on the stand-in for the freeze.

**Test after that**, on Linux; Windows NOT RUN:

| Command | Must end with |
|---|---|
| `python3 docs/start/signed_check.py 1000` (p) | `… as Python says, 0 not` |
| `python3 docs/start/check_pages.py` | `… as printed, 0 not` |
| `python3 docs/start/prove/check_page.py` (q) | `as they say` |
| in `reference/lean/E4-shelf`: `checks/check.py --fresh` | `kernel again: … passed` |
| there: `checks/check.py --faults` with `negative`, `signed division` or `the allowance of 21` | all `as they should be` |

If edition 4's freeze changes a price, s must be proved again; p doesn't speak of prices, but for one line of the page that `check_pages.py` compares.
