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

This runs the Java pipeline in offline replay mode. Pass an alternate catalog path as the first argument to exercise catalog changes. Any recorded value that no longer validates, and any newly added field without fixture coverage, becomes `unknown` with an explanatory note. Short citations are expanded from the source text to provide reviewer-readable context.

## Run extraction with a model

The provider adapter makes real requests to Google's Gemini API in live mode. Set `GEMINI_API_KEY` in your shell and use `GEMINI_MODEL=gemini-3.8-flash` (the default), then run:

```sh
read -s GEMINI_API_KEY
export GEMINI_API_KEY
export GEMINI_MODEL=gemini-3.8-flash
./run-gemini.sh
```

Set the key securely in your local shell before running (for example, enter `read -s GEMINI_API_KEY` and press Enter, paste the key at the hidden prompt, then run `export GEMINI_API_KEY`). Do not put it in a command, file, or commit. The script refuses to run if the key is missing. The key is sent in the `x-goog-api-key` request header and is not stored in the URL or fixture. Live requests and responses are written to `fixtures/<document-id>.json` without recording the key. Review generated fixtures before committing them; live mode processes every `D##.txt` document and replaces the corresponding fixture and output files.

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
