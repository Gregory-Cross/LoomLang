"""Measure decoded-line construction at each request, independently of frontier yields."""
import argparse
import itertools
import json
import sys
from pathlib import Path


class Counts:
    def __init__(self):
        self.attempts = 0
        self.decoded = 0
        self.framed = None
        self.spans = []

    def built(self):
        # Whole-buffer splitting creates its line strings in the splitter.
        return self.framed if self.framed is not None else self.decoded


class Input(bytes):
    """Keep the real buffer protocol, slicing, decoder and splitter."""
    def __new__(cls, raw, counts, offset=0):
        obj = super().__new__(cls, raw)
        obj.counts = counts
        obj.offset = offset
        return obj

    def __getitem__(self, key):
        value = super().__getitem__(key)
        if isinstance(key, slice):
            start, _, stride = key.indices(len(self))
            assert stride == 1
            return Input(value, self.counts, self.offset+start)
        return value

    def decode(self, *args, **kwargs):
        state = self.counts
        state.attempts += 1
        if len(state.spans) < 8:
            state.spans.append([self.offset, self.offset+len(self)])
        decoded = super().decode(*args, **kwargs)
        state.decoded += 1

        return WatchedText(decoded, state)


class WatchedText(str):
    def __new__(cls, value, counts):
        obj = super().__new__(cls, value)
        obj.counts = counts
        return obj

    def splitlines(self, *args, **kwargs):
        lines = super().splitlines(*args, **kwargs)
        self.counts.framed = len(lines)
        return lines


