# Evidence archives

Use `ARCHIVES.json` to concatenate any split parts in order and verify the SHA-256 of the result before opening. A Python concatenation on any platform is:

```python
import hashlib, json
from pathlib import Path
for entry in json.loads(Path("ARCHIVES.json").read_bytes())["archives"]:
    data = b"".join(Path(part["name"]).read_bytes() for part in entry["parts"])
    assert hashlib.sha256(data).hexdigest() == entry["sha256"]
    if len(entry["parts"]) > 1:
        Path(entry["name"]).write_bytes(data)
```

The regular archive contains per-suite capture indexes with byte ranges into the two raw streams, both complete images' build receipts, FC/O1 control logs, supplemental semantic controls, and review summary. The Linux-only probe archive contains separate receipt and raw stream indexes, gzip-compressed streams, and relocated author evidence tables; those are not replacement production tables. Sources and tools are not mixed with the raw transport streams. To replay, restore the card's sealed inputs and the same two source revisions in scratch, use the provided author harnesses as examples, and keep the recorded Windows qualification work separate.
