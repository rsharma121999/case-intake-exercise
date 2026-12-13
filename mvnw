#!/bin/sh
set -eu
BASE_DIR=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
MAVEN_VERSION=3.9.9
CACHE_BASE=${MAVEN_USER_HOME:-${TMPDIR:-/tmp}/case-intake-maven}
CACHE_DIR="$CACHE_BASE/wrapper/dists/apache-maven-${MAVEN_VERSION}"
MAVEN_HOME="$CACHE_DIR/apache-maven-${MAVEN_VERSION}"
if [ ! -x "$MAVEN_HOME/bin/mvn" ]; then
  mkdir -p "$CACHE_DIR"
  ARCHIVE="$CACHE_DIR/maven.zip"
  curl -fsSL "https://repo.maven.apache.org/maven2/org/apache/maven/apache-maven/${MAVEN_VERSION}/apache-maven-${MAVEN_VERSION}-bin.zip" -o "$ARCHIVE"
  unzip -q -o "$ARCHIVE" -d "$CACHE_DIR"
fi
exec "$MAVEN_HOME/bin/mvn" "-Dmaven.repo.local=$CACHE_BASE/repository" -f "$BASE_DIR/pom.xml" "$@"
