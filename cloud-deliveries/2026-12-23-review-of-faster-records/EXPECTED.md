# What I expect, written before my own runs

Base e28a039. Written after reading the writer, the four patches and the reports, before any build of mine.

1. **Bytes.** base, clean, macro, clean with macro, runs, and runs with macro write the same stdout, stderr, exit and live record on every run. A program that the emitter refuses is refused for all, since the writer isn't read before that.
2. **The limit of a record.** Whether a line goes over the limit depends only on its whole length, not on its pieces. So a sweep of small limits gives the same outcome in all writers, including the digit lines (`a1_bit`), whose text is cut at another place when it goes over.
3. **The macro.** Every argument is a constant text, a pointer or a choice between two texts, without a side effect. An argument with `++` or a call would show at once: I plant one.
4. **Escapes.** Editions 2 and 3 can't write one; only edition 1 does. So a wrong escape set passes all of editions 2 and 3.
5. **c_forms.py** reports the pointer difference of clean and nothing for macro and runs.
6. **Growth faults (A1_FAIL_AT)**: the outcome can move only for a name longer than the line's capacity, at least 256 bytes.
7. **Time.** At -O0 clean and runs save 10 to 20 % on chain, macro 5 to 10 %, both together 15 to 25 %; wide nothing.
