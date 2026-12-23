"""Successful read witness for the independently authored normalized E3 subset."""
import json
import hashlib
from reader import check,pairs,no_number,Invalid

def tree(x):
    t=type(x)
    if t is dict:return ["object",[[k,tree(v)] for k,v in x.items()]]
    if t is list:return ["array",[tree(v) for v in x]]
    if t is str:return ["string",x]
    if t is int:return ["natural",x]
    if t is bool:return ["boolean",x]
    if x is None:return ["null"]
    raise Invalid("unsupported decoded value")

def read(raw):
    status,reason=check(raw)
    if status!="ADMITTED-SUBSET":return status,reason
    try:
        # v1's acceptance precedes this second parse of the same immutable bytes.
        decoded=json.loads(raw.decode("utf-8"),object_pairs_hook=pairs,parse_constant=no_number,parse_float=no_number)
        ordered=tree(decoded)
        canonical=json.dumps(ordered,ensure_ascii=False,separators=(",",":"),allow_nan=False)
        fingerprint=hashlib.sha256(canonical.encode("utf-8")).hexdigest()
        return status,{"decoded":decoded,"ordered_tree":ordered,"canonical":canonical,"sha256":fingerprint}
    except (UnicodeError,Invalid,RecursionError,ValueError,MemoryError) as e:
        return "UNSUPPORTED","read witness unavailable: "+str(e)
