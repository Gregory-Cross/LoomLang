"""Links and anchors of markdown files, the way GitHub reads them. Usage: check_links.py ROOT FILE..."""
import re, sys, unicodedata
from pathlib import Path
from urllib.parse import unquote
root = Path(sys.argv[1]).resolve()

def prose(text):
    """Lines outside fenced code."""
    fence = None
    for n, line in enumerate(text.splitlines(), 1):
        m = re.match(r' {0,3}(`{3,}|~{3,})', line)
        if m and fence is None: fence = m[1]
        elif m and m[1][0] == fence[0] and len(m[1]) >= len(fence): fence = None
        elif fence is None: yield n, line

def slug(h):
    h = re.sub(r'\[([^\]]*)\]\([^)]*\)', r'\1', h.strip().rstrip('#').strip()).replace('`', '')
    h = re.sub(r'(\*\*?)(\S.*?)\1', r'\2', h).lower()
    return ''.join('-' if c == ' ' else c for c in h if c in ' -_' or unicodedata.category(c)[0] in 'LNM')

def anchors(path):
    seen, out = {}, set()
    for _, line in prose(path.read_text(encoding='utf-8')):
        for a in re.findall(r'<a\s+(?:id|name)="([^"]+)"', line): out.add(a)
        m = re.match(r' {0,3}#{1,6}\s+(.*)', line)
        if m:
            s = slug(m[1]); k = seen.get(s, 0); seen[s] = k + 1
            out.add(f'{s}-{k}' if k else s)
    return out

links = with_anchor = external = bad = 0
for name in sys.argv[2:]:
    src = root / name
    for n, line in prose(src.read_text(encoding='utf-8')):
        line = re.sub(r'`[^`]*`(?!\]\()', '', line)
        for target in re.findall(r'\]\(([^)\s]+)\)', line):
            if re.match(r'\w+:', target): external += 1; continue
            links += 1
            path, _, anchor = target.partition('#')
            dest = (src.parent / unquote(path)).resolve() if path else src
            if not dest.is_relative_to(root) or not dest.exists():
                bad += 1; print(f'BROKEN LINK   {name}:{n} {target}'); continue
            if anchor:
                with_anchor += 1
                if dest.is_dir() or unquote(anchor) not in anchors(dest):
                    bad += 1; print(f'BROKEN ANCHOR {name}:{n} {target}')
print(f'{links} internal links ({with_anchor} with an anchor), {external} external not opened, {bad} broken')
if not links: sys.exit('no links selected')
sys.exit(bad > 0)
