# SOURCE catalogue: names, subject matter only; every verdict NOT RUN
Named source: cloud-deliveries/2026-12-24-text-theorem/lean/Text/Assumed.lean, structure Assumed. These are descriptions of the draft's subjects, not findings that code satisfies them. All 22 are NOT RUN as independent review because this is work derived in response to Dot 0619 and R5 disallows self/derived review. Public base header a1.h declares runtime entry points; no emitter-wide premise or internal state audit was performed.

| name | subject |
|--|--|
| c_body | emitted function body execution |
| c_orStop | call success/stop branch |
| c_orInvalid | call success/invalid-status branch |
| c_projectOrStop | projection and status routing |
| c_return | terminal done status |
| c_ifFault | ordinary fault branch |
| c_sweep_end | empty cleanup loop |
| c_sweep | cleanup iteration order |
| c_abandon | abandon call continuation |
| c_ifShort | short-limit status routing |
| c_returnProject | projection return status |
| r_begin | initial entry, a1_root |
| r_step | one ordinary event, a1_step |
| r_release | a1_release |
| r_releaseResult | result release |
| r_clean | cleanup release |
| r_abandon | a1_abandon |
| r_move | a1_move |
| r_project | a1_project returning result |
| r_projectStop | a1_project returning stop |
| r_limit | persistence of a limit |
| r_exit | final exit status |

No truth classification on assumptions, no missing-effect or rare-state exploit assessment, no claims about emitter-wide preconditions. An independent author who had no hand in 0619 must carry out this review. Natural API author-only evidence below does not stand in for any of these rows.
