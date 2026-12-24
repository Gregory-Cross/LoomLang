"""refused.py: the twelve changed texts of wrong_words.py, given to the last check of the tree LOOM_TREE on its way out of the writer. Which are refused?"""
import re, sys
import wrong_words as W
import a1_emit, calls
name = "print_image" if hasattr(calls, "print_image") else "print_image_names"; real = getattr(calls, name)
for n, (what, d, pattern, new) in enumerate(W.CASES, 1):
    met = []
    def wrong(source, *a, **k):
        t = source.decode(); m = re.search(pattern, t); met.append(1); real((t[:m.start(1)] + new + t[m.end(1):]).encode(), *a, **k)
    setattr(calls, name, wrong)
    try: a1_emit.emit(a1_emit.written(d), "production"); r = "goes out"
    except ValueError as e: r = "refused: " + str(e)
    print(f"{n:2} {what}: {r}" + ("" if met else " (this writer doesn't call the check)"))
