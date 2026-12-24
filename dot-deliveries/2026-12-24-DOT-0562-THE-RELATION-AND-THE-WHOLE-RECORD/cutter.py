"""Lossless C preprocessing-token cutter for unspliced ASCII emitted C.
No parsing, no source or emitter dependencies. Byte offsets, trivia, exact words.
Translation-phase splices/trigraphs are OUTSIDE; comment trivia is distinct from tokens.
"""
import re
from dataclasses import dataclass
class Outside(ValueError):pass
@dataclass(frozen=True)
class Word:
    before:bytes
    value:bytes
    line:int
    at:int
_WS=re.compile(rb'[ \t\v\f\r\n]+')
_ID=re.compile(rb'[A-Za-z_][A-Za-z_0-9]*')
_NUM=re.compile(rb'(?:[0-9]|\.[0-9])(?:[eEpP][+-]|[A-Za-z_0-9.])*')
_QUOTED=re.compile(rb'(?:u8|u|U|L)?(?:"(?:[^"\\\r\n]|\\[^\r\n])*"|\'(?:[^\'\\\r\n]|\\[^\r\n])*\')')
_PUNCT=sorted(b'%:%: >>= <<= ... ## -> ++ -- << >> <= >= == != && || *= /= %= += -= &= ^= |= <: :> <% %> %: [ ] ( ) { } . & * + - ~ ! / % < > ^ | ? : ; = , #'.split(),key=len,reverse=True)
_TRI=re.compile(rb'\?\?[=/(\)\'<!>\-]')
def cut(raw):
    if type(raw) is not bytes:raise TypeError('bytes required')
    if not raw.isascii() or b'\0' in raw or re.search(rb'\\(?:\r\n|\n|\r)',raw) or _TRI.search(raw):raise Outside('line 1: outside unspliced ASCII dialect')
    words=[];i=0;line=1;trivia=bytearray()
    while i<len(raw):
        m=_WS.match(raw,i)
        if m:end=m.end()
        elif raw.startswith(b'//',i):
            m=re.search(rb'[\r\n]',raw[i+2:]);end=i+2+m.start() if m else len(raw)
        elif raw.startswith(b'/*',i):
            end=raw.find(b'*/',i+2)
            if end<0:raise Outside(f'line {line}: unterminated comment')
            end+=2
        else:
            for pat in (_QUOTED,_NUM,_ID):
                m=pat.match(raw,i)
                if m:break
            if m:end=m.end()
            else:
                p=next((p for p in _PUNCT if raw.startswith(p,i)),None)
                if p is None:raise Outside(f'line {line}: unsupported byte at {i}')
                end=i+len(p)
            word=raw[i:end];words.append(Word(bytes(trivia),word,line,i));trivia.clear();line+=word.count(b'\n');i=end;continue
        piece=raw[i:end];trivia.extend(piece);line+=piece.count(b'\n');i=end
    return tuple(words),bytes(trivia)
def join(words,end):return b''.join(w.before+w.value for w in words)+end
def values(raw):return tuple(w.value.decode('ascii') for w in cut(raw)[0])
if __name__=='__main__':
    import sys,hashlib
    raw=open(sys.argv[1],'rb').read();w,e=cut(raw);assert join(w,e)==raw
    print(len(w),len(raw),hashlib.sha256(raw).hexdigest())
