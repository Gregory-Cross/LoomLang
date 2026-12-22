"""Does a bundle hold just the files that GCC reads for its image? The reader of the build refuses any other (production_profile.py, "A1 complete
local source set"). python -B bundle_files.py NEW_FOLDER     Only the preprocessor runs. Hold the build slot and the memory cap.
One start of A-1, two of edition E2 and one of E3, in both modes. The control puts every header into every bundle: that must be seen for A-1."""
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "machine")]
import a1_bundle
from c_forms import FLAGS, TOOLS, pinned

STARTS = {"A-1": "frozen/A1/batch-C/starts/DC1.json", "E2, a tuple": "frozen/A1/addenda/E2-A2A/starts/width-deep.json",
          "E2, length": "frozen/A1/addenda/E2-A2B/starts/Rlength.json", "E3": "editions/E3/mixed/G28.json"}


def differ(folder, start, mode):
    """The files that only the bundle has, and those that only GCC reads."""
    units, _ = a1_bundle.bundle((HERE.parent / start).read_bytes(), mode, None, int(mode == "development"))
    folder.mkdir(parents=True)
    for name, text in units.items():
        (folder / name).write_bytes(text)
    rules = subprocess.run([str(TOOLS[0][0]), *FLAGS, "-MM", *sorted(n for n in units if n.endswith(".c"))], cwd=folder, capture_output=True, text=True, check=True).stdout
    read = {Path(word).name for word in rules.replace("\\\n", " ").split() if not word.endswith(":")}
    return sorted(set(units) - read), sorted(read - set(units))


def main():
    out = Path(sys.argv[1])
    out.mkdir(parents=True)
    assert pinned(), "another GCC"
    rows = [(name, mode, *differ(out / str(i) / mode, start, mode)) for i, (name, start) in enumerate(STARTS.items()) for mode in ("production", "development")]
    a1_bundle.LATER.clear()
    control = differ(out / "control", STARTS["A-1"], "production")
    print(json.dumps(dict(rows=rows, control=control), indent=1))
    return int(any(a or b for _, _, a, b in rows) or "a1_order.h" not in control[0] or bool(control[1]))


if __name__ == "__main__":
    sys.exit(main())
