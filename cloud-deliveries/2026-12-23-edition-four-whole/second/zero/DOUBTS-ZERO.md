# Doubts on the page with `shl.zero`

Pages read: E4 EDITION.md `a5431bb9…`, MEMBERS.md, DIVISION-PRICE.md, descriptor.json, WORDS.md, and E3's EDITION.md. The table of files names the true digests. No finding makes a byte of a record undecided for the two programs: both took the same reading from separate code.

1. **must · EDITION E4-i, the second example · contradicts E4-b.** The words before it are new, the JSON is still the old one. It has `"kind":"point-interval"` twice, `point`, `"minimum":0` and `"classification":"undetermined"`. By E4-b "S and D" and "The certified stop" it is an interval, `minimum` is D's lower end, and the class is `short` (the least number of D is 8 > 0). "The rules above hold if a line should differ from them" saves the rule, but the kind is one that MEMBERS no longer has. Only `width_evidence` is wrong. Proposed, and written so by both programs (start `shl-zero-one-certified`):

   `"width_evidence":{"classification":"short","deficit_image":{"kind":"interval","lower":{"minus":1,"plus":1,"power":3},"upper":{"minus":2,"plus":1,"power":4}},"exact_deficit":null,"exact_width":null,"minimum":{"minus":1,"plus":1,"power":3},"possible_widths":{"kind":"interval","lower":{"minus":0,"plus":1,"power":3},"upper":{"minus":1,"plus":1,"power":4}},"symbolic_deficit":` and the rest as it stands.

2. **should · EDITION E4-b, "What a quote may use" · two readings for 0 shifted by a tuple or a case.** "The left operand of `shl` is classified in the same way and before anything else: if it is 0, the row is `shl.zero`, whatever the amount and W are." Taken by its words, 0 shifted left by ⟨⟩ is `shl.zero`. "If an operand is a tuple or a case, the result is the admitted none", the table's "For two numbers" and the descriptor's "two numbers, x = 0 by the zero mark" say `shl.wrong-kind`. Reading taken by both: `shl.wrong-kind`. Proposed: "If both operands of `shl` are numbers, the left one is classified in the same way and before W is looked at: if it is 0, the row is `shl.zero`, however long the amount is." And under "What an operation gives": "This holds for `divmod` also if the divisor is 0, and for `shl` also if the left operand is 0."

3. **should · WORDS, "A shift" · a wrong price.** "5 shifted left by 3 is 40, for [40,6]". γ is now b+R, so w = 3+2+6+20+8 = 39. Proposed: "for [39,6]". The other prices of WORDS are right, [25,1] too.

4. **may · WORDS, head · not quite true.** "Work depends only on how many binary digits the operands have." 0 and 1 both have one digit, but 0 shifted left by 0 costs [16,1] and 1 shifted left by 0 costs [23,1]; `divmod` by 0 and by 1 differ too. Proposed: add "and, for the left operand of `shl` and for a divisor, on whether it is 0."

