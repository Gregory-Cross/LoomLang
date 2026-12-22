# Size — descriptive counts, not productivity or installed-source cost

SOURCE prior LINES.md 3–30 reports 0207 34 physical/134 wrapped mathematical lines, 249 Python lines; extension estimate 93–176 wrapped math and 180–365 Python lines, excluding reader/bytes. This card has that summary, not the original 0207 file. Method: count splitlines (including blank/comment), wrapped width 96 with long-word/hyphen splitting disabled.

| Text | Physical | Wrapped 96 |
|---|---:|---:|
| Prior integrated definition | 128 | 128 |
| Prior common support | 191 | 210 |
| Prior direct | 237 | 264 |
| Prior machine | 263 | 294 |
| Prior harness | 161 | 186 |
| New integrated definition | 63 | 224 |
| New shared support | 50 | 51 |
| New direct | 176 | 202 |
| New machine | 231 | 253 |
| New generator/controls | 118 | 128 |
| New check | 65 | 77 |
| Separate tag control | 21 | 22 |
 
Form-by-form code spans below overlap; each indicates where the rule's implementation lives, not additive marginal lines. New direct + common = 226 physical; new machine + common = 281. Prior direct + support = 428; prior machine + support = 454. Difference primarily reflects pre-admitted nested syntax and a narrower record, not shortening a fully equivalent evaluator. The larger second prose restatement adds source anchors, guard closure and scope/record caveats. No honest per-form numerical estimate from 0207 was sealed; compare only to the aggregate 180–365 range, not invented per-form estimates.

| Form | Prior direct lines | Prior machine lines | New direct lines | New machine lines |
|---|---|---|---|---|
| Seed and entry | 14–18,220–237 | 8–18,241–263 | 8–14,169–176 + common 24–36 | 9–24,211–231 |
| Quote/settlement | 30–78 | 27–71 | 15–49 | 29–64 |
| Leaf/let | 191–198 | 116–122,131–134 | 105–112 | 146–166 |
| Tuple/case | 202–207 | 194–200 | 132–136 | 103–111 |
| Get/length | 208–218 | 201–212 | 137–145 | 112–122 |
| Natural arithmetic/compare | 169–190 | 213–240 | 146–168 | 123–145 |
| Analysis | 149–168 | 123–125,135–150,252–254 | 113–127 | 156–158,167–174,225–230 |
| Ordered heads / failure | 89–112 | 87–106 | 50–81 | 65–98 |
| Guard state | 123–138 | 156–175,187–192 | 82–104 | 177–208,225–230 |
| Calls/self/return | 113–122,139–148 | 74–86,107–113,151–153,176–185 | 57–81,127–132 | 65–102,175–208 |
| Projection | 228–237 | 255–263 | 169–176 + common 40–50 | 211–231 + common 40–50 |

The new code excludes admission, full catalogue syntax and host stops. Shorter source is not stronger evidence. Conditional proof and full page/line correspondence cost is separately reported.
