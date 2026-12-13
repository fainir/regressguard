#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
python3 -m pytest -q
python3 -m eval_runner.cli --prompt '{{input}}' --cases examples/quickstart-cases.json --provider stub --stub-responses examples/quickstart-stub-responses.json >/dev/null
python3 -m eval_runner.cli --prompt '{{input}}' --cases examples/release-status-cases.json --provider stub --stub-responses examples/release-status-baseline.json >/dev/null
if python3 -m eval_runner.cli --prompt '{{input}}' --cases examples/release-status-cases.json --provider stub --stub-responses examples/release-status-changed.json >/dev/null; then
  echo 'Changed example unexpectedly passed' >&2
  exit 1
else
  result=$?
  test "$result" -eq 1
fi
