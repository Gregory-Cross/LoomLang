# Expected, before the result's arguments were read

Disclosure: of REPORT.md I had seen the title, the headline and section 1 (its source list). I had not seen its list of obligations, its examples or its checker. The brief itself names some links to think about, so those are not my discovery. D is docs/design/DESIGN.md at 9485e68.

## What a run gives (SOURCE)

- D 1655, L-Eval: from eval_β(k,f,v)=w conclude gives(f,v,w), manifest {β}. D 1664: Eval settles only that, for the input and build that ran.
- D 1664-1669, L-Sound: a statement φ follows from chk(φ)=yes only with sound(chk). For a checker that is not a trusted text that claim is proved, or stays unknown and is named.
- D 754: running every case counts for a sort only with a covering fact of three kinds: declared finite with these values; declared data with these constructors; a proved claim that an enumeration misses nothing. Without one: a yes for the enumerated set, by name.
- D 754: covering says "misses nothing". It does not say "lists nothing twice" nor "lists nothing foreign". A universal survives both repeats and foreign members; a count does not. INFERENCE: for a count one needs more than the page's covering fact.
- D 797: kinds are not ranks. D 1623: out of fuel, own-stack end: unknown, never no. D 1628: every claim is about a graph; that the graph says what the text says is a claim.

## My numbered list: what a reader must accept before "the run is a proof of T"

T is a sentence of ordinary mathematics; P is the start document; R the record. "Today": what the repository has at 9485e68.

1. **Statement.** T is written with domains, conventions and scope (D 729, 4.4). Discharge: reading. Today: no publication form; nothing holds one.
2. **Statement to program.** The mathematical meaning of P, if it returns the claimed value, gives T: representation of objects by values is right, the predicate computed is the one in T. Discharge: a paper proof, or a derivation from slice 4. Today: nothing (no checked program-to-statement tool, no derivations, D 741-ish "slices 1 to 3 every claim is settled by a run").
3. **Coverage** (onto): every object of the domain is named by an enumerated value (D 754). Discharge: one of three covering facts. Today: edition 3 declares only finite choices (tags), so a covering fact for a choice comes from complete coverage at admission; nothing for a user list.
4. **No foreign members** (into): every enumerated value names an object of the domain. Needed for counts, for minima or maxima, for existence, not for a universal. Today: nothing.
5. **No repeats, or a known multiplicity** (one to one). Needed for counts only. For counts up to isomorphism: a class function and one member for each class, or orbit sizes. Today: nothing.
6. **One definition across parts.** Where one program bounds, another counts and a third checks a witness, all three need the same object, parameters, indexing and conventions. Discharge: same node, or a proved bridge. Today: nothing; labels in a start document are free strings.
7. **Text to graph.** The graph that ran is the program the reader read (D 1628). Discharge: checked correspondence, or the start document is itself declared the program and shown faithfully. Today: the start document is already the resolved graph, so for a hand-read start this is reading a JSON file; no elaborator is involved. The renderer for longer programs does not exist.
8. **Input and grant.** The handle, admission map, pool and grant in the run are those claimed; bounded universals carry their bound. Today: record echoes labels and grant, not content.
9. **The record belongs to this program and this build.** D 2750 open: "What authenticates a run record's binding to the build it names?". Expected today: record has free labels `program`, `build`, and no digest of either; so not discharged by the record; replay discharges it for whoever replays.
10. **The record is whole.** Exit code, all lines, last line LF. D 1623 and OUTCOME O4, EDITION B08: incomplete is never a return. Discharge: replay byte for byte. Today: suites compare whole bytes.
11. **The reading of the ending.** Only `result` is a return. A cut (work, construction), a host stop, an unmatched failure, a pre-entry report, exit 2 give no truth value; and a paid failure is a fact about P and not a "no" about T. Discharge: reader of the projection. Today: distinct fields.
12. **The reading of the value.** result 3 is a numeral; the text "option.0(())" must be decoded; a wrong-kind primitive returns the ordinary value none, not an error, and truncated sub hides a negative: so a returned value may be a disguised error. Discharge: part of 2, but it is easily missed. Today: nothing warns the reader.
13. **The evaluator follows its rules.** Every step of the build is right for the rules (D 1620 trusts it, in two builds which are compared). Today: ONE reference build (OCaml), plus compiled images for some starts compared byte for byte on them; the second independent evaluator of D 1605/1611 (Maude) not present. Finite suites are evidence and no proof.
14. **The rules are consistent and mean the mathematics**: add is addition, compare is order, naturals exact. The rule pages are trusted declarations (D 1613, 1627). Discharge: reading. Meter defects could only change cuts, not returned values, if 11 holds.
15. **Interning and `same`** (D 1621). Relevant only where values are compared by identity. No equality primitive for cases in E3; compare is on digits.
16. **Hash as identity** (D 1622): two contents with one hash. With contents in hand compare them; otherwise trust. For a paper proof: only needed for the archive chain.
17. **Compiled run instead of the reference run**: tracking, lowering, C compiler, runtime (D 1627, 1636, the nine obligations 4.14). Only if the counted run is the image. Today: trust by name; finite comparison on listed starts.
18. **Toolchain, loader, operating system, hardware** (D 1629): ocamlopt, C compiler and runtime of OCaml, processor. Can't be removed; diversity lowers risk. Today Windows and Linux builds agree on 904 runs.
19. **The checker's own soundness**, if the run is of a checker (D 1664-1670, five things D 1648). A second program that shares the generator's mistaken definition agrees and shows nothing.
20. **The final inference**: laws, theorems and case arguments used outside the run, including the consistency or truth of the theory in which 2 to 5 are proved (D 4.11, 4.12).
21. **The reader reads evidence the same way**: positive support is grounded (D 4.5), no assumption is no or conflict at the site; a contradictory run is a conflict and licenses nothing.
22. **No selection.** A failed or cut earlier run, or a changed program until the wished answer comes, must be told. For an exact finite theorem selection does not harm truth; for a signal, a census pattern or an estimate it does.

INFERENCE. Minimal core for a small finite theorem by replay: 1, 2, 3, 4, 5, 11, 12, 13, 14, 18, 20. For a reader who replays, 9, 10, 16 fall away for that reader's own run.
INFERENCE. "The run counts as a proof" is best read as: T has a paper proof whose one computational lemma is gives(P,v,w), and that lemma is trusted on 13, 14, 18.

## Four finite results (my own prediction, by hand, for likely examples)

Graphs on 3 labelled vertices with exactly one edge: C(3,1) = 3, of 2^3 = 8. The other three I have not seen.

## Sorting out checkers

A good checker recomputes the claimed answer from the stated definition and refuses: a wrong count with matching evidence; a truncated enumeration; repeats; a foreign member; a bound for another object; a cut called a return; same evidence listed twice as independent. Expect the likely hole to be fields that are read and compared with each other rather than with a recomputation, and prose text nobody checks.
