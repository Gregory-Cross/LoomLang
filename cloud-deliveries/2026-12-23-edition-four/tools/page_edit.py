"""page_edit.py PAGE_FOLDER : the page after all-yes.patch of its review -> the final page."""
import sys,json,re
from hashlib import sha256
from pathlib import Path
P=Path(sys.argv[1])
def ed(f,*prs):
    p=P/f; t=p.read_bytes().decode()
    for a,b in prs:
        assert t.count(a)==1,(f,t.count(a),a[:90]); t=t.replace(a,b)
    p.write_bytes(t.encode())
ed("EDITION.md",
 ("Only that of a funded division is written out (DIVISION); for the other rows γ and the ranges of E4-b are the whole rule.","Only those of the two divisions by a positive number are written out (DIVISION); for the other rows γ and the ranges of E4-b are the whole rule."),
 ("these were frozen with E3, and `git show c1f40aeb40467b6e77f950908966bce31647fa67` prints them","these were frozen with E3. `git show c1f40aeb40467b6e77f950908966bce31647fa67` prints them: that is Git's name for these bytes, not for a commit"),
 ("natural numbers and `null` alone. A number","natural numbers and `null` alone, so `true` and `false` never occur. A number"),
 (" a limit that E3 took over from its reader. So `true` and `false` never occur."," a limit that E3 took over from its reader."),
 ("E3-a gives that framing, and whoever starts an image supplies it.","E3-a gives that framing with a limit of its own, and whoever starts an image supplies it."),
 ("The grant has `W`, `C`, both or none; if one is missing, that is a ground (E3-d).","The grant is there and has no other members than `W` and `C`. If one of them or both are missing, that is a ground (E3-d) and no document error."),
 ("The number 0 is `[\"natural\",1,\"0\"]` and nothing else.","In this form the number 0 is `[\"natural\",1,\"0\"]` and nothing else; in decimal it is `0`."),
 ("No other member of an old operation changes.","Apart from this table, the names of E4-c and MEMBERS nothing changes for an old operation."),
 ("γ counts the steps of the step schedule; for `divmod.short` and `divmod.zero` the price is more than they need (DIVISION, section 3).","γ counts the steps of the step schedule; for `divmod.zero` it is 1 whatever is done (DIVISION, section 3)."),
 ("| `divmod.short` | y > 0, a < b | a+4 | bits(2(a+b+2)) | 8p | 2R | a+4 |","| `divmod.short` | y > 0, a < b | a+4 | bits(2(a+b+2)) | 8p | R | a+4 |"),
 ("together R+1 steps. For a shift","together R+1 steps. A short division has one pass over its R cells: a digits of the remainder, one digit 0 and three cells for the tuple. For a shift"),
 ("2·2 costs [56,3] and 3·3 costs [56,4].","2·2 costs [56,3] and 3·3 costs [56,4]. 1 ÷ 2 costs [45,5], and 13 `and` 6, which is 4, costs [34,3]."),
 ("**A division by a positive number forms three**.","**A division by a positive number forms three.**"),
 ("**No room for the buffer**.","**No room for the buffer.**"),
 ("It says outside the record which limit it met, and at which site and visit if it stands at an event.","It says outside the record which limit it met, and at which site and visit if it stands at an event. If it has no means left to say so, or breaks off without a word, it is incomplete all the same."),
 ("and a line that differs is a difference. A limit on","and a line that differs is a difference. A last line that was cut off counts as part of no record; the lines before it are compared. A limit on"),
 ("A limit is never told as a refusal for work or construction.\n","A limit is never told as a refusal for work or construction. The bound of a compiled program on its open calls is judged by E3-g and not by this paragraph: such a run writes a stop of its own at the call that doesn't fit, and never counts as agreement. Its whole lines before that stop must be those of the expected record too.\n"),
 ("At most 64 arrays and objects are open at one place,","At most 64 arrays and objects are open at one place, the outermost object and an empty one counted,"),
 ("| the 41 rows as data |","| the sixteen new rows as data, and the digest of E3's descriptor, which has the other 25 |"),
 ("| E3-h, E3-e | digits that are read","| E3-a | \"If another page differs from this one for these two names in any other way, whether it names them or not, report it and rely on neither.\" | where a page of `docs/spec/evaluator/` differs from E4, E4 holds (E4-h) |\n| E3-e | \"Only proven output failure permits a strict prefix, always incomplete.\" | every incomplete run of E4-e leaves one |\n| E3-h, E3-e | digits that are read"),
 ("it is [w,s], where s is the number of S, below, if S has only one, else `null`","it is [w,s], where s is the one number in S, below, or `null` if S has more"),
 ("[w−W, d], where d is the number of D, below, if D has only one, else `null`","[w−W, d], where d is the one number in D, below, or `null` if D has more. So one can be `null` and the other not"),
 ("Compare one fresh run for each observer: all bytes of the output, and the exit.","Compare one fresh run for each observer: all bytes of the output, and the exit. For a refused document that is no byte and exit 2. An incomplete run is judged by E4-e, also one that wrote no line and ended with exit 2 because its storage ran out."),
 ("It writes no line, and its exit isn't 0.","It writes no line, its exit isn't 0, and this never counts as agreement."),
 ("| DIVMOD | a pass clears the buffer and makes a rounds, for 8a(b+1)+2R steps | DIVISION, section 1 |","| DIVMOD | a pass clears the buffer and makes a rounds, for 8a(b+1)+2R steps | DIVISION, section 1 |\n| DIVMOD | a division of a shorter number has 2R steps | R |\n| DIVMOD | a division refused for work can have from 5 to R constructions | S in E4-b |"),
)
ed("DIVISION-PRICE.md",
 ("Section 1 is part of the rules: it fixes the step schedule that the row `divmod.funded` pays for. Section 2 proves that the schedule is right and that the price covers it, and adds no rule. The owner has decided that a division costs the exact count of these steps.","Section 1 is part of the rules: it fixes the step schedules that the rows `divmod.funded` and `divmod.short` pay for. Section 2 proves that they are right and that the prices cover them, and adds no rule. The owner has decided that γ of a division by a positive number is the exact count of the steps that its schedule reserves."),
 ("one that is refused for construction has done the first pass.","a funded one that is refused for construction has done the first pass, and a short one none."),
 ("| d > 0, a < b | w = a+b+3(a+4)+8p, c = a+4 |","| d > 0, a < b | p = bits(2(a+b+2)), R = a+4, T = 8p, **γ = R**; w = a+b+2(a+4)+8p; c = a+4 |"),
 ("## 2. The theorem\n","""**The schedule for a < b.** Then n < d, so q = 0 and r = n, and the headers alone give c = 3+1+a = R. There is one pass and no buffer:
1. *Remainder.* One sweep, places a−1 down to 0 of n, a actions. Each reads the digit and forms that digit's cell of r.
2. *Quotient.* One action: form the one cell of q, the digit 0.
3. *The pair.* Three actions, as in (iv).

These are a+4 = R actions. All are carried out, and each forms one cell. No digit of d is read.

## 2. The theorem
"""),
 ("## 3. What is not claimed","""**Which constructions occur** for a ≥ b. If b = 1, then d = 1, q = n and r = 0, so c = a+4. If b ≥ 2, then c is never below max(5, a−b+4): c ≥ 3+1+1, and for a > b the quotient has at least a−b digits, since n ≥ 2^(a−1) and d < 2^b give n/d > 2^(a−b−1). Every number from max(5, a−b+4) to R occurs, but 7 for a = 3, b = 2. Write s = 2^(K−1) and t = 2^(b−1).
- K = 1. 5: n = d. 4+j for 2 ≤ j < b: d = t and r = 2^(j−1). b+4: n = t, d = t+1.
- K ≥ 2. K+3: d = 2t−1 with q = 1, r = 1 for K = 2, and with q = s−1, r = 0 for K ≥ 3; n has a digits, since for K ≥ 3 st−s−2t+1 = (s−2)(t−1)−1 ≥ 1. K+3+j for 1 ≤ j < b: d = t, q = s and r = 2^(j−1), so n = st+r. R = K+b+3 needs q ≥ s, r ≥ t and so d ≥ t+1: the least such n is s(t+1)+t, and it has a digits exactly if s+t < st. That fails only for s = t = 2, which is a = 3, b = 2. ∎

**The short division.** a < b gives n < 2^a ≤ 2^(b−1) ≤ d. So q = 0 and r = n are the one pair with n = dq+r and 0 ≤ r < d, and c = 3+bits(0)+bits(n) = a+4 = R. The schedule has a+1+3 = R actions for every such n and d, and γ = R, so w ≥ R covers them. The pass needs a place in n below a, the number of cells formed, at most R, and one digit. With P as above all are below P < 2^p, so three of the eight fields of T are enough. T stays 8p, as in the owner's decision only the steps change. ∎

The smallest case: 1 ÷ 2 has a = 1, b = 2, p = bits(10) = 4, R = 5, T = 32 and γ = 5, so w = 1+2+5+32+5 = 45 and c = 5.

## 3. What is not claimed"""),
 ("- **Nothing on the other two rows.** For a < b and for d = 0 the price is more than the steps need.","- **Nothing on the row for d = 0.** Its γ is 1 and doesn't count the three cells of the tuple, which R pays for."),
)
d=(P/"descriptor.json").read_bytes().decode()
a='"divmod.short":{"R":"a+4","T":"8*p","c":"a+4","gamma":"2*R"'; assert d.count(a)==1
(P/"descriptor.json").write_bytes(d.replace(a,a.replace('"2*R"','"R"')).encode())
t=(P/"EDITION.md").read_bytes().decode()
for f in ("MEMBERS.md","DIVISION-PRICE.md","descriptor.json"):
    h=sha256((P/f).read_bytes()).hexdigest(); t,n=re.subn(r"(\(%s\) \| `)[0-9a-f]{64}`"%re.escape(f),lambda m:m[1]+h+"`",t); assert n==1,f
(P/"EDITION.md").write_bytes(t.encode())
(P/"checks.json").write_text(json.dumps({"descriptor_sha256":sha256((P/"descriptor.json").read_bytes()).hexdigest()},separators=(",",":"))+"\n")
