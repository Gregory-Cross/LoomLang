"""The seven groups of sentences, each at its place. usage: put_sentences.py TREE"""
import re, sys
from pathlib import Path
E4 = Path(sys.argv[1])/"compiler/m2/editions/E4"
def edit(f, pairs):
    p = E4/f; t = p.read_bytes().decode()
    for old, new, *k in pairs:
        k = k[0] if k else 1
        if t.count(old) != k: raise SystemExit("%s has %d times: %s" % (f, t.count(old), old[:80]))
        t = t.replace(old, new)
    p.write_bytes(t.encode())
t = (E4/"EDITION.md").read_bytes().decode()
a = t.index("For a refused document that is no byte"); b = t.index("because its storage ran out.", a)+len("because its storage ran out."); old1 = t[a:b]; assert "\n" not in old1
edit("EDITION.md", [
 (old1, "A refusal of the document gives exit 2, nothing on standard output and a message on standard error saying that the program refuses it. A refusal where the page allows the document is a difference. A crash, even without a word, a lack of storage and a compiled program at its limit on open calls give no answer. Where one cannot tell a refusal from a lack of storage, count no answer. In every such incomplete run all bytes written on standard output must agree with the beginning of the expected record, even part of a line or the whole record. For the two stops of the build in E4-e compare this way up to but excluding the stop line and check that line and all that follows by E4-e. Any difference there or in the bytes compared is a difference in the run. Otherwise the run is incomplete and never a match, even with a whole projection. Exit 0 claims a whole answer except for those two stops. A short answer with that claim is a difference. A whole right record with an exit other than 0 is incomplete. A limit that prevents an answer on any line takes neither 0 nor 2 when the program can choose, except for the two compiled stops of E4-e. Where an older page says otherwise, this page holds."),
 ("| every incomplete run of E4-e leaves one, but for the exception named there |", "| E4-e and E4-f say how much of the record must agree when a run breaks off. |"),
 ("If they aren't, or if anything but the lines that follow a stop comes after it, that is a difference.", "If the bytes before the stop differ, or the stop and the lines after it, as far as they were written, are not exactly those of a stop at `hold` there, it is a difference. A stop ordered by the schedule at that visit and boundary with that cause is judged as the ordered stop. The cause alone never identifies a limit of the build."),
 ("The *projection* is the last line of a record.", "The *projection* ends the record of a run that reaches the entry event. A pre-entry report is the whole record on its own."),
 ("What E3-e says of bytes, of the projection and of the comparer holds.\n", "What E3-e says of bytes, of the projection and of the comparer holds.\n\n**What the lines leave out.** The lines describe the steps taken. They need not give the whole program or the value of every input. A definition that was never called may be absent, and an input may appear only by name. The writer of the start supplies the labels `admission`, `admission_map`, `build` and `program` in `context`. The lines alone do not establish what those labels name. Two starts with different programs or inputs can give identical lines. The comparison in E4-f checks agreement with the expected record for a given start. It cannot tell which start was actually used. Keep the exact start document with the lines. This explanation changes neither the lines nor the receipts required by E3-e.\n"),
 ("the four parts of a round that it numbers are not", "the two parts of a round that it numbers are not")])
edit("MEMBERS.md", [
 ("| `cause` |  | text | of the schedule |", "| `cause` |  | text | the cause of the schedule, or for a stop of the build the cause given in E4-e |", 3),
 ("| `route` |  | text | the row's name |", "| `route` |  | text | the row's name alone. Both right shifts say `shr.natural`, without `near` or `far`. Use that same name in `price_row` and in the route of a committed natural right shift |"),
 ("| `operands` |  | list of reference |  |", "| `operands` |  | list of reference | the left operand's name, then the right one's, also when the two names are equal |"),
 ("### `widths` of a division\n\n", "### `widths` of a division\n\nWrite `bits(q)` under `quotient` and `bits(r)` under `remainder`, also in the Stage of a short division, where the widths are 1 and a.\n\n"),
 ("with **the highest first**. (In", "with **the highest first**. Write exactly as many digits as the width of the number, so zero is `\"0\"`. This holds for each of the two numbers of a division too. (In"),
 ("the digit read first; digit 0 has the value 1", "the digit read first; place 0 has weight 1 and its digit may be 0 or 1")])
edit("WORDS.md", [("and it says so outside the record.", "and the program says so outside the record if it can, except for the two stops of a compiled program in E4-e.")])
edit("tests/README.md", [
 ("the runner shows it and doesn't judge the words.", "the runner shows it and doesn't judge the words. For a live analysis operand no particular words are needed. The runner neither looks for “analysis as a live primitive operand” nor counts its absence."),
 ("| match | the same bytes and the same exit |", "| match | the same bytes and exit for a whole answer, with a refusal stated on standard error where one is due. If the message leaves refusal and lack of storage indistinguishable, the answer is unconfirmed and counts as incomplete, whatever the runner says |"),
 ("one line of JSON for each event and a last one with the answer.", "one pre-entry report if there is one ground, otherwise the events with their intervening lines and the final projection.")])
