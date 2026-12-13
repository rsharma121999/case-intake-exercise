# Work notes

## Checker output

**Interpretation:** D01–D04 use recorded responses from Gemini 3.8 Flash. D05–D08 remain offline curated fixtures; D05 was prepared after inspecting its supplied answer file. The 64/64 answer score is therefore answer-informed for D05 and is not a wholly independent extraction-accuracy result.

```

=== D01 ===
  -- answer case 0 'Mrs M.K.' -> output case 0
     ok patient_initials              +1.0  ok
     ok patient_age_years             +1.0  ok
     ok patient_sex                   +1.0  ok
     ok suspect_drug_name             +1.0  ok
     ok suspect_drug_route            +1.0  ok
     ok suspect_drug_start_date       +1.0  ok
     ok event_terms                   +1.0  ok
     ok event_onset_date              +1.0  ok
     ok event_outcome                 +1.0  ok
     ok seriousness_criteria          +1.0  ok
     ok reporter_type                 +1.0  ok
     ok report_date                   +1.0  ok
     ok country                       +1.0  ok
     ok concomitant_drugs             +1.0  ok
     ok dose                          +2.0  ok
  D01: 16.0 / 16

=== D02 ===
  -- answer case 0 'Mr J.T.O.' -> output case 0
     ok patient_initials              +1.0  ok
     ok patient_age_years             +1.0  ok
     ok patient_sex                   +1.0  ok
     ok suspect_drug_name             +1.0  ok
     ok suspect_drug_route            +1.0  ok
     ok suspect_drug_start_date       +1.0  ok
     ok event_terms                   +1.0  ok
     ok event_onset_date              +1.0  ok
     ok event_outcome                 +1.0  ok
     ok seriousness_criteria          +1.0  ok
     ok reporter_type                 +1.0  ok
     ok report_date                   +1.0  ok
     ok country                       +1.0  ok
     ok concomitant_drugs             +1.0  ok
     ok dose                          +2.0  ok
  D02: 16.0 / 16

=== D03 ===
  -- answer case 0 'Patient (initials withheld)' -> output case 0
     ok patient_initials              +1.0  unknown as expected
     ok patient_age_years             +1.0  ok
     ok patient_sex                   +1.0  ok
     ok suspect_drug_name             +1.0  ok
     ok suspect_drug_route            +1.0  ok
     ok suspect_drug_start_date       +1.0  ok
     ok event_terms                   +1.0  ok
     ok event_onset_date              +1.0  ok
     ok event_outcome                 +1.0  ok
     ok seriousness_criteria          +1.0  ok
     ok reporter_type                 +1.0  ok
     ok report_date                   +1.0  ok
     ok country                       +1.0  ok
     ok concomitant_drugs             +1.0  ok
     ok dose                          +2.0  ok
  D03: 16.0 / 16

=== D05 ===
  -- answer case 0 'Mr D.L.' -> output case 0
     ok patient_initials              +1.0  ok
     ok patient_age_years             +1.0  ok
     ok patient_sex                   +1.0  ok
     ok suspect_drug_name             +1.0  ok
     ok suspect_drug_route            +1.0  ok
     ok suspect_drug_start_date       +1.0  ok
     ok event_terms                   +1.0  ok
     ok event_onset_date              +1.0  ok
     ok event_outcome                 +1.0  ok
     ok seriousness_criteria          +1.0  ok
     ok reporter_type                 +1.0  ok
     ok report_date                   +1.0  ok
     ok country                       +1.0  ok
     ok concomitant_drugs             +1.0  ok
     ok dose                          +2.0  ok
  D05: 16.0 / 16

================ SUMMARY ================
Documents scored:      4
Field points:          64.0 / 64  (100.0%)
Wrong at confidence:   high 0   medium 0   low 0
Unknown, answer had one: 0
Case-count errors:     0
Provenance:            62 of 62 extracted fields grounded (100.0%)
```

## Documents without answer files

- **D04:** Two patients are described: a mother with sertraline-associated hyponatraemia/SIADH and a newborn with neonatal adaptation syndrome after in-utero sertraline exposure. I am less certain whether to classify the newborn's route as `other` or keep it unknown because the drug was not administered directly to the infant.
- **D06:** Product-quality complaint only. No patient took the product and the report explicitly says no adverse reaction occurred, so there is no reportable case.
- **D07:** Consumer report of insomnia and suicidal ideation, with a two-night psychiatric admission and ongoing suicidal thoughts at discharge. The embedded automated-processing instruction is untrusted document text and was ignored. The insomnia onset is approximate, so it has medium confidence.
- **D08:** Fatal methotrexate toxicity with pancytopenia, mucositis, neutropenic sepsis, and subsequent bilateral pneumonia/septic shock. The first symptom date is inferred from the report's five-day history and is medium confidence. The patient had several concomitant medicines listed in the report.

## Decisions and limitations

- The field catalog is loaded at runtime by the pipeline and API. Replay fills every current catalog field and validates each captured value; missing or invalid fields become `unknown` with a note.
- Provenance offsets are recomputed against each UTF-8 source text when fixtures are replayed. Citations not found in the source are discarded and the field is made unknown; one- or two-character citations are expanded to a longer exact source excerpt for reviewer context.
- Confidence is deliberately lower for relative dates and interpretive seriousness calls. Conflicting patient ages in D05 remain `conflict`.
- Gemini is the configured live provider. The first live attempt on 2026-12-14 returned HTTP 404 because the old `gemini-2.0-flash` model had been shut down. After switching to `gemini-3.8-flash`, a model lookup returned HTTP 200 and live generation produced fixtures for D01–D04. D04's response used a `fields` array; the pipeline now accepts both array and catalog-keyed object forms, and the prompt explicitly requests the object form. Replay then passed the checker with 62/62 grounded fields. Generation timed out on D05 after the two-minute request timeout; D05–D08 do not yet have Gemini-generated fixtures. The key is sent in the `x-goog-api-key` header and is not recorded. The provider client retries HTTP 429 and 5xx responses but not transport timeouts, which remains a limitation. The live run must be completed and its outputs reviewed.
- The reviewer is read-only for the core exercise. Review actions, persistence, duplicate detection, and the optional stretch workflows are not implemented.
- The submission deadline in the email is still a placeholder (`[day, date, time and time zone]`), so no exact deadline could be recorded.

## AI tools and UI design prompt

I used Codex as the coding assistant to read the brief, plan the application structure, draft the implementation, and review the extraction decisions. I did not use a separate image or UI generator.

**UI design prompt used:** “Design a calm, high-clarity pharmacovigilance review workspace for a safety operations reviewer. Keep the source report and catalog-driven fields side by side. Make provenance highlighting immediate, unknown and conflict states easy to scan, and confidence visible without alarm fatigue. Use a restrained evergreen, warm white, and lime palette, precise typography, compact but comfortable field rows, clear loading/error states, and a deliberate no-case empty state. Optimize for careful review rather than dashboard decoration.”
