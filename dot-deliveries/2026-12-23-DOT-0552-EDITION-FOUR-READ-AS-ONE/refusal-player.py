"""Synthetic non-document-failure diagnostic, no actual memory allocation failure."""
import sys
sys.stdin.buffer.read()
print('out of memory',file=sys.stderr)
raise SystemExit(2)
