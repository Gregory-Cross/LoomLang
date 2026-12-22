"""Check actual minification removed only JSON whitespace outside strings."""
from hashlib import sha256
from pathlib import Path
import sys
from replay_cards import print_json


def outside_whitespace_removed(payload):
    kept=bytearray()
    string=False
    escape=False
    for byte in payload:
        if string:
            kept.append(byte)
            if escape:
                escape=False
            elif byte==92:
                escape=True
            elif byte==34:
                string=False
        elif byte not in (9,10,13,32):
            kept.append(byte)
            if byte==34:
                string=True
    assert not string and not escape
    return bytes(kept)


def main():
    p=Path(sys.argv[1])
    pairs=[(p/"programs"/f"H{t}.json",p/"compact"/f"H{t}.json") for t in (4,6,8)]
    pairs.append((p/"preferred/H8.json",p/"preferred/H8.min.json"))
    for left,right in pairs:
        a,b=left.read_bytes(),right.read_bytes()
        assert outside_whitespace_removed(a)==b
        print(print_json(dict(readable=str(left.relative_to(p)),compact=str(right.relative_to(p)),
                         before_bytes=len(a),after_bytes=len(b),minified_sha256=sha256(b).hexdigest(),
                         only_json_whitespace_changed=True,ceiling=16_300,advisory_pass=len(b)<=16_300)))


if __name__=="__main__":
    main()
