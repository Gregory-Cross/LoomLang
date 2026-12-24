First 100 E4 comparison preserved, 64 exact, 28 refusals, eight no text.
The initial script used splitlines() and removed LF, but the actual
843 archive entries are LF-delimited, some containing embedded CR
whitespace. After inspecting the *input* SHA (document line plus LF),
correct parser to split on LF only and restore LF. No prediction or
writer change in this panel. First test was not the exact archive bytes.
