# Fixed mutation table — ordinary, ten starts per row

| Mutation | Actual exit/outcome (all ten) | Representative exact message | Edited path | Reported location / disposition | Smallest observed example among ten (not global minimum) |
|---|---|---|---|---|---|
| healthy | 0 return ×10 | {'later_readable_state': {}, 'public_actions': [], 'result': 17} | (none) | no fault | 01-healthy.json (645 B) |
| typo-grant | 2 tool-error ×10 | program: unknown member grnat at /grnat | /grant | return | 01-typo-grant.json (645 B) |
| missing-program | 2 tool-error ×10 | program: missing member program at /program | /program | exact fault path | 00-missing-program.json (482 B) |
| number-as-text | 2 tool-error ×10 | program: expected a natural at /grant/W | /grant/W | exact fault path | 01-number-as-text.json (647 B) |
| negative-work | 2 tool-error ×10 | program: start document: unexpected byte at byte 337 (/grant/W) | /grant/W | exact fault path | 01-negative-work.json (643 B) |
| leading-zero | 2 tool-error ×10 | program: start document: noncanonical natural at byte 338 (/grant/W) | /grant/W | exact fault path | 01-leading-zero.json (646 B) |
| missing-comma | 2 tool-error ×10 | program: start document: expected ',' or '}' at byte 333 (/grant/C) | /grant/C | scanner boundary at adjacent member/parent | 01-missing-comma.json (645 B) |
| extra-comma | 2 tool-error ×10 | program: start document: expected '"' at byte 333 (/grant) | /grant | scanner boundary at adjacent member/parent | 01-extra-comma.json (646 B) |
| duplicate-grant | 2 tool-error ×10 | program: start document: repeated member grant at byte 333 (/grant) | /grant | scanner boundary at adjacent member/parent | 01-duplicate-grant.json (656 B) |
| pool-as-text | 2 tool-error ×10 | program: unknown pool entry form at /pool/v2 | /pool/v2 | exact fault path | 01-pool-as-text.json (647 B) |
| unknown-literal | 2 tool-error ×10 | program: literal outside the pool at d.n1 at /program/definitions/d/sites/n1/1 | /program/definitions/d/sites/n1/1 | exact fault path | 01-unknown-literal.json (646 B) |
| entry-typo | 2 tool-error ×10 | program: unknown definition dd at /program/entry | /program/entry | exact fault path | 01-entry-typo.json (646 B) |
| root-typo | 2 tool-error ×10 | program: unknown site d.n00 at /program/definitions/d/sites/n00 | /program/definitions/d/root | target missing-site locus (not root field) | 01-root-typo.json (646 B) |
| site-tag-typo | 2 tool-error ×10 | program: unknown site form at /program/definitions/d/sites/n0/0 | /program/definitions/d/sites/n0/0 | exact fault path | 01-site-tag-typo.json (645 B) |
| primitive-typo | 2 tool-error ×10 | program: unknown E3 primitive at /program/definitions/d/sites/n0/1 | /program/definitions/d/sites/n0/1 | exact fault path | 00-primitive-typo.json (649 B) |
| missing-parameters | 2 tool-error ×10 | program: missing member parameters at /program/definitions/d/parameters | /program/definitions/d/parameters | exact fault path | 01-missing-parameters.json (626 B) |
| visit-zero | 0 return ×10 | {'later_readable_state': {}, 'public_actions': [], 'result': 17} | /selection/2 | ordinary ignores selection | 01-visit-zero.json (645 B) |
| selection-typo | 0 return ×10 | {'later_readable_state': {}, 'public_actions': [], 'result': 17} | /selection/1 | ordinary ignores selection | 01-selection-typo.json (646 B) |
| visit-two | 0 return ×10 | {'later_readable_state': {}, 'public_actions': [], 'result': 17} | /selection/2 | ordinary ignores selection | 01-visit-two.json (645 B) |
| offered-typo | 0 pre-entry-report ×10 | unadmitted-handle | /offered/0 | structured offered locus | 01-offered-typo.json (646 B) |
| zero-work | 0 semantic-stop ×10 | {'later_readable_state': {}, 'public_actions': [], 'stop': {'axis': 'work'}} | /grant/W | resource outcome | 01-zero-work.json (642 B) |

Linked-exact supplementary panel: visit-zero → configuration report visit-zero with selection locus; selection-typo → configuration report unknown-occurrence with selection locus; both exit0 ×10. Visit-two result unchanged, selected_debit [0,0] with final availability (10/10). Healthy linked controls 10/10 return.
