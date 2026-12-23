# Independent message-only reader — review

I read only `q0418/reader-packet/review.md`. No document was supplied, so physical line numbers and actual intended values are unavailable. Paths below identify members of the document being prepared.

1. `/context/program` — add the missing `program` member to the existing `/context` object. Its value must be a JSON string (the intended string is not supplied).
2. `/program/definitions/d/parameters` — replace the existing `null` value of the `parameters` member of definition `d` with a JSON array containing the intended parameters. The required contents and whether an empty array is appropriate are not supplied.
3. `/context/schedule` — add the missing `schedule` member to the existing `/context` object. Its value must be either a JSON string or a JSON object, not null; the intended alternative and its contents are not supplied.

No file name, physical line numbers, or concrete replacement values can be inferred from these three messages alone.
