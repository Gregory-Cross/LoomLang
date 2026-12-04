"""Compatibility adapter for callers supplying an explicit field list."""
from image import require
from record_units import missing_key


def complete_rows(rows, fields, check):
    for row in rows:
        require(missing_key(fields, row) is None, check)
        yield row
