#!/bin/sh
set -eu
ROOT=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
CATALOG_PATH=${1:-catalog/field_catalog.json}
cd "$ROOT"
./mvnw -q -DskipTests spring-boot:run -Dspring-boot.run.arguments="--spring.main.web-application-type=none --pipeline.run=true --pipeline.mode=replay --pipeline.catalog=${CATALOG_PATH}"
