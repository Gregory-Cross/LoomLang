# Line audit: bound draft tool/run_sheet.py
The draft uses an independent tempfile/FD architecture and verdict instead of my earlier threaded capture and strict Lines decoder. Common helpers are routine; review applies to rewrite, not self-review of 0540.

| Lines | Promise served / finding |
|---|---|
|1–6|CLI documentation and statuses.|
|7–9|Stdlib and arbitrary natural decoding; host cap needed.|
|10|Polling time/size limits; not hard resource caps.|
|11|Tests-only launcher; serves tests rather than visitor promise.|
|12–14|File names, terminal kinds, diagnostic heuristic.|
|15–18|Separators, refusal and SHA/size.|
|19–22|Fixture key and fallback.|
|23–30|Process cleanup, known escaped-child and Windows parent limitations.|
|31–34|Binary before-read and script rejection, not atomic binary identity.|
|35–38|Private temporary start and output, counted argv.|
|39–45|Wait, time/size polling, stop group. May overshoot.|
|46–49|Offset, captures, after-read executable hash. Offset is not proof of reading. Reads whole temp output after cap.|
|50–55|Classify stopped/offset; local sheet claims are not attested.|
|56–59|Diagnostic and exit tests, initialize scan.|
|60–63|Labels, JSON framing. BUG discards last byte without LF check. Duplicate members accepted.|
|64–65|Grant and adjacent paid counts; optional fields default. Not a full wire checker.|
|66–68|Terminal kind/order and stop schedule; BUG accepts missing/empty projection.|
|69–70|Malformed data and ending wording. Missing report KeyError outside verdict handler, CLI No.|
|71–76|Initial folder exclusivity and capture failure handling.|
|77–80|Store three files and last sheet; ordinary writable opens follow actor-inserted symlinks. No atomic sheet publication.|
|81–86|Check file digests and verdict, not authenticity.|
|87–93|Repeat and report binary identity, byte comparison. BUG omits input offset.|
|94–98|CLI arity and status.|
|99–103|Console encoding, signal and SIGCHLD handling. Not protection against every SIGKILL or escaped child.|
|104–106|Error/interrupt handling; partial final sheet may remain.|
