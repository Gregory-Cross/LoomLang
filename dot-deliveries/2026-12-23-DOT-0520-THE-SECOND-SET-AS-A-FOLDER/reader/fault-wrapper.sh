#!/bin/sh
# A receiver-side writer fault: all stdout records disappear. Preserve args,
# stdin, stderr, and evaluator termination status.
exec "$LOOM_READER_EVALUATOR" "$@" >/dev/null
