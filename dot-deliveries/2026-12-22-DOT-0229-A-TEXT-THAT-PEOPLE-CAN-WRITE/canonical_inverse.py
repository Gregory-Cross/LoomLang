"""Exact subset boundary. Intended only for already structurally validated E3 documents."""
from text_reader import compile_text
from text_writer import print_document

def canonical_text(raw):
    text=print_document(raw)
    if compile_text(text)!=raw:
        raise ValueError("original bytes outside canonical text-document subset; preserve original")
    return text
