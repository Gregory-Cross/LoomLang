# Ten benign mathematical alternatives (frozen before checking)

**PROPOSED** — Compare these wrong logical rules with ordinary arithmetic and ordinary valid values. They are not edits to native C, memory tests, fault triggers, or proposals about inducing wrong code. They show why the stated arithmetic/record conventions matter. All numeric pairs are deliberately tiny. "Smaller" here means small hand controls, not a proved global minimality result unless noted.

| ID | Wrong mathematical rule | Ordered input | Healthy result | Wrong result |
|---|---|---|---|---|
| B1 | Logical zero has zero digits | Add(0,0) | width 1 | 0 |
| B2 | Natural floor subtraction is unrestricted signed subtraction | Sub(0,1) | 0 | -1 |
| B3 | Subtraction is symmetric in the argument order | Sub(0,1) | 0 | 1 |
| B4 | Addition always consumes the maximum possible result-width quote for construction | Add(0,0) | width 1 | 2 |
| B5 | Digitwise parity alone equals sum | Add(1,1) | 2 | 0 |
| B6 | Equal storage word counts determine equality | Compare(0,1) | less | equal |
| B7 | Equal logical widths determine equality | Compare(0,1) | less | equal |
| B8 | Equal widths compare from the low end first | Compare(5,6) | less | greater |
| B9 | Compare the natural's ordinary decimal strings lexically | Compare(2,10) | less | greater |
| B10 | Print the low-first input convention as the high-first witness | Add(1,1) | "10" | "01" |

B1/B4 jointly distinguish logical width and reserved maximum. B6/B7 share an observation on this small pair but make different claims (stored word length vs bit width). B8 is a separate read-order rule. B9 does not exercise any actual formatter. B10 is a mathematical rendering convention only. Other requested forms (overlap/length boundary faults, malformed memory states, actual changed runtime functions, hidden ABI defects) are NOT RUN. Nominal mutation adequacy is not established.
