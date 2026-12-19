"""Read each file at its own size in M2's checker and launcher. Importing this file replaces image.py's `blob`.

M1's blob asks for its whole limit, 128 MB by default, whatever the file's size, and Python sets aside that much for
every read. One strict check reads about 600 files, so most of its time went there. The reader below gives the same
bytes and the same refusals, and asks only for the file's size and one byte more.

check_image.py and launcher.py import this file before anything from image or machine. M1's own programs never load it,
so they keep M1's reader and its bytes do not change. If image.py is ever changed to do this itself, remove this file
and its two import lines."""
from pathlib import Path
import sys

import image


def blob(path, maximum=image.MAX_FILE):
    p = Path(path)
    with p.open("rb") as f:
        size = p.stat().st_size
        image.bound(size, maximum, "file size: " + str(p))
        result = f.read(size + 1)
        # The extra byte comes only if the file grew. Read on, as M1's reader would.
        if len(result) > size:
            result += f.read(maximum + 1 - len(result))
    image.bound(len(result), maximum, "file read")
    return result


# m2_run.py loads image and machine before the launcher. Replace the names they took, too.
for _module in list(sys.modules.values()):
    if _module is not image and getattr(_module, "__dict__", {}).get("blob") is image.blob:
        _module.blob = blob
image.blob = blob
