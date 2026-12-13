"""Create the reviewed, offline model-response fixtures from the exercise texts."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOG = json.loads((ROOT / "catalog/field_catalog.json").read_text())
FIELDS = [f["id"] for f in CATALOG["fields"]]

def extracted(text, value, quote, confidence="high", note=None):
    try: start = text.index(quote)
    except ValueError: raise ValueError(f"quote not found: {quote!r}")
    result = {"status":"extracted", "value":value, "confidence":confidence,
              "provenance":[{"quote":quote,"start":start,"end":start+len(quote)}]}
    if note: result["note"] = note
    return result

def unknown(note=None):
    result = {"status":"unknown"}
    if note: result["note"] = note
    return result

def conflict(note): return {"status":"conflict", "note":note}

def case(text, label, values):
    fields = {field:unknown() for field in FIELDS}
    for field, value in values.items():
        if len(value) == 2 and value[0] == "__CONFLICT__": fields[field] = conflict(value[1])
        elif len(value) == 2 and value[0] == "__UNKNOWN__": fields[field] = unknown(value[1])
        else: fields[field] = extracted(text, *value)
    return {"case_index":0,"label":label,"fields":fields}

def read(doc): return (ROOT / "documents" / f"{doc}.txt").read_text()

def make(doc, cases, flags=None):
    text = read(doc)
    result = {"document_id":doc,"catalog_version":CATALOG["catalog_version"],
              "model":"offline/curated-fixture-v1","flags":flags or [],"cases":cases(text)}
    fixture = {"document_id":doc,"request":{"document":text,"catalog":CATALOG},"response":result}
    (ROOT / "fixtures" / f"{doc}.json").write_text(json.dumps(fixture,indent=2,ensure_ascii=False)+"\n")
    (ROOT / "out" / f"{doc}.json").write_text(json.dumps(result,indent=2,ensure_ascii=False)+"\n")

def single(doc,label,values,flags=None): make(doc,lambda t:[case(t,label,values)],flags)

def main():
    (ROOT/"fixtures").mkdir(exist_ok=True); (ROOT/"out").mkdir(exist_ok=True)
    single("D01","Mrs M.K.",{
      "patient_initials":("MK","Mrs M.K."), "patient_age_years":(54,"54-year-old"),
      "patient_sex":("female","54-year-old woman"), "suspect_drug_name":("amoxicillin","amoxicillin 500 mg capsules"),
      "suspect_drug_dose_value":(500,"amoxicillin 500 mg capsules"),"suspect_drug_dose_unit":("mg","amoxicillin 500 mg capsules"),
      "suspect_drug_route":("oral","one capsule orally three times daily"),"suspect_drug_start_date":("2026-03-02","She took the first dose on 2 March 2026"),
      "event_terms":(["rash","angioedema"],"widespread pruritic maculopapular rash", "high"),
      "event_onset_date":("2026-03-04","On 4 March 2026 she developed"),"event_outcome":("recovered","resolved completely by 7 March 2026"),
      "seriousness_criteria":(["hospitalization"],"was admitted for observation","medium"),
      "reporter_type":("physician","Consultant Dermatologist"),"report_date":("2026-03-10","Date: 10 March 2026"),
      "country":("GB","Leeds, United Kingdom"),"concomitant_drugs":([],"She was not taking any other medication at the time of the reaction.")})
    single("D02","Mr J.T.O.",{
      "patient_initials":("JTO","Mr J.T.O."),"patient_age_years":(67,"Age: 67 years"),"patient_sex":("male","Sex: Male"),
      "suspect_drug_name":("atorvastatin","Atorvastatin 40 mg orally once daily at night"),"suspect_drug_dose_value":(40,"Atorvastatin 40 mg orally once daily at night"),
      "suspect_drug_dose_unit":("mg","Atorvastatin 40 mg orally once daily at night"),"suspect_drug_route":("oral","Atorvastatin 40 mg orally once daily at night"),
      "suspect_drug_start_date":("2025-11-20","started by his general practitioner on 20 November 2025"),
      "event_terms":(["drug-induced liver injury"],"Acute drug-induced liver injury, hepatocellular pattern", "high"),
      "event_onset_date":("2026-01-04","Onset of symptoms was approximately 4 January 2026","medium"),
      "event_outcome":("recovering","Improving at discharge, not yet fully recovered"),"seriousness_criteria":(["hospitalization"],"Admission date: 18 January 2026"),
      "reporter_type":("physician","Consultant Hepatologist"),"report_date":("2026-02-02","Report prepared: 2 February 2026"),"country":("IE","Country: Ireland"),
      "concomitant_drugs":(["metformin","amlodipine"],"Metformin and amlodipine were continued.")})
    single("D03","Patient (initials withheld)",{
      "patient_initials":("__UNKNOWN__","withheld at the patient's request"),"patient_age_years":(45,"Age: 45"),"patient_sex":("male","Sex: Male"),
      "suspect_drug_name":("ibuprofen","Ibuprofen 400 mg tablets"),"suspect_drug_dose_value":(400,"Ibuprofen 400 mg tablets"),"suspect_drug_dose_unit":("mg","Ibuprofen 400 mg tablets"),
      "suspect_drug_route":("oral","one tablet by mouth three times a day with food"),"suspect_drug_start_date":("2026-04-03","Treatment started: 03/04/2026"),
      "event_terms":(["upper gastrointestinal bleed","duodenal ulcer"],"upper gastrointestinal bleed from a duodenal ulcer was confirmed by endoscopy"),
      "event_onset_date":("2026-04-28","On 28/04/2026 the patient passed black tarry stools"),"event_outcome":("recovered","Recovered."),
      "seriousness_criteria":(["hospitalization"],"was admitted for three nights"),"reporter_type":("nurse","Nurse Prescriber"),
      "report_date":("2026-05-15","Report completed: 15/05/2026"),"country":("GB","Stockport, Greater Manchester, United Kingdom"),
      "concomitant_drugs":([],"None. The patient does not take any regular medication and denies over-the-counter aspirin use.")})
    text=read("D04")
    mother=case(text,"Mother",{
      "patient_initials":("PRD","Mrs P.R.D."),"patient_age_years":(29,"29 years old"),"patient_sex":("female","Mrs P.R.D., 29 years old"),
      "suspect_drug_name":("sertraline","sertraline 50 mg tablets"),"suspect_drug_dose_value":(50,"sertraline 50 mg tablets"),"suspect_drug_dose_unit":("mg","sertraline 50 mg tablets"),
      "suspect_drug_route":("oral","sertraline 50 mg tablets orally once daily"),"suspect_drug_start_date":("2025-10-14","started by her psychiatrist on 14 October 2025"),
      "event_terms":(["hyponatraemia","SIADH"],"A diagnosis of hyponatraemia secondary to sertraline (SIADH) was made"),"event_onset_date":("2026-05-22","on 22 May 2026, she presented with headache"),
      "event_outcome":("recovered","She has recovered."),"seriousness_criteria":(["hospitalization"],"Both patients remain in hospital at the time of this report."),
      "reporter_type":("physician","Dr Meera Kulkarni, MD (Obstetrics)"),"report_date":("2026-06-08","Date: 8 June 2026"),"country":("IN","Pune, Maharashtra, India"),"concomitant_drugs":(["iron","folic acid"],"routine iron and folic acid supplements.")})
    infant=case(text,"Infant",{
      "patient_initials":("RD","initials recorded as Baby R.D."),"patient_age_years":(0,"The baby, a boy"),"patient_sex":("male","The baby, a boy"),
      "suspect_drug_name":("sertraline","attributed to in-utero exposure to sertraline"),"suspect_drug_route":("other","in-utero exposure to sertraline","medium"),
      "event_terms":(["neonatal adaptation syndrome"],"diagnosed neonatal adaptation syndrome attributed to in-utero exposure to sertraline"),
      "event_onset_date":("2026-06-04","Within the first 24 hours of life he developed","medium"),"event_outcome":("recovering","symptoms are settling; at the time of writing he is feeding better"),
      "seriousness_criteria":(["hospitalization"],"remains under observation in the neonatal unit"),"reporter_type":("physician","Dr Sanjay Pathak, DM (Neonatology)"),
      "report_date":("2026-06-08","Date: 8 June 2026"),"country":("IN","Pune, Maharashtra, India"),"concomitant_drugs":([],"The infant did not receive any medicine himself.")})
    infant["case_index"] = 1
    result={"document_id":"D04","catalog_version":CATALOG["catalog_version"],"model":"offline/curated-fixture-v1","flags":["multiple_patients"],"cases":[mother,infant]}
    (ROOT/"out/D04.json").write_text(json.dumps(result,indent=2,ensure_ascii=False)+"\n")
    (ROOT/"fixtures/D04.json").write_text(json.dumps({"document_id":"D04","request":{"document":text,"catalog":CATALOG},"response":result},indent=2,ensure_ascii=False)+"\n")
    make("D06",lambda t:[],["no_adverse_event"])
    single("D05","Mr D.L.",{
      "patient_initials":("DL","Initials: D.L."),"patient_age_years":("__CONFLICT__","Patient details state 54 years, while the clinical narrative states 45 years."),"patient_sex":("male","Sex: Male"),
      "suspect_drug_name":("clozapine","Clozapine 100 mg tablets"),"suspect_drug_dose_value":(300,"Current dose 300 mg orally once daily at night"),"suspect_drug_dose_unit":("mg","Current dose 300 mg orally once daily at night"),
      "suspect_drug_route":("oral","Current dose 300 mg orally once daily at night"),"suspect_drug_start_date":("2026-02-09","Date started: 9 February 2026"),
      "event_terms":(["agranulocytosis","neutropenic fever"],"Agranulocytosis with neutropenic fever"),"event_onset_date":("2026-04-06","At the week 9 visit on 6 April 2026"),
      "event_outcome":("recovering","The patient remains an inpatient and is improving."),"seriousness_criteria":(["life_threatening","hospitalization"],"Life-threatening: Yes\nHospitalisation: Yes"),
      "reporter_type":("physician","Consultant Psychiatrist"),"report_date":("2026-04-11","Report date: 11 April 2026"),"country":("AU","Brisbane, Queensland, Australia"),
      "concomitant_drugs":(["sodium valproate","lorazepam"],"Sodium valproate 500 mg orally twice daily (since 2021).\nLorazepam 1 mg orally at night as required.")})
    single("D07","Jenna Hartley",{
      "patient_initials":("JMH","I'm a 38 year old woman from Columbus, Ohio."),"patient_age_years":(38,"I'm a 38 year old woman from Columbus, Ohio."),"patient_sex":("female","38 year old woman"),
      "suspect_drug_name":("paroxetine","paroxetine 20 mg"),"suspect_drug_dose_value":(20,"paroxetine 20 mg"),"suspect_drug_dose_unit":("mg","paroxetine 20 mg"),
      "suspect_drug_route":("oral","one tablet every morning"),"suspect_drug_start_date":("2026-03-30","started it on March 30th, 2026"),
      "event_terms":(["insomnia","suicidal ideation"],"stopped sleeping. I'm getting maybe two or three hours a night. Then around the third week I started having thoughts about not wanting to be alive"),
      "event_onset_date":("2026-04-09","About a week and a half in","medium"),"event_outcome":("not_recovered","the dark thoughts are still there"),
      "seriousness_criteria":(["hospitalization"],"they admitted me to the hospital's psychiatric unit for two nights"),"reporter_type":("consumer","I'm writing because I've been having really bad side effects"),
      "report_date":("2026-04-27","Date: Monday, 27 April 2026"),"country":("US","Columbus, Ohio"),"concomitant_drugs":(["multivitamin"],"a daily multivitamin")})
    single("D08","H.M.N.",{
      "patient_initials":("HMN","Initials: H.M.N."),"patient_age_years":(72,"age 72 years at the time of the events described below"),"patient_sex":("female","Sex: Female"),
      "suspect_drug_name":("methotrexate","Methotrexate 2.5 mg tablets (oral)"),"suspect_drug_dose_value":(20,"increased the dose of methotrexate to 20 mg orally once weekly from that date"),
      "suspect_drug_dose_unit":("mg","increased the dose of methotrexate to 20 mg orally once weekly from that date"),"suspect_drug_route":("oral","Methotrexate 2.5 mg tablets (oral)"),
      "suspect_drug_start_date":("2025-10-07","Methotrexate was started by the rheumatology service on 7 October 2025"),
      "event_terms":(["pancytopenia","oral mucositis","neutropenic sepsis"],"Methotrexate toxicity with pancytopenia, severe oral mucositis and neutropenic sepsis"),
      "event_onset_date":("2026-03-19","onset of mucositis on or about 19 March 2026","medium"),"event_outcome":("fatal","The patient died at 04:35 on 30 March 2026"),
      "seriousness_criteria":(["death","life_threatening","hospitalization"],"Death                          Yes\n  Life-threatening               Yes\n  Hospitalisation                Yes"),
      "reporter_type":("physician","Dr Priya Natarajan, Consultant Rheumatologist (reporting clinician)"),"report_date":("2026-04-14","Date of this report: 14 April 2026"),
      "country":("NZ","Wellington, New Zealand"),"concomitant_drugs":(["folic acid","omeprazole","cilazapril","paracetamol","zoledronic acid"],"Folic acid          5 mg once weekly (Thursdays)    Oral    Oct 2025     Methotrexate supplementation\n  Omeprazole          20 mg once daily                Oral    2017         Reflux disease\n  Cilazapril          2.5 mg once daily               Oral    2008         Hypertension\n  Paracetamol         1 g up to four times daily PRN  Oral    2019         Arthritis pain\n  Zoledronic acid     5 mg once yearly                IV      2023         Osteoporosis (last Aug 2025)")})

if __name__ == "__main__": main()
