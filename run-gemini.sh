#!/bin/sh
set -eu

cd "$(dirname "$0")"

if [ -z "${GEMINI_API_KEY:-}" ]; then
  printf '%s\n' 'GEMINI_API_KEY is not set. Set it in this shell, then rerun ./run-gemini.sh.' >&2
  exit 2
fi

exec ./mvnw -q spring-boot:run \
  -Dspring-boot.run.arguments="--spring.main.web-application-type=none --pipeline.run=true --pipeline.mode=live"