def run(machine_dir):
    sys.path.insert(0, str(machine_dir))
    import assembly
    import image
    import machine

    cases = []
    def outcome(op):
        try:
            return {"status":"OK", "result": op()}
        except image.GateError as exc:
            return exc.record

    def measure(name, raw, action, count):
        state = Counts()
        observed = outcome(lambda: action(Input(raw,state)))
        plain = outcome(lambda: action(raw))
        assert observed == plain, (name,observed,plain)
        cases.append(dict(case=name, result=plain, bytes=len(raw), attempts=state.attempts,
                          candidate_strings=state.built(), expected_strings=count, observed_spans=state.spans))

    measure("first request followed by reader exit",b"head\r\nsecond\nthird\nfourth\nfifth\nsixth\n",
            lambda b:next(image.text_lines(b,"ascii",2,"review lines")),1)
    measure("one candidate over reduced bound",b"first\nsecond\nthird\nfourth\nfifth\nsixth\n",
            lambda b:list(image.text_lines(b,"ascii",2,"review lines")),3)
    mixed="a\r\nb\u2028c\rd".encode("utf-8")
    measure("all Unicode line boundaries retained",mixed,
            lambda b:list(image.text_lines(b,"utf-8",4,"review lines")),4)
    state=Counts()
    walker=image.text_lines(Input(mixed,state),"utf-8",4,"review lines")
    stages=[state.built()]
    lines=[]
    for _ in range(4):
        lines.append(next(walker))
        stages.append(state.built())
    assert next(walker,None) is None and lines==["a","b","c","d"]
    for name,entry in (("decoder listing",lambda b:assembly.dump_rows(b,0)),
                       ("saved assembly",lambda b:assembly.assembly(b,{})),
                       ("link map",lambda b:machine.link_map(b,0))):
        measure(name+" first unreadable with six physical lines",b"\x80\nnext\nthird\nfourth\nfifth\nsixth\n",entry,0)
        measure(name+" reaches 200,000 bound",b"\n"*200003,entry,200001)
    measure("unchanged required scan at first error with nontrivial suffix",b"\x80\n"+b"\n"*200002,
            lambda b:machine.link_map(b,0),0)
    bad=[c["case"] for c in cases if c["candidate_strings"]!=c["expected_strings"]]
    if stages!=[0,1,2,3,4] or state.spans!=[[0,1],[3,4],[7,8],[9,10]]:
        bad.append("four-line demand and source spans")

    # Check Unicode boundaries and surrogate-escaped failures against the former
    # reader's contract. This oracle counts lines independently of their producer.
    pieces = [b"",b"x",b"\n",b"\r",b"\r\n",b"\v",b"\f",b"\x1c",b"\x1d",b"\x1e",
              b"\x1f",b"\xc2\x85",b"\xe2\x80\xa8",b"\xe2\x80\xa9",b"\x85",b"\xc2",b"\xe2\x80",b"\xff"]
    comparisons=0
    for parts in itertools.product(pieces,repeat=3):
        raw=b"".join(parts)
        for encoding in ("ascii","utf-8"):
            ref=raw.decode(encoding,"surrogateescape").splitlines()
            for limit in (0,1,3):
                accepted=[]
                expect={"status":"OK","result":accepted}
                for i,line in enumerate(ref):
                    if any(0xdc80<=ord(c)<=0xdcff for c in line):
                        expect={"status":"INCOMPLETE","check":"undecodable listing line","line":i+1,"index":i}
                        break
                    if i==limit:
                        expect={"status":"CAPPED","check":"differential lines","index":limit,"actual":limit+1,"limit":limit}
                        break
                    accepted.append(line)
                got=outcome(lambda:list(image.text_lines(raw,encoding,limit,"differential lines")))
                assert got==expect,(raw,encoding,limit,got,expect)
                comparisons+=1
    # Both public entry paths must reject the name without asking about bytes.
    # A probe without the buffer protocol also catches a premature regex search.
    class UnreadableInput:
        def __len__(self):
            raise AssertionError("queried input length before codec selection")

        def __getitem__(self, key):
            raise AssertionError("indexed input before codec selection")

    native = "le" if sys.byteorder == "little" else "be"
    samples = [("utf-16", "a".encode("utf-16-"+native)),
               ("utf-32", "a".encode("utf-32-"+native)),
               ("utf-16", "a".encode("utf-16")),
               ("utf-32-le", "a".encode("utf-32-le")),
               ("iso8859-1", bytes([0xe9])), ("utf-8-sig", "a".encode("utf-8-sig")),
               ("no-such-loom-encoding", b""), ("latin-1", b"")]
    codec_refusals = []
    for name, raw in samples:
        refusal = {"status":"INCOMPLETE", "check":"unsupported text encoding", "encoding":name}
        for data in (raw, UnreadableInput()):
            direct = outcome(lambda:list(image.decoded_lines(data, name)))
            via_frontier = outcome(lambda:list(image.text_lines(data, name, 0, "codec")))
            assert direct == refusal and via_frontier == {**refusal, "index":0}
        codec_refusals.append({"encoding":name,"bytes_hex":raw.hex(),"direct":direct,
                               "via_frontier":via_frontier})
    for name in ("ASCII", "us-ascii", "UTF_8", "utf8"):
        assert list(image.text_lines(b"x", name, 1, "codec")) == ["x"]
    from unittest.mock import patch
    import wire
    old_fixture_path = machine_dir/"fixture"
    sys.path.insert(0, str(old_fixture_path))
    import provenance_controls
    prepared=[]
    class Key(str):
        def replace(self, old, new, *extra):
            if old=="~":
                prepared.append(str(self))
            return super().replace(old,new,*extra)
    tree={Key(k):v for k,v in (("a/b~",1),("b",2),("c",3),("d",4))}
    with patch.object(wire,"read_json",return_value=tree), patch.object(wire,"MAX_STATES",1):
        capped=outcome(lambda:wire.exact_doc(b"{}"))
    assert capped["status"]=="CAPPED" and capped["index"]==1
    if prepared!=["a/b~"]:
        bad.append("only next JSON child path constructed")
    paths=list(prepared)
    prepared.clear()
    children={"root":["a","b","c"],"a":["aa","ab"],"b":["ba"]}
    def successors(n):
        for child in children.get(n,[]):
            prepared.append(child)
            yield 1,child
    walker=provenance_controls.schedule_states("root",successors,20)
    assert next(walker)=="root" and next(walker)=="a"
    siblings=list(prepared)
    if siblings!=["a"]:
        bad.append("only next schedule successor constructed")
    order=["root","a",*list(walker)]
    assert order==["root","a","b","c","aa","ab","ba"]
    return {"status":"PASS" if not bad else "FAIL","violations":bad,"cases":cases,"four_line":{
        "lines":lines,"constructed_by_request":stages,"source_spans":state.spans},
        "splitlines_differential_comparisons":comparisons,"codec_refusals":codec_refusals,
        "related_worklists":{"json_paths_at_cap":paths,"schedule_children_after_first":siblings,"complete_schedule_order":order}}


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("machine_dir",type=Path)
    cli.add_argument("new_result",type=Path)
    args=cli.parse_args()
    report=run(args.machine_dir.resolve(strict=True))
    with args.new_result.open("x",encoding="utf-8",newline="\n") as f:
        json.dump(report,f,indent=2)
        f.write("\n")
    print(report["status"],report["four_line"]["constructed_by_request"],report["violations"])
    sys.exit(0 if report["status"]=="PASS" else 1)
