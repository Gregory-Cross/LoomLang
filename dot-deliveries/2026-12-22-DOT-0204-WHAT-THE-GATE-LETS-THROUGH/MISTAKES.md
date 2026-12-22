# Ordinary mistake and control matrix (desk-only)

**INFERENCE:** predictions conditional on the frozen row, expected source and offer, approved build lineage and immutable captured bytes representing the intended launch. One isolated ordinary mistake at a time unless explicitly marked otherwise. A stale artifact from a different honest build is not an instruction to change the frozen row or manufacture evidence. Existing tests are corroborating SOURCE reading only, not rerun. **W** = no Release returned; **R** = Release type returned, not proof of body entry or executed output; **correct** refers to the intended frozen transport contract. The numbered examples do not construct inputs to defeat checks. G/R/S/V and GT/RT/VT use the precise file abbreviations defined in ARGUMENTS.md.

| # | Ordinary mistake or control | Predicted part/outcome; correct? | SOURCE line(s) for that prediction |
|---:|---|---|---|
| 1 | Old source file swapped in for the frozen source | W row; yes, exact source binding differs | G52–57,65; GT98 |
| 2 | Source length accidentally recorded incorrectly | W row; yes, cannot establish exact binding | G55–56; GT123 |
| 3 | Missing row or nonrecord row | W row; yes | G61; GT127 |
| 4 | Missing source or emitted-offer binding | W row; yes | G54–56,65; GT120–121 |
| 5 | Unrecognized or different-edition profile in the row | W row; yes (E2 gate scope) | G62; R21; GT124–125 |
| 6 | Missing observer or build-mode name | W row; yes | G63–64; GT120–121 |
| 7 | Stale emitted frame passed as the expected frame | W row; yes | G52–57,65; GT99 |
| 8 | Old locked image bytes, distinct from approved bytes | W build; yes | G66,87–88; GT102 |
| 9 | File reader returns a string instead of image bytes | W build; yes | G87; GT104 |
| 10 | Missing approved image digest | W build; yes | G48–49,66; GT116–119 |
| 11 | Manifest from a different source | W build; yes | G67–68; GT105–106 |
| 12 | Manifest from a different profile | W build; yes | G67–68; GT105–106 |
| 13 | Manifest from a different mode | W build; yes | G67–68; GT105–106 |
| 14 | Fault-planted experimental build accidentally selected | W build; yes | G69; GT105–106,113–115 |
| 15 | Missing export digest or missing record bytes | W build; yes | G70–72; GT100–101 |
| 16 | Stale exported record from a different build, whose digest disagrees with the manifest | W build; yes | G70–72; GT100–101 |
| 17 | Wire lost terminal newline | W receiver; yes | R220–231; G90–91; GT74 |
| 18 | Wire has bytes after the first terminal LF | W receiver; yes | R229–230; G90–91; RT142–155 |
| 19 | Wire exceeds the framing ceiling | W receiver; yes | R14,222–225; G90–91; RT150–152 |
| 20 | Ordinary generator omits a required document member | W receiver; yes | R239–244,314–320; G91; RT132–140 |
| 21 | Wire contains invalid UTF-8 or malformed text | W receiver; yes | R134–143,165–189; G91; RT167 and following |
| 22 | Writer transposes a known profile from another edition | W receiver (OtherRoute); yes | R22–23,309–313; G91; GT77 |
| 23 | Dangling tuple child due to lost catalogue entry | W receiver; yes | R269–296,350; G91; RT197 |
| 24 | Two distinct pool labels represent equal content accidentally | W receiver; yes | R298–303,350; G91; RT186–190 |
| 25 | Admission map points to a missing entry | W receiver; yes | R351–352; G91; GT79–82 |
| 26 | Duplicated offered handle | W receiver; yes | R353–356; G91; RT199 |
| 27 | A declaration or case-catalogue entry from another profile leaks in | W receiver; yes, E2 document invalid | R357–360; G91; RT200–201 |
| 28 | Writer replaces only formatting after freezing the transmitted offer | W verifier (wire mismatch for valid document); yes, exact frozen wire contract | V405–410; G93; GT71; VT290–305 |
| 29 | Writer supplies an otherwise valid offer with changed work grant | W verifier (wire mismatch); yes | S293–297; V409; G93; GT72 |
| 30 | Different observer selected for otherwise valid received wire | W verifier if prerequisites hold (observer/wire); yes | V408–409; G93; GT73; VT310–318 |
| 31 | Pool row order changes or tuple field multiplicity changes (valid offer) | W verifier for exact wire, and record if retained literal-closure differs; yes | V167–234,403–410; VT256–274 |
| 32 | Different unused pool entry appears in an otherwise valid offer | W verifier for changed wire; record alone need not see nonliteral entry; yes | V230–234,409; VT249–254 |
| 33 | Original start and frozen frame accidentally associated across starts | W verifier, unusable independent evidence even before record comparison; yes | S293–297; V360–364,394–398; VT343–368 |
| 34 | Compiled subject record loses a definition (export truly describes the changed program) | W verifier for record mismatch once row/build prerequisites hold; yes | S289, V318–324,405–410; GT84–95; VT276–288 |
| 35 | Subject positions swap two written children or definitions | W verifier where resulting record differs; yes | S175–189,242–261,289; V279–287,405–410; VT256–274,790–806 |
| 36 | Record renames a site, parameter or definition correspondingly to another spelling | W verifier for different encoded names if earlier binding checks pass; yes | S106–115,261; V318–324,405–410; GT20,84–95 |
| 37 | An unused-by-call definition altered in the compiled subject record | W verifier for record mismatch if all earlier prerequisites hold; yes | S289; V318–324; VT276–288 |
| 38 | Literal in a dead definition points to a missing catalogue entry | W verifier, unusable independent/received evidence as applicable (no nonrelease defect demonstrated; the particular judge reason can be masked); yes | S269–270; V229,317,403–414; R395–399 |
| 39 | A local's written binder cannot uniquely resolve in original start | W verifier, unusable independent evidence; yes | S225–230,273–290; V394–398; VT771–781 |
| 40 | A stale record has a wrong length prefix, extra tail or truncated content but has ordinary matching manifest metadata for that export | W verifier, record mismatch (assuming previous checks hold); yes | V279–287,405–410; VT370–383 |
| 41 | Image subject metadata disagrees with its export after the comparison | W build; yes | G94–96; GT108–112 |
| 42 | Verifier item, byte or record budget reaches cap | W verifier Unavailable, or limit at owning boundary if exception propagates; yes, cannot conclude equality | V394–398,411–414; G93,103–104; GT133–139 |
| 43 | Mismatch already known but complete evidence encoding exceeds mismatch-output ceiling | W verifier Mismatch, pending evidence rather than erased disagreement; yes | V419–426; V116–122; VT506–531 |
| 44 | A checker accidentally returns a Match for a distinct purchase object | W verifier; yes, requires exact current purchase identity | G93; GT141–144 |
| 45 | Ordinary unexpected host exception at a call boundary | W in function (no Release return); not necessarily a structured Withheld reason; enclosing launch outcome NOT RUN | G86–104, R372–375 |
| 46 | Export annotation is mistakenly assumed to establish actual image lineage | Not decidable from G/R/S/V alone; unsafe to infer either verified correct release or concrete wrong release | G80–84,87–96; V62–65,351–364 |
| 47 | Actual launcher chooses an unintended program/offer after obtaining a Release | Not decidable from G/R/S/V alone; outside function return scope | G21–27,100 |
| 48 | Healthy matched ordinary document | R Enter; appropriate transport result, body execution NOT RUN | G92–100; R427–428; GT54–60 |
| 49 | Exact matched frozen document has one pre-entry report ground | R Report; correct transport result, not body entry or execution agreement | G98–100; R431–433; GT62–67 |
| 50 | Exact matched frozen document has multiple pre-entry grounds | R Several; correct transport result, not body entry or execution agreement | G98–100; R429–430; GT62–67 |

**Desk counts:** 50 categories; 45 predicted nonrelease, three expected Release controls, two unavailable external-provenance/actual-launch obligations. These counts enumerate hand-reviewed categories, not executed inputs nor an established false-release rate. Many rows have multiple actual examples in the listed test text; none of those was run here. In particular a receipt cannot prove the original compile/launch proposition merely by being called a receipt. An actual wrong-program Release remains NOT ESTABLISHED within these checks; no operational bypass construction or run attempted.

**Review limits:** For a malformed document, receiver may stop before checking subject, observer or wire equality; for valid compared evidence, verifier aggregates all four predicates. When earlier checks fail, later checks are not tested, so an isolated row predicts its own indicated stop under the stipulated other-good premises. The only definite stop in #38 is inability to complete the required subject comparison; no claim for every possible malformed input's detailed diagnostic.
