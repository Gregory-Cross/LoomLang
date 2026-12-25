#!/usr/bin/env python3
"""The whole list and, behind it, the four steps of this folder, on a new clone. One command:

    python -B add.py WHOLE_LIST SOURCE NEW_FOLDER [what apply.py of the whole list takes: --yes 1,3,4 --not 23]
    python -B add.py --behind CLONE WHOLE_LIST    only the four steps, on a clone in which apply.py has put the whole list; nothing else there is touched

WHOLE_LIST is the folder cloud-deliveries/2026-12-24-whole-list with its apply.py, which does the work here too: it looks at the digest of each patch, at each file before
and after, and stops at the first difference. SOURCE and NEW_FOLDER are as there. Needs Python 3.9 and git."""
import importlib.util, json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    behind = sys.argv[1:2] == ["--behind"]
    if len(sys.argv) < 4:
        sys.exit(__doc__)
    folder, place = (sys.argv[3], sys.argv[2]) if behind else (sys.argv[1], sys.argv[3])
    spec = importlib.util.spec_from_file_location("whole_list", Path(folder).resolve() / "apply.py")
    whole = importlib.util.module_from_spec(spec); spec.loader.exec_module(whole)
    if not behind:
        if "--until" in sys.argv or "--show" in sys.argv:
            sys.exit("the four steps go behind the whole series")
        sys.argv = ["apply.py", *sys.argv[2:]]
        whole.main()                                                # ends the program if anything differs
    clone = whole.Clone(Path(place).resolve())
    if clone.git("status", "--porcelain").strip():
        whole.stop("the clone isn't clean")
    first, whole.HERE = clone.line("rev-parse", "HEAD"), HERE
    for row in json.loads((HERE / "plan.json").read_text(encoding="utf-8")):
        files = clone.patch("series", row)
        clone.commit(row["message"], row["name"])
        for path, ident in clone.blobs(list(files)).items():
            if ident != files[path][1]:
                whole.stop(f"after {row['name']}: {path} came out differently")
    whole.look(clone, first)
    print("The four steps from the bytes of a file are in too.")


if __name__ == "__main__":
    main()
