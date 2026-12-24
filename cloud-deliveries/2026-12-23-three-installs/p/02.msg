Add a second set of tests for evaluators of edition 3

70 programs for places where the frozen set is thin: long tuples, wide
numbers, many turns, long names. The frozen set decides, this one only helps.

run.py compares records byte for byte. It refuses a set that is damaged,
empty, or has a line too many or twice, also when somebody renews the digest.
public.py is for evaluators that write no records. It compares only result,
ending and prices, never says PASS and never ends with exit 0. playground.js
lets the playground's evaluator answer it.

The new case (2^130 - 1) + 1 catches a carry lost at digit 128, which the
frozen set and the other 69 programs let through.

compiler/check_pins.py knows the digest that run.py holds; without that it
would stop on it. The front page says that this folder, unlike the evaluator
in Rust, isn't an outside contribution.

Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_0152VVeRYHKR97f9xpTtAL9H
