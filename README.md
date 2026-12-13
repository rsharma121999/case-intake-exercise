# Case Intake

A Java 21 / Spring Boot 3 extraction pipeline, REST API, and React 19 + TypeScript reviewer for the synthetic case intake exercise.

## Run the reviewer

Install Java 21, Node 20+, npm, then install UI dependencies once with `cd ui && npm install`. From the repository root, run:

```sh
./run-local.sh
```

The API starts on `http://localhost:8080`; Vite serves the UI on `http://localhost:5173`. Both use the committed `out/` data and need no API key. The backend log is written to `/tmp/case-intake-backend.log`.

## Replay recorded fixtures

```sh
./replay.sh
```

This runs the Java pipeline in offline replay mode. Pass an alternate catalog path as the first argument to exercise catalog changes. Any recorded value that no longer validates, and any newly added field without fixture coverage, becomes `unknown` with an explanatory note.

## Run extraction with a model

The provider adapter uses Google's Gemini API. Set `GEMINI_API_KEY` in your shell and optionally `GEMINI_MODEL` (default `gemini-2.0-flash`), then run:

```sh
GEMINI_API_KEY=your-key ./mvnw -q spring-boot:run -Dspring-boot.run.arguments="--spring.main.web-application-type=none --pipeline.run=true --pipeline.mode=live"
```

The key is read only from the environment. Live requests and responses are written to `fixtures/<document-id>.json` without logging the key. Review generated fixtures before committing them.

## Tests and checks

```sh
./mvnw test
cd ui && npm test && npx tsc --noEmit
```

The exercise scoring script can be run with:

```sh
python3 tools/check.py --catalog catalog/field_catalog.json --answers answers --out out --docs documents
```

## Design

The UI keeps the source text and field panel in one view. Selecting a field highlights its first citation. Sections, labels, types, and coded options all come from the catalog. Unknown values and conflicts have distinct treatments, and source documents with no case get a dedicated empty state.

## Repository contents

`documents/`, `catalog/`, `schema/`, `answers/`, and `tools/` are the exercise materials. The PDFs are preserved as supplied. `fixtures/` contains offline curated extraction exchanges for reproducible review; no external provider call was made to prepare those initial fixtures. The Gemini adapter records complete live request prompts and model responses for later replay.
