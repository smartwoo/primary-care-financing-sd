# Evidence-Based Model Parameter Specification for Claude Science (`Adequate Primary Care Financing — V64 Stella SD Model`)

> [!IMPORTANT]
> **How to Use This File with Claude Science / Deep Research**: Upload this `.md` file directly to **Claude Science** (or copy-paste **Section 1** together with the tables in **Section 3**). Every parameter below uses the **exact variable identifier and physical unit** in [`Adequate Primary Care Financing - V64 Sterman Simplified.stmx`](https://github.com/smartwoo/primary-care-financing-sd/raw/main/models/Adequate%20Primary%20Care%20Financing%20-%20V64%20Sterman%20Simplified.stmx) so empirical estimates returned by Claude Science can be imported directly into Stella Architect without unit mismatches.

---

## 1. Ready-to-Paste Master Prompt for Claude Science

```markdown
You are an expert Health Systems Epidemiologist, Health Economist (Thai HTA / HITAP standards), and System Dynamics Modeler supporting a research team calibrating a quantitative Stella Architect Stock-and-Flow model: **"Adequate Primary Care Financing in Thailand (2026–2066)"**, using **Thai adults aged 35+ along the Type 2 Diabetes Mellitus (T2DM) continuum** as the conserved tracer population (Euler integration, DT = 0.25 Months, Horizon = 480 Months [2026–2066], 2026 real Thai Baht, social discount rate = 3%/year, societal WTP = 160,000 Baht/QALY).

The model operationalizes a 12-loop Dynamic Hypothesis: primary care financing succeeds only when clinical quality, patient trust, non-PHC specialist provider trust, and cross-setting coordination accumulate faster than primary care workload; otherwise, workload saturation erodes quality, shifts patients into habitual/episodic hospital OPD bypassing ("Shifting the Burden" / addiction to non-PHC), and induces hospital specialist case retention and consultation exclusion.

For EVERY parameter listed in Tables A through G below, please conduct a rigorous literature and administrative-data synthesis and return:
1. `recommended_point_estimate` converted strictly into the **Exact Stella Unit** specified in the table (watch `/Months` vs `/Years` carefully: divide annual hazards by 12 where `1/Months` is required).
2. `plausible_range_95` (`[lower, upper]`) for probabilistic sensitivity analysis and Stella Powell policy optimization.
3. `primary_thai_evidence` (exact citation, year, sample/registry, and raw reported figure—prioritizing **NHES VI/VII**, **NHSO UCS & DMHT [MedResNet] national audits**, **MOPH HDC & Primary Health Care Division reports under the Primary Health System Act B.E. 2562**, **Thailand Diabetes Registry Project [TDRP]**, **Nephrology Society of Thailand Renal Replacement Therapy [TRT] Registry**, **HSRI [สวรส.] SHPH/PCC costing studies**, **HITAP Standard Cost List**, and **Thai EQ-5D-5L value sets**).
4. `international_or_mechanistic_evidence` (peer-reviewed primary care / chronic care / System Dynamics literature—e.g., UKPDS, Da Qing / DPP pragmatic trials, Starfield PHC continuity studies, Homer & Hirsch chronic disease SD models, Sterman asymmetric trust/reputation adjustment studies—especially where direct Thai behavioral delay estimates are scarce).
5. `evidence_grade` (`High [Thai national registry/survey]`, `Moderate [Regional Thai cohort / Asian RCT]`, or `Calibrated Prior [Mechanistic SD / expert elicitation needed]`) plus step-by-step arithmetic showing how raw published numbers were converted to the Exact Stella Unit.

Please output a Markdown table for each domain (Tables A–G) followed by a consolidated machine-readable CSV block matching Section 4.
```

---

## 2. Structural & Dimensional Rules for Parameter Conversion

- **Simulation Time Step & Base Time Unit**: `Months` (`Start = 0` [Jan 2026], `Stop = 480` [Jan 2066], `DT = 0.25 Months`, `1 Year = 12 Months`).
- **Hazard Conversion Rule**: Published annual incidence/transition probabilities $p_{\text{annual}}$ should be converted to continuous monthly hazards via $h_{\text{month}} = -\ln(1 - p_{\text{annual}})/12 \approx p_{\text{annual}}/12$ (`1/Months`).
- **Strict Bypasser Boundary in the 7 Population Stocks**:
  - **Habitual Bypassers (`Stock 5`)**: Clinically uncomplicated, primary-care-manageable T2DM patients using secondary/tertiary Hospital OPD as their usual source of routine care (excluding the ~21% legitimate hospital-hosted PCU catchment where the district hospital *is* the designated primary care unit).
  - **Episodic Bypassers (`episodic_bypassers_in_PC_panel`, subset of `Stock 4`)**: T2DM patients nominally registered with a designated PC team (SHPH/PCC/PCU) who episodically self-refer to Hospital OPD despite incurring out-of-pocket/travel costs.
  - **Preserved Clinically Necessary Referral (`Stock 7` — NOT Bypassers)**: Unstable complex T2DM and ESRD dialysis patients who clinically require hospital specialist care.

---

## 3. Complete Parameter Tables Requiring Empirical Evidence

### Table A — Initial 2026 Population Stocks & Demographic Entry (`Sector 1`)

| Stella Variable Identifier | Current V64 Value | Exact Stella Unit | Conceptual Definition & Priority Thai Data Sources to Verify |
| :--- | :---: | :---: | :--- |
| `Normoglycemic_Adults_35_Plus` | `27,915,431` | `People` | Thai residents aged $\ge 35$ in 2026 with normal fasting plasma glucose (`FPG < 100 mg/dL`, no T2DM diagnosis). Verify against DOPA/NESDC 2026 age $\ge 35$ total (`~38.28M`) $\times$ NHES VI/VII normoglycemic prevalence. |
| `Adults_With_Prediabetes_IFG` | `4,863,433` | `People` | Thai adults aged $\ge 35$ with Impaired Fasting Glucose (`FPG 100–125 mg/dL`) or IGT (`~14.85%` of non-diabetic adults $\ge 35$ in NHES VI/VII). |
| `Undiagnosed_T2DM` | `1,308,473` | `People` | Thai adults aged $\ge 35$ meeting glycemic criteria (`FPG >= 126 mg/dL` or `HbA1c >= 6.5%`) unaware/undiagnosed (`~23.8%` of total adult T2DM in NHES VI/VII). |
| `Appropriate_PC_Panel_Uncomplicated_T2DM` | `1,903,017` | `People` | Diagnosed clinically uncomplicated T2DM adults aged $\ge 35$ registered in designated Primary Care (SHPH, PCC, plus legitimate ~21% hospital-hosted PCU catchment). Verify via MOPH HDC & NHSO DMHT facility-level split. |
| `Habitual_Bypassers_Uncomplicated_T2DM_in_Hospital_OPD` | `1,242,465` | `People` | Diagnosed clinically uncomplicated, PC-manageable T2DM adults aged $\ge 35$ using non-PCU general/provincial/regional Hospital OPD as usual source of routine care. |
| `Complex_T2DM_Co_Managed_in_Primary_Care` | `209,699` | `People` | Diagnosed T2DM adults with stable stage 3 CKD, early retinopathy/neuropathy, or stable macrovascular disease co-managed in multidisciplinary PC teams (`Stock 6`). |
| `Appropriate_Specialist_Care_Complex_T2DM_and_ESRD` | `838,795` | `People` | Unstable advanced complex T2DM + End-Stage Renal Disease (ESRD on HD/CAPD) adults requiring hospital specialist care (`Stock 7`). Cross-check against TDRP & TRT Registry diabetic nephropathy counts. |
| `annual_adults_turning_35_cohort` | `965,000 -> 600,000` | `People` (Table over `Months 0..480`) | NESDC / UN WPP 2024 single-year cohort size turning age 35 each year in Thailand from 2026 (`t=0`) to 2066 (`t=480`), plus age-35 prevalence split of IFG (`~9.5%`) and T2DM (`~3.5%`, `53.6%` undiagnosed). |
| `baseline_adult_mortality_hazard` | `0.001171` (`524265/37309525/12`) | `1/Months` | Age-weighted background monthly all-cause mortality rate for non-diabetic Thai adults aged $\ge 35$ (DOPA / MOPH Public Health Statistics life tables), plus state-specific mortality RRs (`1.05` IFG, `1.35` undiagnosed, `1.10–1.35` uncomplicated T2DM, `1.55` complex PC, `1.95` specialist/ESRD). |

---

### Table B — Glycemic Natural History, Screening & Lifestyle Prevention (`Sector 1 & Sector 4`)

| Stella Variable Identifier | Current V64 Value | Exact Stella Unit | Conceptual Definition & Priority Evidence to Verify |
| :--- | :---: | :---: | :--- |
| `baseline_IFG_onset_hazard` | `0.000917` (`0.011/12`) | `1/Months` | Incidence hazard from normoglycemia to IFG among adults $\ge 35$ (`~1.1%/year`). Verify in Thai longitudinal cohorts (e.g., EGAT cohort, Thai cohort studies). |
| `normoglycemic_T2DM_hazard` | `0.000133` (`0.0016/12`) | `1/Months` | Direct progression hazard from normoglycemia to T2DM (`~0.16%/year`). |
| `baseline_IFG_progression_hazard` | `0.003167` (`0.038/12`) | `1/Months` | Progression hazard from IFG prediabetes to T2DM (`~3.8%/year`; check Thai prediabetes cohorts & Asian meta-analyses). |
| `baseline_IFG_regression_hazard` | `0.003333` (`0.040/12`) | `1/Months` | Spontaneous/usual-care glycemic normalization from IFG back to normoglycemia (`~4.0%/year`). |
| `IFG_prevention_coverage` effect on `IFG -> T2DM` | `0.42` (`42%` max RRR) | `Dimensionless` | Pragmatic relative risk reduction in `IFG -> T2DM` progression achieved by structured primary-care group lifestyle intervention (Thai community DPP / Da Qing / pragmatic primary care DPP meta-analyses) and regression multiplier (`+65%`). |
| `base_screening_hazard` | `0.011667` (`0.14/12`) | `1/Months` | Baseline annual detection rate of undiagnosed T2DM (`~14%/year` under NHSO/MOPH adult metabolic screening), plus uplift from POCT HbA1c (`+35%`) and expanded PC teams (`+25%`). |
| `undiagnosed_escalation_hazard` | `0.001833` (`0.022/12`) | `1/Months` | Monthly hazard of undiagnosed T2DM presenting late directly to hospital specialist care with severe acute/chronic complications (`~2.2%/year`). |

---

### Table C — Care-Seeking, Hospital Bypassing, Counter-Referral & Case Retention (`Sector 1` — Loops `R2, R3, R4, B5, R5`)

| Stella Variable Identifier | Current V64 Value | Exact Stella Unit | Conceptual Definition & Priority Evidence to Verify |
| :--- | :---: | :---: | :--- |
| `routine_T2DM_visit_frequency` | `0.35` (`4.2/yr`) | `Visits/People/Months` | Mean routine outpatient follow-up visits per uncomplicated T2DM patient-month in Thailand (verify NHSO UC / SHPH / hospital OPD visit frequency: every 2–3 months = `4.0–5.0 visits/yr`). |
| `complex_PC_visit_frequency` | `0.65` (`7.8/yr`) | `Visits/People/Months` | Multidisciplinary follow-up visit frequency for co-managed complex T2DM in primary care (`Stock 6`). |
| `base_PC_bypass_hazard` | `0.005167` (`0.062/12`) | `1/Months` | Reference hazard at which PC-registered uncomplicated T2DM patients abandon designated local clinics to become habitual hospital OPD users (`~6.2%/year`), and `min_PC_bypass_hazard` (`0.0004/mo`). |
| `direct_bypass_visit_probability` | `0.14` (range `0.012–0.25`) | `Dimensionless` | Baseline fraction of PC-registered T2DM patients (`Stock 4`) who episodically bypass gatekeeping to walk into Hospital OPD despite OOP fees and travel time (Thai HSRI / Health Welfare Survey bypassing studies). |
| `base_counter_referral_hazard` | `0.0015` (`0.018/12`) | `1/Months` | Baseline downward counter-referral / return rate of stable hospital OPD bypassers back to local PC under status-quo siloed DRG/capitation (`~1.8%/year`). |
| `max_VBP_counter_referral_gain` | `0.025` (`0.30/12`) | `1/Months` | Maximum additional monthly counter-referral hazard (`+30%/year` at full integration & patient/provider trust) unlocked by integrated care networks & pathway VBP (Thai PCC/SHPH chronic-disease refer-back programs, Khon Kaen / Korat / BMA network evaluations). |
| `specialist_stepdown_OPD_hazard` | `0.001833` (`0.022/12`) | `1/Months` | Rate at which stabilized hospital specialist patients (`Stock 7`) are **retained inside general Hospital OPD (`Stock 5`)** instead of being referred back to PHC when specialist `Provider_Trust_in_Primary_Care` is low (**Loop `R5`: Non-PHC Provider Case Retention**). |
| `base_specialist_counter_ref_hazard` & `VBP_specialist_counter_ref_gain` | `0.012/12` & `0.095/12` | `1/Months` | Baseline (`1.2%/yr`) and pathway-VBP incremental (`+9.5%/yr`) downward counter-referral rate of stabilized complex T2DM patients from Hospital Specialist Care (`Stock 7`) to Co-Managed PC (`Stock 6`). |

---

### Table D — Dynamic Hypothesis Behavioral Delays, Specialist Trust & Workload Saturation (`Sector 3 & Sector 4` — Slides 7–23)

| Stella Variable Identifier | Current V64 Value | Exact Stella Unit | Conceptual Definition & Priority Evidence to Verify |
| :--- | :---: | :---: | :--- |
| `Patient_Trust_in_Primary_Care` (init) | `0.50` | `Dimensionless` (`0..1`) | Baseline Thai public perceived clinical competence & responsiveness of SHPH/PCU clinics relative to hospital OPD (HSRI patient trust / primary care responsiveness surveys). |
| `trust_building_time` vs `trust_erosion_time` | `12` vs `8` | `Months` | Asymmetric first-order perception adjustment delays for building vs losing patient trust in PHC (**Loops `R1a/b` vs `B2a/b`**; Sterman [2000] reputation asymmetry & health-service trust dynamics). |
| `First_Contact_Commitment_to_PC` (init) | `0.50` | `Dimensionless` (`0..1`) | Baseline behavioral commitment to use designated PHC as first point of contact (`Loop R2`). |
| `first_contact_building_time` vs `first_contact_erosion_time` | `15` vs `10` | `Months` | Habit-formation delay for regular first-contact PHC use (`R2`) vs erosion under perceived hospital advantage / "Addiction to non-PHC as First Contact" (`R4`). |
| `Provider_Trust_in_Primary_Care` (init) | `0.38` | `Dimensionless` (`0..1`) | Baseline hospital specialist confidence in SHPH/PCU capability to safely co-manage T2DM and titration protocols (**Loops `B5` & `R5`**). |
| `provider_trust_building_time` vs `provider_trust_erosion_time` | `18` vs `9` | `Months` | Institutional peer-observation time required for hospital physicians to trust PHC referral-back (`B5`, slower) vs rapid loss of confidence after adverse/uncontrolled bounce-backs (`R5`, faster). |
| `integration_building_time` vs `integration_erosion_time` | `15` vs `24` | `Months` | Time required to operationalize cross-setting shared EMR, referral-back workflows & pathway VBP vs organizational memory decay if defunded. |
| `specialist_consultation_openness` elasticities | `+0.42` Provider Trust, `+0.35` Integration, `-0.25` Hospital Overload | `Dimensionless` | Sensitivity of hospital specialist tele-consultation / co-management openness (**Loop `B6`**) vs defensive triage strictness under hospital OPD congestion (**Loop `R6`**). |
| `base_visits_per_team_monthly` | `150` | `Visits/Teams/Months` | Dedicated monthly T2DM unhurried (`12–15 min`) consultation slot capacity per multidisciplinary PC team (accounting for non-T2DM acute/NCD/maternal primary care duties across a `8,000–10,000` population catchment under B.E. 2562). |

---

### Table E — Glycemic Control, Chronic Complications, Acute DKA & ESRD (`Sector 1 & Sector 4`)

| Stella Variable Identifier | Current V64 Value | Exact Stella Unit | Conceptual Definition & Priority Evidence to Verify |
| :--- | :---: | :---: | :--- |
| `Controlled_Glycemic_Share_in_PC` & `Hospital_OPD` (init) | `0.38` & `0.38` | `Dimensionless` (`0..1`) | Proportion of treated T2DM patients achieving `HbA1c < 7.0%` in Thai SHPH/PCU vs Hospital OPD (MedResNet DMHT national audit reports `~33%–41%`; check setting-specific rates). |
| `glycemic_control_response_time` | `6` | `Months` | Clinical HbA1c equilibration / pharmacotherapy & DSMS titration time constant. |
| `uncomplicated_complication_hazard` | `0.002667` (`0.032/12`) | `1/Months` | Annual incidence hazard of first major microvascular/macrovascular complication among uncontrolled uncomplicated T2DM (`~3.2%/year`), and hazard ratio for controlled `HbA1c < 7%` (`0.385`, UKPDS 35 / TDRP). |
| `DKA_hazard_undiagnosed` / `uncontrolled_PC` / `uncontrolled_OPD` / `complex` | `0.00085/12`, `0.00055/12`, `0.00068/12`, `0.00145/12` | `Visits/People/Months` | Monthly Diabetic Ketoacidosis (DKA) / hyperglycemic crisis hospitalization incidence by subgroup in Thailand (NHSO DRG inpatient diabetes crisis audits). |
| `DKA_deaths_per_admission` | `0.04` (`4%`) | `People/Visits` | Inpatient case-fatality ratio per DKA hospitalization in Thai public hospitals (Thai tertiary/provincial hospital DKA cohorts report `~2.5%–6.5%`). |
| `acute_adm_hazard_uncontrolled_PC` / `OPD` / `complex_PC` / `specialist` | `0.016/12`, `0.020/12`, `0.042/12`, `0.080/12` | `Visits/People/Months` | Non-DKA ambulatory-care-sensitive diabetes acute admissions & 30-day readmissions (hypoglycemia, foot infection, HF/CVD decompensation; NHSO ACSC admission reports). |
| `ESRD_patients_in_specialist_care` fraction & renoprotection | `0.145` (`-30%` max reduction) | `Dimensionless` | Share of `Stock 7` patients on chronic RRT dialysis (CAPD/HD; verify via TRT Registry diabetic ESRD prevalence) and long-term ESRD risk reduction from early POCT `uACR` + ACEi/ARB/SGLT2i optimization. |

---

### Table F — Primary Care Infrastructure, POCT, B.E. 2562 Workforce & CDE Backfill (`Sector 2, Sector 3 & Sector 4`)

| Stella Variable Identifier | Current V64 Value | Exact Stella Unit | Conceptual Definition & Priority Evidence to Verify |
| :--- | :---: | :---: | :--- |
| `baseline_PC_teams` & `BE_2562_target_PC_teams` | `5,123` & `6,700` | `Teams` | Registered vs statutory target multidisciplinary Primary Care Teams (family physician + nurse practitioner + public health/allied team) under Thailand's **Primary Health System Act B.E. 2562** (MOPH Primary Health Care Division registry). |
| `team_training_duration` & `team_attrition_hazard` | `12` (`Months`) & `0.025/12` (`1/Months`) | `Months` & `1/Months` | Onboarding/preparation pipeline duration and baseline annual turnover (`2.5%/yr`) + burnout sensitivity under overload (`PC_workload_pressure > 1.05`). |
| `new_team_monthly_salary_cost` & `team_onboarding_unit_cost` | `145,000` & `300,000` | `Baht/Teams/Months` & `Baht/Teams` | Incremental pooled MOPH/PAO monthly personnel cost and one-time onboarding cost per newly added multidisciplinary PC team (HSRI PCC/SHPH workforce costing). |
| `ringfenced_capitation_per_team` | `22,000` | `Baht/Teams/Months` | Monthly ring-fenced ambulatory operational allocation per PC team protected from hospital inpatient cross-subsidization. |
| `facility_renovation_unit_cost` & `facility_service_life` | `1,200,000` & `240` (`20 yrs`) | `Baht/Teams` & `Months` | Capital cost to upgrade an SHPH/PCU clinic into a modern, patient-centered hub + monthly upkeep (`facility_upkeep_cost_per_team = 5,500 Baht/team/mo`). |
| `digital_POCT_unit_cost` & `digital_service_life` | `450,000` & `60` (`5 yrs`) | `Baht/Teams` & `Months` | Procurement cost per PC team for POCT `HbA1c` + `uACR` analyzers, non-mydriatic digital fundus camera & interoperable EMR interface + recurring IT/calibration (`digital_IT_cost_per_team = 6,500 Baht/team/mo`). |
| `CDE_training_cost_per_FTE`, `CDE_role_allowance_monthly` & `backfill_monthly_cost_per_CDE` | `48,000`, `3,000`, `9,000` | `Baht/FTE` & `Baht/FTE/Months` | Cost to certify 1 Diabetes Educator (`CDE`), monthly retention allowance, and subsidized auxiliary/locum backfill (`~0.30 FTE`) protecting counseling hours from routine clinic crowding, plus `CDE_DPP_panel_capacity` (`650 People/FTE`) and `CDE_DSMS_panel_capacity` (`450 People/FTE`). |

---

### Table G — Healthcare Unit Costs (`2026 Baht`) & Health-State Utilities (`Sector 5`)

| Stella Variable Identifier | Current V64 Value | Exact Stella Unit | Conceptual Definition & Priority Evidence to Verify |
| :--- | :---: | :---: | :--- |
| `PC_routine_visit_cost` | `380` | `Baht/Visits` | Full economic provider unit cost (staff + labs + essential drugs) per routine uncomplicated T2DM visit at SHPH/PCU, inflated to 2026 THB via Thai medical CPI (HITAP Standard Cost List & HSRI diabetes costing studies). |
| `PC_complex_visit_cost` | `550` | `Baht/Visits` | Unit cost per co-managed complex T2DM visit in multidisciplinary Primary Care (`Stock 6`). |
| `hospital_bypass_visit_cost` | `1,150` | `Baht/Visits` | Provider unit cost per routine uncomplicated T2DM outpatient visit at general/provincial/regional Hospital OPD (`770 Baht/visit` excess cost over Primary Care!). Verify HITAP District vs General/Regional Hospital OPD unit cost + lab/drug intensity differential. |
| `DKA_admission_cost` & `other_acute_admission_cost` | `32,000` & `20,500` | `Baht/Visits` | Mean inpatient hospitalization cost per DKA admission and per non-DKA diabetes ACSC acute admission/readmission (NHSO DRG RW $\times$ base rate / HITAP inpatient cost studies). |
| `ESRD_monthly_dialysis_cost` & `specialist_OPD_monthly_cost` | `16,500` & `1,072.5` (`0.65*1650`) | `Baht/People/Months` | Public payer monthly RRT cost per diabetic ESRD patient (weighted NHSO CAPD + HD + erythropoietin = `~198,000 Baht/yr`) and monthly specialist OPD cost for non-ESRD `Stock 7` patients. |
| `DPP_monthly_tariff_per_person`, `DSMS_monthly_tariff_per_person` & `VBP_benchmark_per_patient_month` | `38`, `65`, `50` | `Baht/People/Months` | Prospective bundled service tariffs for group IFG prevention, structured DSMS, and cross-setting pathway VBP / shared-savings pool per patient-month (NHSO P4P / chronic disease fee schedule benchmarks). |
| `monthly_cohort_QALYs` state utilities | `0.929` (Normo), `0.905` (IFG), `0.852` (Uncomp T2DM), `0.740` (Complex PC), `0.700` (Complex Hosp), `0.560` (ESRD) | `Dimensionless` (`QALY/Person-Year`) | Thai EQ-5D-5L health-state utility weights for general adults $\ge 35$, prediabetes, uncomplicated T2DM, T2DM with complications, and dialysis ESRD (Pattanaphesaj et al. Thai EQ-5D-5L tariff; Sakthong / HITAP Thai diabetes & CKD utility studies). |
| `annual_discount_rate` & `Thai_HTA_WTP_per_QALY` | `0.03` & `160,000` | `1/Years` & `Baht/QALY` | Official Thai Health Technology Assessment Guideline real discount rate (`3%/year`) and societal willingness-to-pay threshold (`160,000 Baht/QALY`; verify if any updated 2024–2026 HITAP threshold applies). |

---

## 4. Machine-Readable CSV Output Schema Requested from Claude Science

Ask Claude Science to append a fenced `csv` block using these exact columns so its output can be parsed directly into `build_v64_stmx.py`:

```csv
domain,stella_variable,current_v64_value,recommended_value,lower_95,upper_95,exact_stella_units,evidence_grade,thai_citation,international_citation,conversion_formula_notes
```
