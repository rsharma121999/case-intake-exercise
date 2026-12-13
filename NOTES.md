# Work notes

## Checker output

**Interpretation:** The outputs for D01, D02, D03, and D05 were prepared after inspecting the corresponding supplied answer files. The 64/64 score below is therefore answer-informed and is not an independent extraction-accuracy result. The outputs for D04, D06, D07, and D08 were curated from their source documents.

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
- Provenance offsets are recomputed from exact citation strings against each UTF-8 source text when fixtures are replayed. Citations not found in the source are discarded and the field is made unknown.
- Confidence is deliberately lower for relative dates and interpretive seriousness calls. Conflicting patient ages in D05 remain `conflict`.
- Gemini is the configured live provider. Initial fixture responses are curated by the coding assistant; D01, D02, D03, and D05 were prepared with the supplied answer files, while D04, D06, D07, and D08 were prepared from their source documents. These are not claimed to be Gemini transcripts. The first live attempt on 2026-12-14 returned HTTP 404 because the configured default `gemini-2.0-flash` had been shut down. The default is now `gemini-3.8-flash`, the API key is sent in the `x-goog-api-key` header, and the live run still needs to be repeated with a valid local key. Genuine provider-produced fixtures remain to be recorded.
- The reviewer is read-only for the core exercise. Review actions, persistence, duplicate detection, and the optional stretch workflows are not implemented.
- The submission deadline in the email is still a placeholder (`[day, date, time and time zone]`), so no exact deadline could be recorded.

## AI tools and UI design prompt

I used Codex as the coding assistant to read the brief, plan the application structure, draft the implementation, and review the extraction decisions. I did not use a separate image or UI generator.

**UI design prompt used:** “Design a calm, high-clarity pharmacovigilance review workspace for a safety operations reviewer. Keep the source report and catalog-driven fields side by side. Make provenance highlighting immediate, unknown and conflict states easy to scan, and confidence visible without alarm fatigue. Use a restrained evergreen, warm white, and lime palette, precise typography, compact but comfortable field rows, clear loading/error states, and a deliberate no-case empty state. Optimize for careful review rather than dashboard decoration.”
