#!/usr/bin/env python3
"""Check every {file, line, quote} entry: quote is an exact substring of that line.

Usage: quotes.py [quotes.json]   (default: the quotes.json beside this script)
"""
import json
import pathlib
import sys

here = pathlib.Path(__file__).resolve()
root = next((p for p in here.parents if (p / 'docs/design/DESIGN.md').is_file()), None)
if root is None:
    sys.exit('repository root not found')
source = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else here.with_name('quotes.json')
entries = json.loads(source.read_text(encoding='utf-8'))
if not entries:
    print('empty list')
    sys.exit(1)

cache, bad = {}, 0
for i, e in enumerate(entries):
    name, number, quote = e['file'], e['line'], e['quote']
    if name not in cache:
        path = root / name
        cache[name] = path.read_bytes().decode('utf-8').split('\n') if path.is_file() else []
    lines = cache[name]
    if not (quote and 1 <= number <= len(lines) and quote in lines[number - 1]):
        bad += 1
        print(f'MISMATCH entry {i}: {name}:{number}')

print(f'{len(entries)} entries checked, {bad} mismatched')
sys.exit(1 if bad else 0)
