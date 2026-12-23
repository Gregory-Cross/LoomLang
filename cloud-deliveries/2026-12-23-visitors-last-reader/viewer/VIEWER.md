# The viewer, third reading

**The repair as handed over (`next.patch`): RETURN. With the additions in `VIEWER.patch`: PASS by my own tests.** The additions are mine, so they have had no independent reader.

SOURCE. Read whole: the page, its two scripts and the repair. Every whole number of three records was changed by one, up and down, one at a time (`mut.cjs`, `log.txt`).

| Record | Changes | Noticed, as handed over | Noticed now |
|---|---|---|---|
| x + 2 (`first`) | 468 | 116 | 182 |
| the same with too little work (`stop`) | 373 | 105 | 173 |
| a choice (`larger`) | 597 | 145 | 266 |

**Why RETURN.** Three amounts that the page itself displays could be changed in silence: the price of a step that was *not* paid, the balance on a line without a price, and the sample of the longer report. A missing balance was passed over too. And the words on what the page can't notice stood there only when there was no warning.

**Added.** Nine short comparisons in `parser.js`, for: these amounts, the price under Quote, the number of payments, the first sum, and the same start labels on every line. A paragraph that always stands on the page says what is compared and what isn't, and begins "No warning doesn't mean that the record is right." The page now says *line* where it said *record*. Two old examples are replaced; all five equal today's records byte for byte.

**It still can't notice, and says so:** a wrong result, value, operand, name or count; an amount where it stands again further inside a line, as under Hold; the parts of a price; a price that is wrong wherever it stands; a missing step just before the end; a record that was made up.

**False warnings:** none of the records of edition 3. Of 2014 genuine records, 348 give a warning, all from older kinds of run: 346 have lines that the page doesn't know or lines after the ending, and 2 have a stop without a price.

**In Chromium:** 20 files and the 5 examples come out as wanted (`drive.cjs`). With two checks taken out on purpose, two files come out wrong. No sideways scroll at 360 pixels.

**The patch** goes on top of `JOINED.patch`. It adds `viewer/` and changes the words of `README.md` and `docs/start/RECORD.md`.

NOT RUN: Firefox, Safari, a phone, a screen reader.
