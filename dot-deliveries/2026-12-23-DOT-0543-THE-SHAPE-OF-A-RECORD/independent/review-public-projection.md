<a id="t-public-projection"></a>

## Line `public-projection`

The last line of every run that entered.

| Member | When | Form | Value |
|---|---|---|---|
| `batch` |  | text |  |
| `kind` |  | `"public-projection"` |  |
| `observer` |  | text |  |
| `private_projection_accesses` |  | list of [projection_access](#t-projection_access) | for a result all its accesses, for a failure those of all arguments in order, for a stop `[]` |
| `projection` |  | [projection](#t-projection) |  |
| `start` |  | text |  |

<a id="t-projection"></a>

### `projection`

*The text of a value*: a number is its decimal digits; a tuple is `⟨`, the texts of its fields separated by commas, `⟩`; a case is its choice, a dot, its number, `(`, the text of its payload, `)`. There are no spaces. So `⟨2,1⟩`, `⟨⟩`, `option.0(⟨⟩)`, `a.1(⟨7,order.2(⟨⟩)⟩)`. A number is a JSON number only if it is the whole result or a whole argument of a failure.

| Member | When | Form | Value |
|---|---|---|---|
| `available` | the observer is `linked-exact` | pair | what was left right after the selected event's Commit; if it never committed, what is left at the end |
| `failure` | a call was unmatched | [projected_failure](#t-projected_failure) |  |
| `later_readable_state` |  | `{}` |  |
| `public_actions` |  | `[]` |  |
| `result` | the run returned | number or text | a number as a number, anything else as its text, see above |
| `selected_debit` | the observer is `linked-exact` | pair | the debit of the selected event, `[0,0]` if it never committed |
| `stop` | the run stopped | [public_stop](#t-public_stop) |  |

<a id="t-public_stop"></a>

### `stop` in `projection`

**refused**

| Member | When | Form | Value |
|---|---|---|---|
| `axis` |  | text | `work` or `construction` |

**interrupted**

| Member | When | Form | Value |
|---|---|---|---|
| `cause` |  | text | of the schedule |

<a id="t-projected_failure"></a>

### `failure` in `projection`

| Member | When | Form | Value |
|---|---|---|---|
| `held` |  | `[]` |  |
| `payload` |  | [failure_payload](#t-failure_payload) |  |

<a id="t-failure_payload"></a>

### `payload` in `failure`

| Member | When | Form | Value |
|---|---|---|---|
| `arguments` |  | list | each as a result is shown |
| `definition` |  | text | the callee |

<a id="t-projection_access"></a>

### An item of `private_projection_accesses`

Read the shown value from the top. A number is one `natural-payload`. A tuple or case is one `construction-header`, then for each slot in order one `construction-slot` followed by everything of that child. Values met twice are read twice.

| Member | When | Form | Value |
|---|---|---|---|
| `access` |  | text | `natural-payload`, `construction-header` or `construction-slot` |
| `failure_argument` | the projection is a failure | number | which argument, from 1 |
| `observer` |  | text |  |
| `obtained_reference` | only `construction-slot` | reference | the child |
| `phase` |  | `"Projection"` |  |
| `position` | only `construction-slot` | number | from 1 |
| `reference` |  | reference | the value read; for a slot its parent |

<a id="t-pre-entry"></a>

