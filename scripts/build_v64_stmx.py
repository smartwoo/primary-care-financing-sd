#!/usr/bin/env python3
"""
Generator, Layout Verifier & Dimensional-Consistency Checker for:
  Adequate Primary Care Financing - V64 Sterman Simplified.stmx

Strict Visual & Naming Conventions (following user's reference Stella layout):
  1. Naming Casing:
     - Stocks (<stock>): Capitalized Title Case (e.g., "Normoglycemic\nAdults 35 Plus").
     - Flows (<flow>) & Converters (<aux>): ALL lowercase EXCEPT proper nouns & standard
       acronyms (T2DM, IFG, PC, PCU, SHPH, OPD, POCT, EMR, IT, CDE, DSMS, DPP, VBP, P4P,
       DKA, ESRD, FTE, PV, QALY, QALYs, BAU, Thai, HTA, WTP, B.E. 2562).
  2. Breathable Spatial Geometry (5600 x 4850 canvas):
     - Roomy white-fill stocks (width=196, height=106, bold 11pt centered label).
     - Long unobstructed orthogonal flow pipes (780-920 px center-to-center stock spacing).
     - Smart label_side ("top" when converter/alias sits above target so connector exits downward
       cleanly; "bottom" when below target so connector exits upward cleanly — zero label crossings!).
     - Smooth outward-curving slate connectors (#94A3B8) and non-overlapping italic aliases.
     - Zero Equation Errors and Zero Unit Warnings in Stella Architect 1.9.1.
"""

import math
import re
import os
from collections import Counter
from xml.sax.saxutils import escape

OUT_PATH = "/home/antigravity/primary_care_financing/Adequate Primary Care Financing - V64 Sterman Simplified.stmx"

def cid(name):
    s = name.strip().replace('\n', '_')
    s = re.sub(r'[^A-Za-z0-9_]+', '_', s)
    return re.sub(r'_+', '_', s).strip('_')

# ==============================================================================
# 1. STOCKS — Title Case (Capital Letter) & Spacious 5600 x 4850 Coordinates
# ==============================================================================
# Sector 1: y = 40 .. 1520
#   Main horizontal chain at y = 580:
#     Stock 1 (Normoglycemic): x = 560,  y = 580
#     Stock 2 (Prediabetes):   x = 1420, y = 580
#     Stock 3 (Undiagnosed):   x = 2320, y = 580
#     Stock 4 (Appropriate PC):x = 3320, y = 580
#     Stock 5 (Habitual Byp):  x = 4460, y = 580
#   Lower clinical complexity chain at y = 1140:
#     Stock 6 (Complex PC):    x = 3320, y = 1140
#     Stock 7 (Specialist):    x = 4460, y = 1140

STOCKS = [
    # --- SECTOR 1: THAI ADULT 35+ T2DM TRACER POPULATION & BYPASSER ANATOMY ---
    dict(
        name="Normoglycemic\nAdults 35 Plus",
        eqn="27915431", units="People", x=560, y=580, color="#1D4ED8", sector=1,
        inflows=["entering_age_35_normoglycemic", "reverting_from_prediabetes"],
        outflows=["developing_prediabetes_IFG", "developing_T2DM_from_normoglycemia", "dying_normoglycemic"],
        doc="[NON-BYPASSER: At-Risk Healthy Adult Cohort] Thai adults aged 35+ with normal fasting glucose (85.15% of 32.78M non-diabetic adults in 2026; NHES VII & DOPA)."
    ),
    dict(
        name="Adults With\nPrediabetes IFG",
        eqn="4863433", units="People", x=1420, y=580, color="#2563EB", sector=1,
        inflows=["entering_age_35_with_prediabetes", "developing_prediabetes_IFG"],
        outflows=["reverting_from_prediabetes", "developing_T2DM_from_prediabetes", "dying_with_prediabetes"],
        doc="[NON-BYPASSER: High-Risk Prevention Pool] Adults aged 35+ with impaired fasting glucose (14.85% of non-diabetic adults; NHES VII). Targeted by Policy #3 CDE lifestyle prevention (Loop B1)."
    ),
    dict(
        name="Undiagnosed\nT2DM",
        eqn="1308473", units="People", x=2320, y=580, color="#D97706", sector=1,
        inflows=["entering_age_35_undiagnosed_T2DM", "developing_T2DM_from_normoglycemia", "developing_T2DM_from_prediabetes"],
        outflows=["diagnosing_into_primary_care", "entry_bypassing_at_diagnosis", "escalating_undiagnosed_to_specialist", "dying_undiagnosed_T2DM"],
        doc="[PRE-CARE POOL: Unaware T2DM] Adults 35+ living with undiagnosed T2DM (23.78% of 5.50M initial T2DM; NHES VII). Upon detection, patients either enroll in Designated PC (Stock 4) or become Entry Bypassers into Hospital OPD (Stock 5)."
    ),
    dict(
        name="Appropriate PC Panel\nUncomplicated T2DM",
        eqn="1903017", units="People", x=3320, y=580, color="#047857", sector=1,
        inflows=["entering_age_35_in_primary_care", "diagnosing_into_primary_care", "counter_referring_bypassers_back_to_PC", "stabilizing_complex_PC_cases"],
        outflows=["switching_from_PC_to_habitual_hospital_bypass", "retaining_new_PC_complications", "referring_new_PC_complications", "dying_in_primary_care_panel"],
        doc="[STOCK 4 — APPROPRIATE PRIMARY CARE PANEL (Contains Episodic Bypasser Subset)] Clinically uncomplicated T2DM patients registered with a designated Primary Care team (SHPH, PCC, or legitimate 21% hospital-hosted PCU catchment = 1.903M in 2026). Note: A behavioral subset (episodic_bypassers_in_PC_panel) still makes self-directed walk-in visits to Hospital OPD when POCT or trust is lacking."
    ),
    dict(
        name="Habitual Bypassers\nUncomplicated T2DM\nin Hospital OPD",
        eqn="1242465", units="People", x=4460, y=580, color="#DC2626", sector=1,
        inflows=["entering_age_35_bypassing_to_hospital_OPD", "entry_bypassing_at_diagnosis", "switching_from_PC_to_habitual_hospital_bypass", "hospital_retaining_stabilized_patients_in_OPD"],
        outflows=["counter_referring_bypassers_back_to_PC", "developing_complications_among_bypassers", "dying_among_habitual_bypassers"],
        doc="[STOCK 5 — 100% HABITUAL / STRUCTURAL BYPASSERS] Clinically uncomplicated, primary-care-manageable T2DM patients (1.242M in 2026; 79% of non-PCU hospital routine OPD) who use secondary/tertiary Hospital OPD as their usual source of routine care despite having a local PC alternative."
    ),
    dict(
        name="Complex T2DM\nCo Managed in\nPrimary Care",
        eqn="209699", units="People", x=3320, y=1140, color="#0D9488", sector=1,
        inflows=["retaining_new_PC_complications", "counter_referring_stabilized_complex_to_PC"],
        outflows=["referring_complex_PC_to_specialist", "stabilizing_complex_PC_cases", "dying_in_complex_PC_care"],
        doc="[STOCK 6 — APPROPRIATE SHARED PC CARE (NOT Bypassers)] Adults with T2DM complications safely co-managed in capable multidisciplinary primary care teams supported by shared EMR and specialist consultation."
    ),
    dict(
        name="Appropriate Specialist\nCare Complex T2DM\nand ESRD",
        eqn="838795", units="People", x=4460, y=1140, color="#7F1D1D", sector=1,
        inflows=["escalating_undiagnosed_to_specialist", "referring_new_PC_complications", "developing_complications_among_bypassers", "referring_complex_PC_to_specialist"],
        outflows=["counter_referring_stabilized_complex_to_PC", "hospital_retaining_stabilized_patients_in_OPD", "dying_in_specialist_and_ESRD_care"],
        doc="[STOCK 7 — CLINICALLY NECESSARY HOSPITAL CARE (NOT Bypassers)] Unstable medically complex T2DM and ESRD dialysis patients who clinically require hospital specialist care."
    ),

    # --- SECTOR 2: POLICY #1 — PC MODERNIZATION & POCT DIAGNOSTICS (x = 40..2520, y = 1600..2480) ---
    dict(
        name="Modernized\nPC Facilities",
        eqn="768", units="Teams", x=720, y=1980, color="#0057B8", sector=2,
        inflows=["commissioning_facility_renovations"],
        outflows=["depreciating_modernized_facilities"],
        doc="Number of PC team clinic hubs upgraded to attractive, modern first-contact environments (15% of 5,123 baseline, 5-yr CapEx rollout, 20-yr life)."
    ),
    dict(
        name="Digital Health and\nPOCT Equipped Teams",
        eqn="512", units="Teams", x=1860, y=1980, color="#0284C7", sector=2,
        inflows=["deploying_POCT_and_digital_systems"],
        outflows=["retiring_digital_equipment"],
        doc="PC teams equipped with point-of-care HbA1c/uACR analyzers, networked digital fundus cameras, and interoperable EMR (10% baseline, 2-yr rollout, 5-yr service life)."
    ),

    # --- SECTOR 3: POLICY #2 — MULTIDISCIPLINARY PC WORKFORCE (x = 2580..5460, y = 1600..2480) ---
    dict(
        name="PC Teams in\nTraining Pipeline",
        eqn="107", units="Teams", x=3360, y=1980, color="#059669", sector=3,
        inflows=["starting_PC_team_recruitment"],
        outflows=["deploying_trained_PC_teams"],
        doc="Multidisciplinary primary care teams in the 12-month preparation and MOPH/PAO deployment pipeline (Sterman Ch. 17-18)."
    ),
    dict(
        name="Active Multidisciplinary\nPC Teams",
        eqn="5123", units="Teams", x=4460, y=1980, color="#047857", sector=3,
        inflows=["deploying_trained_PC_teams"],
        outflows=["attriting_PC_teams"],
        doc="Operational multidisciplinary primary care teams nationwide (5,123 baseline -> 6,700 statutory target under B.E. 2562 Act within 5 years)."
    ),

    # --- SECTOR 4: POLICIES #3 & #4 — CDE, CONTROL, TRUST & CROSS-SETTING VBP (y = 2560..3620) ---
    dict(
        name="Prepared CDE\nEducators",
        eqn="512", units="FTE", x=660, y=2960, color="#B45309", sector=4,
        inflows=["training_CDE_educators"],
        outflows=["attriting_CDE_educators"],
        doc="Certified Diabetes Educators (FTE) prepared across PC teams (0.10/team baseline; scales toward 1.0/team under Policy #3)."
    ),
    dict(
        name="Controlled Glycemic\nShare in PC",
        eqn="0.38", units="Dimensionless", x=1680, y=2960, color="#047857", sector=4,
        inflows=["improving_PC_glycemic_control"],
        outflows=["eroding_PC_glycemic_control"],
        doc="Proportion of primary care T2DM patients achieving sustained HbA1c <7% without hypoglycemia (0.38 baseline)."
    ),
    dict(
        name="Controlled Glycemic\nShare in Hospital OPD",
        eqn="0.38", units="Dimensionless", x=2720, y=2960, color="#DC2626", sector=4,
        inflows=["improving_hospital_glycemic_control"],
        outflows=["eroding_hospital_glycemic_control"],
        doc="Proportion of hospital OPD habitual-bypasser T2DM patients achieving sustained glycemic control (0.38 baseline)."
    ),
    dict(
        name="Patient Trust in\nPrimary Care",
        eqn="0.50", units="Dimensionless", x=3760, y=2960, color="#7C3AED", sector=4,
        inflows=["building_patient_trust"],
        outflows=["eroding_patient_trust"],
        doc="Public perception of primary care attractiveness, clinical quality, and one-stop reliability [0..1] (Sterman Ch. 15-16)."
    ),
    dict(
        name="Cross Setting Care\nIntegration",
        eqn="0.20", units="Dimensionless", x=4800, y=2960, color="#6D28D9", sector=4,
        inflows=["building_cross_setting_integration"],
        outflows=["eroding_cross_setting_integration"],
        doc="Strength of PC-Hospital Integrated Practice Units (IPU) and specialist confidence to counter-refer downward [0..1]."
    ),

    # --- SECTOR 5: CUMULATIVE OUTCOMES, PV EXPENDITURES & OPTIMIZATION PAYOFFS (y = 3700..4760) ---
    dict(
        name="Cumulative New\nT2DM Onset",
        eqn="0", units="People", x=620, y=4040, color="#1D4ED8", sector=5,
        inflows=["accumulating_T2DM_onset"], outflows=[],
        doc="Outcome 1 integral: Cumulative new adult T2DM onset cases since 2026."
    ),
    dict(
        name="Cumulative Complications\nAll Settings",
        eqn="0", units="Visits", x=1480, y=4040, color="#B91C1C", sector=5,
        inflows=["accumulating_all_complications"], outflows=[],
        doc="Outcome 2 integral: Cumulative chronic complication episodes plus acute DKA hospitalisations across PC and hospital settings."
    ),
    dict(
        name="Cumulative DKA\nAdmissions",
        eqn="0", units="Visits", x=2340, y=4040, color="#991B1B", sector=5,
        inflows=["accumulating_DKA_admissions"], outflows=[],
        doc="Cumulative preventable Diabetic Ketoacidosis (DKA) inpatient admissions since 2026."
    ),
    dict(
        name="Cumulative Hospital\nBypass Visits",
        eqn="0", units="Visits", x=3200, y=4040, color="#D97706", sector=5,
        inflows=["accumulating_bypass_visits"], outflows=[],
        doc="Outcome 3 integral: Cumulative avoidable hospital OPD visits by Habitual Bypassers (Stock 5) plus Episodic Bypassers (Subset of Stock 4)."
    ),
    dict(
        name="PV Total Health System\nExpenditure",
        eqn="0", units="Baht", x=4080, y=4040, color="#0F172A", sector=5,
        inflows=["accumulating_discounted_expenditure"], outflows=[],
        doc="Outcome 4 integral: Present Value (discounted at 3%/year) of total T2DM healthcare expenditure across Primary Care, Hospitals, and Policies #1-#4."
    ),
    dict(
        name="PV Cohort\nQALYs",
        eqn="0", units="QALY", x=4820, y=4040, color="#047857", sector=5,
        inflows=["accumulating_discounted_QALYs"], outflows=[],
        doc="Present Value (discounted at 3%/year) of quality-adjusted life years lived by the Thai adult 35+ cohort."
    ),
    dict(
        name="PV Excess Bypass\nExpenditure",
        eqn="0", units="Baht", x=5520, y=4040, color="#DC2626", sector=5,
        inflows=["accumulating_discounted_bypass_excess"], outflows=[],
        doc="Outcome 5 integral: Present Value (discounted at 3%/year) of avoidable excess healthcare expenditure caused by hospital OPD bypassing vs Primary Care."
    ),
]

# ==============================================================================
# 2. FLOWS — Strictly lowercase except proper nouns/acronyms + Clean Orthogonal Pipes
# ==============================================================================
# Stock half-width = 98, half-height = 53
FLOWS = [
    # Sector 1 main chain (y = 580)
    dict(name="entering age 35\nnormoglycemic", units="People/Months", x=270, y=580, lside="bottom",
         pts=[(90,580),(462,580)], sector=1,
         eqn="(annual_adults_turning_35_cohort/age_35_cohort_window)*0.965*0.905",
         doc="Monthly cohort turning age 35 without diabetes or IFG."),
    dict(name="developing\nprediabetes IFG", units="People/Months", x=890, y=545, lside="top",
         pts=[(658,545),(1322,545)], sector=1,
         eqn="Normoglycemic_Adults_35_Plus*baseline_IFG_onset_hazard*(1-0.18*IFG_prevention_coverage)",
         doc="Progression from normoglycemia to impaired fasting glucose (~1.1%/year baseline)."),
    dict(name="reverting from\nprediabetes", units="People/Months", x=1090, y=615, lside="bottom",
         pts=[(1322,615),(658,615)], sector=1,
         eqn="Adults_With_Prediabetes_IFG*baseline_IFG_regression_hazard*(1+0.65*IFG_prevention_coverage)",
         doc="Glycemic normalization from IFG back to normoglycemia, accelerated by structured CDE lifestyle support."),
    dict(name="developing T2DM from\nnormoglycemia", units="People/Months", x=1420, y=310, lside="top",
         pts=[(500,527),(500,310),(2260,310),(2260,527)], sector=1,
         eqn="Normoglycemic_Adults_35_Plus*normoglycemic_T2DM_hazard*(1-0.18*IFG_prevention_coverage)",
         doc="Direct T2DM incidence from normoglycemic adults (~0.16%/year)."),
    dict(name="entering age 35\nwith prediabetes", units="People/Months", x=1420, y=425, lside="right",
         pts=[(1420,350),(1420,527)], sector=1,
         eqn="(annual_adults_turning_35_cohort/age_35_cohort_window)*0.965*0.095",
         doc="Monthly cohort turning age 35 with existing IFG prediabetes."),
    dict(name="developing T2DM\nfrom prediabetes", units="People/Months", x=1870, y=580, lside="bottom",
         pts=[(1518,580),(2222,580)], sector=1,
         eqn="Adults_With_Prediabetes_IFG*baseline_IFG_progression_hazard*(1-0.42*IFG_prevention_coverage)",
         doc="Progression from IFG prediabetes to T2DM (reduced up to 42% at full Policy #3 CDE/DPP coverage)."),
    dict(name="entering age 35\nundiagnosed T2DM", units="People/Months", x=2320, y=425, lside="right",
         pts=[(2320,350),(2320,527)], sector=1,
         eqn="(annual_adults_turning_35_cohort/age_35_cohort_window)*0.035*0.536",
         doc="Monthly cohort turning age 35 with undiagnosed T2DM."),
    dict(name="diagnosing into\nprimary care", units="People/Months", x=2820, y=580, lside="bottom",
         pts=[(2418,580),(3222,580)], sector=1,
         eqn="Undiagnosed_T2DM*monthly_screening_detection_hazard*PC_first_contact_choice_share",
         doc="Newly detected T2DM patients enrolling appropriately in Designated Primary Care (Stock 4)."),
    dict(name="entry bypassing\nat diagnosis", units="People/Months", x=3390, y=220, lside="top",
         pts=[(2380,527),(2380,220),(4400,220),(4400,527)], sector=1,
         eqn="Undiagnosed_T2DM*monthly_screening_detection_hazard*(1-PC_first_contact_choice_share)",
         doc="Bypasser Inflow #1: Newly diagnosed uncomplicated T2DM patients skipping local primary care to register directly at Hospital OPD (Stock 5)."),
    dict(name="escalating undiagnosed\nto specialist", units="People/Months", x=2320, y=1195, lside="bottom",
         pts=[(2320,633),(2320,1195),(4362,1195)], sector=1,
         eqn="Undiagnosed_T2DM*undiagnosed_escalation_hazard",
         doc="Undiagnosed T2DM presenting late with severe complications directly to Appropriate Specialist Care (Stock 7)."),
    dict(name="entering age 35\nin primary care", units="People/Months", x=3320, y=425, lside="right",
         pts=[(3320,350),(3320,527)], sector=1,
         eqn="(annual_adults_turning_35_cohort/age_35_cohort_window)*0.035*0.464*PC_first_contact_choice_share",
         doc="Diagnosed 35-year-old T2DM entrants enrolling in Designated Primary Care (Stock 4)."),
    dict(name="entering age 35 bypassing\nto hospital OPD", units="People/Months", x=4510, y=425, lside="right",
         pts=[(4510,350),(4510,527)], sector=1,
         eqn="(annual_adults_turning_35_cohort/age_35_cohort_window)*0.035*0.464*(1-PC_first_contact_choice_share)",
         doc="Bypasser Inflow #2: Diagnosed 35-year-old uncomplicated T2DM entrants bypassing local PC into Hospital OPD (Stock 5)."),
    dict(name="switching from PC to\nhabitual hospital bypass", units="People/Months", x=3760, y=545, lside="top",
         pts=[(3418,545),(4362,545)], sector=1,
         eqn="Appropriate_PC_Panel_Uncomplicated_T2DM*MAX(min_PC_bypass_hazard,base_PC_bypass_hazard*(1.40-0.90*Patient_Trust_in_Primary_Care)*(1.20-0.55*POCT_equipped_team_share)*MAX(0.65,PC_workload_pressure))",
         doc="Bypasser Inflow #3 (Loop R1): PC-registered patients abandoning local clinics to become Habitual Hospital Bypassers (Stock 5)."),
    dict(name="counter referring bypassers\nback to PC", units="People/Months", x=4020, y=615, lside="bottom",
         pts=[(4362,615),(3418,615)], sector=1,
         eqn="Habitual_Bypassers_Uncomplicated_T2DM_in_Hospital_OPD*(base_counter_referral_hazard+max_VBP_counter_referral_gain*Cross_Setting_Care_Integration*Patient_Trust_in_Primary_Care)*PC_capacity_absorption_gate",
         doc="Bypasser Resolution Outflow (Loop B3): Downward counter-referral and voluntary return of Habitual Bypassers (Stock 5) back to Designated Primary Care (Stock 4)."),
    dict(name="retaining new PC\ncomplications", units="People/Months", x=3265, y=800, lside="left",
         pts=[(3265,633),(3265,1087)], sector=1,
         eqn="gross_new_complications_in_PC*PC_complex_comanagement_share",
         doc="Newly complicated PC patients safely retained and co-managed in capable PC teams (Stock 6)."),
    dict(name="stabilizing complex\nPC cases", units="People/Months", x=3375, y=920, lside="right",
         pts=[(3375,1087),(3375,633)], sector=1,
         eqn="Complex_T2DM_Co_Managed_in_Primary_Care*complex_PC_stabilization_hazard*(0.55+0.85*PC_clinical_capability)",
         doc="Clinical stabilization of co-managed complex PC patients back into Stock 4."),
    dict(name="referring new PC\ncomplications", units="People/Months", x=3890, y=920, lside="top",
         pts=[(3418,625),(3890,920),(4362,1095)], sector=1,
         eqn="gross_new_complications_in_PC*(1-PC_complex_comanagement_share)",
         doc="Appropriate clinical referral of complex cases exceeding PC capability to Hospital Specialist Care (Stock 7 — NOT bypassing)."),
    dict(name="developing complications\namong bypassers", units="People/Months", x=4405, y=800, lside="left",
         pts=[(4405,633),(4405,1087)], sector=1,
         eqn="Habitual_Bypassers_Uncomplicated_T2DM_in_Hospital_OPD*uncomplicated_complication_hazard*hospital_complication_risk_multiplier",
         doc="Progression from uncomplicated to complex diabetes among Habitual Bypassers in Hospital OPD."),
    dict(name="hospital retaining stabilized\npatients in OPD", units="People/Months", x=4515, y=920, lside="right",
         pts=[(4515,1087),(4515,633)], sector=1,
         eqn="Appropriate_Specialist_Care_Complex_T2DM_and_ESRD*specialist_stepdown_OPD_hazard*(1-0.55*Cross_Setting_Care_Integration)",
         doc="Bypasser Inflow #4: Clinically stabilized specialist patients retained in hospital general OPD (Stock 5) instead of counter-referring to PC."),
    dict(name="referring complex PC\nto specialist", units="People/Months", x=3760, y=1105, lside="top",
         pts=[(3418,1105),(4362,1105)], sector=1,
         eqn="Complex_T2DM_Co_Managed_in_Primary_Care*complex_PC_referral_hazard*(1.25-0.65*PC_clinical_capability)",
         doc="Appropriate clinical escalation of unstable complex PC patients to Stock 7."),
    dict(name="counter referring stabilized\ncomplex to PC", units="People/Months", x=4020, y=1175, lside="bottom",
         pts=[(4362,1175),(3418,1175)], sector=1,
         eqn="Appropriate_Specialist_Care_Complex_T2DM_and_ESRD*(base_specialist_counter_ref_hazard+VBP_specialist_counter_ref_gain*Cross_Setting_Care_Integration)*PC_capacity_absorption_gate",
         doc="Shared-care counter-referral of stabilized complex patients from Stock 7 to Stock 6 under Policy #4 VBP."),

    # Mortality outflows (clean vertical drop pipes)
    dict(name="dying\nnormoglycemic", units="People/Months", x=560, y=755, lside="bottom",
         pts=[(560,633),(560,865)], sector=1,
         eqn="Normoglycemic_Adults_35_Plus*baseline_adult_mortality_hazard",
         doc="Background all-cause mortality among normoglycemic adults 35+."),
    dict(name="dying with\nprediabetes", units="People/Months", x=1420, y=755, lside="bottom",
         pts=[(1420,633),(1420,865)], sector=1,
         eqn="Adults_With_Prediabetes_IFG*baseline_adult_mortality_hazard*1.05",
         doc="Mortality among adults 35+ with IFG prediabetes (RR = 1.05)."),
    dict(name="dying undiagnosed\nT2DM", units="People/Months", x=2140, y=755, lside="left",
         pts=[(2250,633),(2140,633),(2140,865)], sector=1,
         eqn="Undiagnosed_T2DM*baseline_adult_mortality_hazard*1.35",
         doc="Mortality among undiagnosed T2DM adults (RR = 1.35)."),
    dict(name="dying in primary\ncare panel", units="People/Months", x=3090, y=755, lside="left",
         pts=[(3240,633),(3090,633),(3090,865)], sector=1,
         eqn="Appropriate_PC_Panel_Uncomplicated_T2DM*baseline_adult_mortality_hazard*(1.10+0.25*(1-Controlled_Glycemic_Share_in_PC))",
         doc="Mortality among Stock 4 PC T2DM patients."),
    dict(name="dying among habitual\nbypassers", units="People/Months", x=4710, y=755, lside="right",
         pts=[(4558,615),(4710,615),(4710,865)], sector=1,
         eqn="Habitual_Bypassers_Uncomplicated_T2DM_in_Hospital_OPD*baseline_adult_mortality_hazard*(1.12+0.25*(1-Controlled_Glycemic_Share_in_Hospital_OPD))",
         doc="Mortality among Stock 5 Habitual Bypassers in Hospital OPD."),
    dict(name="dying in complex\nPC care", units="People/Months", x=3320, y=1320, lside="bottom",
         pts=[(3320,1193),(3320,1430)], sector=1,
         eqn="Complex_T2DM_Co_Managed_in_Primary_Care*baseline_adult_mortality_hazard*1.55",
         doc="Mortality among Stock 6 complex T2DM patients in primary care."),
    dict(name="dying in specialist\nand ESRD care", units="People/Months", x=4460, y=1320, lside="bottom",
         pts=[(4460,1193),(4460,1430)], sector=1,
         eqn="Appropriate_Specialist_Care_Complex_T2DM_and_ESRD*baseline_adult_mortality_hazard*(1.95-0.25*Cross_Setting_Care_Integration)+monthly_DKA_admissions*DKA_deaths_per_admission",
         doc="Mortality among Stock 7 severe complex/ESRD patients plus inpatient DKA case fatality (~4%)."),

    # Sector 2 flows (Policy #1, y = 1980)
    dict(name="commissioning facility\nrenovations", units="Teams/Months", x=390, y=1980, lside="bottom",
         pts=[(160,1980),(622,1980)], sector=2,
         eqn="policy_1_facility_capex_spending/facility_renovation_unit_cost",
         doc="Clinics completing modernization (1.2M baht/hub over 5-year rollout under Policy #1)."),
    dict(name="depreciating modernized\nfacilities", units="Teams/Months", x=1060, y=1980, lside="bottom",
         pts=[(818,1980),(1290,1980)], sector=2,
         eqn="(Modernized_PC_Facilities/facility_service_life)*(2.2-1.2*policy_1_maintenance_adequacy)",
         doc="20-year facility wear-and-tear; accelerates 2.2x if recurring maintenance & IT budget is absent."),
    dict(name="deploying POCT and\ndigital systems", units="Teams/Months", x=1540, y=1980, lside="bottom",
         pts=[(1340,1980),(1762,1980)], sector=2,
         eqn="policy_1_digital_POCT_capex_spending/digital_POCT_unit_cost",
         doc="PC teams newly equipped with POCT (HbA1c, uACR), networked fundus cameras & shared EMR (2-year rollout)."),
    dict(name="retiring digital\nequipment", units="Teams/Months", x=2200, y=1980, lside="bottom",
         pts=[(1958,1980),(2430,1980)], sector=2,
         eqn="(Digital_Health_and_POCT_Equipped_Teams/digital_service_life)*(2.0-1.0*policy_1_maintenance_adequacy)",
         doc="5-year digital diagnostic lifecycle turnover."),

    # Sector 3 flows (Policy #2, y = 1980)
    dict(name="starting PC team\nrecruitment", units="Teams/Months", x=2980, y=1980, lside="bottom",
         pts=[(2720,1980),(3262,1980)], sector=3,
         eqn="Active_Multidisciplinary_PC_Teams*team_attrition_hazard+(policy_2_recruitment_spending/team_onboarding_unit_cost)",
         doc="Baseline replacement starts plus Policy #2 expansion recruitment toward 6,700 multidisciplinary teams."),
    dict(name="deploying trained\nPC teams", units="Teams/Months", x=3910, y=1980, lside="bottom",
         pts=[(3458,1980),(4362,1980)], sector=3,
         eqn="PC_Teams_in_Training_Pipeline/team_training_duration",
         doc="Deployment of prepared multidisciplinary PC teams after 12-month onboarding."),
    dict(name="attriting\nPC teams", units="Teams/Months", x=4920, y=1980, lside="bottom",
         pts=[(4558,1980),(5260,1980)], sector=3,
         eqn="Active_Multidisciplinary_PC_Teams*team_attrition_hazard*(1+0.90*MAX(0,PC_workload_pressure-1.05)*(1-0.70*ringfenced_capitation_index))+MAX(0,MAX(0,Active_Multidisciplinary_PC_Teams-baseline_PC_teams)-(policy_2_team_salary_spending/new_team_monthly_salary_cost))/unfunded_team_release_time",
         doc="Baseline retirement/turnover (2.5%/yr) amplified by clinical overextension burnout (Loop R2) or salary defunding."),

    # Sector 4 flows (Policies #3 & #4, y = 2960)
    dict(name="training CDE\neducators", units="FTE/Months", x=350, y=2960, lside="bottom",
         pts=[(140,2960),(562,2960)], sector=4,
         eqn="policy_3_CDE_training_spending/CDE_training_cost_per_FTE",
         doc="Preparation and certification of designated Certified Diabetes Educators (CDE) under Policy #3."),
    dict(name="attriting CDE\neducators", units="FTE/Months", x=970, y=2960, lside="bottom",
         pts=[(758,2960),(1170,2960)], sector=4,
         eqn="MAX(0,Prepared_CDE_Educators-baseline_CDE_FTE)*CDE_attrition_hazard*(1-0.60*CDE_allowance_coverage)",
         doc="CDE role attrition, reduced by 60% when dedicated CDE role allowances are paid."),
    dict(name="improving PC\nglycemic control", units="1/Months", x=1380, y=2960, lside="bottom",
         pts=[(1200,2960),(1582,2960)], sector=4,
         eqn="MAX(0,target_PC_glycemic_control-Controlled_Glycemic_Share_in_PC)/glycemic_control_response_time",
         doc="Upward adjustment in PC glycemic control share over 6-month physiological/titration time."),
    dict(name="eroding PC\nglycemic control", units="1/Months", x=1980, y=2960, lside="bottom",
         pts=[(1778,2960),(2170,2960)], sector=4,
         eqn="MAX(0,Controlled_Glycemic_Share_in_PC-target_PC_glycemic_control)/glycemic_control_response_time",
         doc="Erosion in PC glycemic control when clinic crowding compresses consultations to 2-3 minutes."),
    dict(name="improving hospital\nglycemic control", units="1/Months", x=2420, y=2960, lside="bottom",
         pts=[(2240,2960),(2622,2960)], sector=4,
         eqn="MAX(0,target_hospital_glycemic_control-Controlled_Glycemic_Share_in_Hospital_OPD)/glycemic_control_response_time",
         doc="Improvement in hospital OPD glycemic control from Policy #4 non-PC P4P benchmarks and decongested clinics."),
    dict(name="eroding hospital\nglycemic control", units="1/Months", x=3020, y=2960, lside="bottom",
         pts=[(2818,2960),(3210,2960)], sector=4,
         eqn="MAX(0,Controlled_Glycemic_Share_in_Hospital_OPD-target_hospital_glycemic_control)/glycemic_control_response_time",
         doc="Erosion in hospital OPD glycemic control under heavy bypassing congestion."),
    dict(name="building patient\ntrust", units="1/Months", x=3460, y=2960, lside="bottom",
         pts=[(3280,2960),(3662,2960)], sector=4,
         eqn="MAX(0,target_patient_trust-Patient_Trust_in_Primary_Care)/trust_building_time",
         doc="Gradual trust formation (12-month delay) as patients experience modern clinics, POCT, and unhurried care (Loop R3)."),
    dict(name="eroding patient\ntrust", units="1/Months", x=4060, y=2960, lside="bottom",
         pts=[(3858,2960),(4250,2960)], sector=4,
         eqn="MAX(0,Patient_Trust_in_Primary_Care-target_patient_trust)/trust_erosion_time",
         doc="Asymmetric faster trust erosion (8-month delay) when clinics are cramped or rushed."),
    dict(name="building cross setting\nintegration", units="1/Months", x=4500, y=2960, lside="bottom",
         pts=[(4320,2960),(4702,2960)], sector=4,
         eqn="MAX(0,target_cross_setting_integration-Cross_Setting_Care_Integration)/integration_building_time",
         doc="Formation of PC-Hospital Integrated Practice Units & counter-referral trust over 15 months under Policy #4 Shared-Savings VBP."),
    dict(name="eroding cross setting\nintegration", units="1/Months", x=5110, y=2960, lside="bottom",
         pts=[(4898,2960),(5310,2960)], sector=4,
         eqn="MAX(0,Cross_Setting_Care_Integration-target_cross_setting_integration)/integration_erosion_time",
         doc="Decay of cross-setting care coordination if shared-savings alignment or interoperable EMR is withdrawn."),

    # Sector 5 accounting flows (y = 4040)
    dict(name="accumulating\nT2DM onset", units="People/Months", x=330, y=4040, lside="bottom",
         pts=[(140,4040),(522,4040)], sector=5,
         eqn="monthly_new_T2DM_onset", doc="Monthly flow into Cumulative New T2DM Onset."),
    dict(name="accumulating all\ncomplications", units="Visits/Months", x=1190, y=4040, lside="bottom",
         pts=[(1000,4040),(1382,4040)], sector=5,
         eqn="monthly_complication_episodes_all_settings", doc="Monthly flow into Cumulative Complications All Settings."),
    dict(name="accumulating\nDKA admissions", units="Visits/Months", x=2050, y=4040, lside="bottom",
         pts=[(1860,4040),(2242,4040)], sector=5,
         eqn="monthly_DKA_admissions", doc="Monthly flow into Cumulative DKA Admissions."),
    dict(name="accumulating\nbypass visits", units="Visits/Months", x=2910, y=4040, lside="bottom",
         pts=[(2720,4040),(3102,4040)], sector=5,
         eqn="monthly_hospital_bypass_visits", doc="Monthly flow into Cumulative Hospital Bypass Visits."),
    dict(name="accumulating discounted\nexpenditure", units="Baht/Months", x=3790, y=4040, lside="bottom",
         pts=[(3600,4040),(3982,4040)], sector=5,
         eqn="total_monthly_T2DM_expenditure*discount_factor", doc="Discounted monthly health expenditure flow."),
    dict(name="accumulating\ndiscounted QALYs", units="QALY/Months", x=4550, y=4040, lside="bottom",
         pts=[(4380,4040),(4722,4040)], sector=5,
         eqn="monthly_cohort_QALYs*discount_factor", doc="Discounted monthly cohort QALY flow."),
    dict(name="accumulating discounted\nbypass excess", units="Baht/Months", x=5240, y=4040, lside="bottom",
         pts=[(5060,4040),(5422,4040)], sector=5,
         eqn="excess_expenditure_from_bypassing_monthly*discount_factor", doc="Discounted monthly excess expenditure caused by hospital bypassing."),
]

# ==============================================================================
# 3. CONVERTERS (<aux>) — Strictly lowercase except proper nouns/acronyms
#    Spacious, zero-overlap layout modeled directly on image.png!
# ==============================================================================
AUXS = [
    # --- Sector 1 Converters ---
    dict(
        name="annual adults turning\n35 cohort", eqn="TIME", units="People", x=180, y=350, lside="top", sector=1,
        gf=dict(
            xmin=0, xmax=480,
            xpts="0,24,48,72,96,120,144,168,192,216,240,300,360,420,480",
            ypts="965000,941000,968000,959000,830000,790000,785000,800000,799000,777000,783000,735000,685000,640000,600000"
        ),
        doc="Thai DOPA / NESDC demographic projection of adults turning age 35 each year (2026-2066), formulated as a Graphical Table Function (Sterman Ch. 14.1)."
    ),
    dict(name="age 35 cohort\nwindow", eqn="12", units="Months", x=380, y=350, lside="top", sector=1,
         doc="12-month annual cohort entry period converting annual cohort size into monthly entrants."),
    dict(name="months per\nyear", eqn="12", units="Months/Years", x=1650, y=130, lside="top", sector=1,
         doc="Calendar conversion constant (12 Months/Year)."),
    dict(name="baseline IFG\nonset hazard", eqn="0.011/12", units="1/Months", x=990, y=410, lside="top", sector=1,
         doc="Monthly normoglycemia-to-IFG incidence hazard (~1.1%/year)."),
    dict(name="baseline IFG\nregression hazard", eqn="0.040/12", units="1/Months", x=990, y=755, lside="bottom", sector=1,
         doc="Monthly spontaneous glycemic normalization hazard from IFG (~4.0%/year)."),
    dict(name="normoglycemic\nT2DM hazard", eqn="0.0016/12", units="1/Months", x=1160, y=160, lside="top", sector=1,
         doc="Direct monthly T2DM incidence hazard among normoglycemic adults 35+ (~0.16%/year)."),
    dict(name="baseline IFG\nprogression hazard", eqn="0.038/12", units="1/Months", x=1870, y=755, lside="bottom", sector=1,
         doc="Baseline monthly progression hazard from IFG prediabetes to T2DM (~3.8%/year)."),
    dict(name="baseline adult\nmortality hazard", eqn="524265/37309525/12", units="1/Months", x=840, y=960, lside="bottom", sector=1,
         doc="Thai DOPA age-matched adult 35+ monthly background mortality hazard (~0.001171/month)."),
    dict(name="adults without\ndiabetes", units="People", x=1160, y=960, lside="bottom", sector=1,
         eqn="Normoglycemic_Adults_35_Plus+Adults_With_Prediabetes_IFG",
         doc="Total living adults aged 35+ without diabetes."),
    dict(name="total T2DM\npopulation", units="People", x=1680, y=1140, lside="bottom", sector=1,
         eqn="Undiagnosed_T2DM+Appropriate_PC_Panel_Uncomplicated_T2DM+Habitual_Bypassers_Uncomplicated_T2DM_in_Hospital_OPD+Complex_T2DM_Co_Managed_in_Primary_Care+Appropriate_Specialist_Care_Complex_T2DM_and_ESRD",
         doc="Total adults aged 35+ living with T2DM across all 5 diabetes stocks (5.50M = 14.37% prevalence in 2026; NHES VII)."),
    dict(name="living adults\n35 plus", units="People", x=1160, y=1140, lside="bottom", sector=1,
         eqn="adults_without_diabetes+total_T2DM_population",
         doc="Total living Thai population aged 35 and over across all 7 mutually exclusive health states (38.28M in 2026)."),
    dict(name="monthly new\nT2DM onset", units="People/Months", x=1870, y=160, lside="top", sector=1,
         eqn="developing_T2DM_from_normoglycemia+developing_T2DM_from_prediabetes",
         doc="Total new T2DM cases per month from both normoglycemic and prediabetic (IFG) adults."),
    dict(name="annual T2DM onset rate\nper 1000 at risk", units="1/Years", x=2120, y=130, lside="top", sector=1,
         eqn="SAFEDIV(monthly_new_T2DM_onset*months_per_year*1000,adults_without_diabetes)",
         doc="Desirable Outcome #1 Headline Indicator: Annual new T2DM cases per 1,000 non-diabetic adults aged 35+ (1/Years)."),
    dict(name="base screening\nhazard", eqn="0.14/12", units="1/Months", x=2620, y=760, lside="bottom", sector=1,
         doc="Baseline opportunistic T2DM detection hazard (~14%/year)."),
    dict(name="monthly screening\ndetection hazard", units="1/Months", x=2820, y=760, lside="bottom", sector=1,
         eqn="base_screening_hazard*(1+0.35*POCT_equipped_team_share+0.25*workforce_expansion_progress+0.20*IFG_prevention_coverage)",
         doc="Monthly detection rate of undiagnosed T2DM, enhanced by POCT HbA1c availability, expanded PC teams, and community screening."),
    dict(name="PC first contact\nchoice share", units="Dimensionless", x=2860, y=380, lside="top", sector=1,
         eqn="MIN(0.92,MAX(0.25,0.22+0.78*Patient_Trust_in_Primary_Care*MIN(1.05,PC_encounter_time_adequacy+0.15)))",
         doc="Share of newly diagnosed uncomplicated T2DM patients choosing Designated Primary Care (Stock 4) vs becoming Entry Bypassers in Hospital OPD (Stock 5)."),
    dict(name="undiagnosed escalation\nhazard", eqn="0.022/12", units="1/Months", x=2060, y=1320, lside="bottom", sector=1,
         doc="Monthly rate at which undiagnosed T2DM patients present late with severe complications."),
    dict(name="base PC bypass\nhazard", eqn="0.062/12", units="1/Months", x=3740, y=370, lside="top", sector=1,
         doc="Reference usual-care switching hazard from Designated PC (Stock 4) to Habitual Hospital Bypass (Stock 5)."),
    dict(name="min PC bypass\nhazard", eqn="0.0004", units="1/Months", x=4040, y=370, lside="top", sector=1,
         doc="Minimum residual patient relocation/switching rate to Hospital OPD."),
    dict(name="base counter referral\nhazard", eqn="0.018/12", units="1/Months", x=3740, y=750, lside="bottom", sector=1,
         doc="Low BAU downward return hazard from Habitual Hospital Bypass (Stock 5) to Designated PC (Stock 4)."),
    dict(name="max VBP counter\nreferral gain", eqn="0.30/12", units="1/Months", x=4040, y=750, lside="bottom", sector=1,
         doc="Additional monthly downward counter-referral hazard unlocked by Policy #4 Shared-Savings VBP & PC Trust."),
    dict(name="routine T2DM visit\nfrequency", eqn="0.35", units="Visits/People/Months", x=3580, y=880, lside="bottom", sector=1,
         doc="Routine T2DM outpatient consultation frequency (0.35 visits/person/month = 4.2 visits/year)."),
    dict(name="complex PC visit\nfrequency", eqn="0.65", units="Visits/People/Months", x=3020, y=1320, lside="bottom", sector=1,
         doc="Multidisciplinary follow-up visit frequency for complex T2DM co-managed in PC (7.8 visits/year)."),

    # --- EXPLICIT BYPASSER ANATOMY VARIABLES ---
    dict(name="direct bypass visit\nprobability", units="Dimensionless", x=4940, y=340, lside="top", sector=1,
         eqn="MIN(0.25,MAX(0.012,0.14*(1.30-0.80*Patient_Trust_in_Primary_Care)*(1.15-0.55*POCT_equipped_team_share)))",
         doc="Fraction of PC-registered patients (inside Stock 4) who episodically self-refer to Hospital OPD for labs/drugs/reassurance."),
    dict(name="episodic bypassers\nin PC panel", units="People", x=5220, y=340, lside="top", sector=1,
         eqn="Appropriate_PC_Panel_Uncomplicated_T2DM*direct_bypass_visit_probability",
         doc="[BYPASSER GROUP B — SUBSET OF STOCK 4] Number of PC-registered T2DM patients inside Stock 4 who episodically walk into Hospital OPD while nominally registered in Primary Care."),
    dict(name="total active bypasser\npatients", units="People", x=5220, y=540, lside="bottom", sector=1,
         eqn="Habitual_Bypassers_Uncomplicated_T2DM_in_Hospital_OPD+episodic_bypassers_in_PC_panel",
         doc="[TOTAL BYPASSERS IN MODEL (People)] Sum of Stock 5 (Habitual Bypassers) + episodic_bypassers_in_PC_panel (Subset of Stock 4). Excludes Stock 7 clinically necessary specialist care!"),
    dict(name="habitual bypasser OPD\nvisits monthly", units="Visits/Months", x=4940, y=540, lside="bottom", sector=1,
         eqn="Habitual_Bypassers_Uncomplicated_T2DM_in_Hospital_OPD*routine_T2DM_visit_frequency",
         doc="Monthly avoidable hospital OPD visits generated by Stock 5 (Habitual Bypassers)."),
    dict(name="episodic direct\nbypass visits", units="Visits/Months", x=4940, y=730, lside="bottom", sector=1,
         eqn="episodic_bypassers_in_PC_panel*routine_T2DM_visit_frequency",
         doc="Monthly avoidable self-directed hospital walk-in visits generated by the Episodic Bypasser subset inside Stock 4."),
    dict(name="monthly hospital\nbypass visits", units="Visits/Months", x=5220, y=730, lside="bottom", sector=1,
         eqn="habitual_bypasser_OPD_visits_monthly+episodic_direct_bypass_visits",
         doc="Desirable Outcome #3 Headline Indicator: Total monthly avoidable hospital OPD visits."),

    dict(name="uncomplicated complication\nhazard", eqn="0.032/12", units="1/Months", x=2580, y=980, lside="top", sector=1,
         doc="Baseline monthly complication progression hazard among uncontrolled uncomplicated T2DM (~3.2%/year)."),
    dict(name="PC complication\nrisk multiplier", units="Dimensionless", x=2840, y=980, lside="top", sector=1,
         eqn="(Controlled_Glycemic_Share_in_PC*0.385+(1-Controlled_Glycemic_Share_in_PC)*1.0)*(1-0.18*POCT_equipped_team_share-0.14*VBP_P4P_quality_index)",
         doc="Relative complication hazard in PC (controlled HR = 0.385, further reduced by POCT uACR/retinal screening and P4P)."),
    dict(name="hospital complication\nrisk multiplier", units="Dimensionless", x=4740, y=940, lside="bottom", sector=1,
         eqn="(Controlled_Glycemic_Share_in_Hospital_OPD*0.385+(1-Controlled_Glycemic_Share_in_Hospital_OPD)*1.0)*(1-0.12*VBP_P4P_quality_index)",
         doc="Relative complication hazard among Habitual Bypassers in Hospital OPD."),
    dict(name="gross new\ncomplications in PC", units="People/Months", x=3060, y=980, lside="bottom", sector=1,
         eqn="Appropriate_PC_Panel_Uncomplicated_T2DM*uncomplicated_complication_hazard*PC_complication_risk_multiplier",
         doc="Monthly new chronic diabetes complications originating in Stock 4."),
    dict(name="PC complication rate\nper 1000 per year", units="1/Years", x=2720, y=1320, lside="bottom", sector=1,
         eqn="SAFEDIV(gross_new_complications_in_PC*months_per_year*1000,Appropriate_PC_Panel_Uncomplicated_T2DM)",
         doc="Annualized complication incidence per 1,000 patients in Stock 4 (1/Years)."),
    dict(name="PC complex\ncomanagement share", units="Dimensionless", x=3580, y=1020, lside="bottom", sector=1,
         eqn="MIN(0.72,0.18+0.32*PC_clinical_capability+0.25*Cross_Setting_Care_Integration)*PC_capacity_absorption_gate",
         doc="Fraction of newly complex PC patients safely co-managed in Stock 6."),
    dict(name="complex PC stabilization\nhazard", eqn="0.05/12", units="1/Months", x=3620, y=1340, lside="bottom", sector=1,
         doc="Monthly stabilization reference hazard for co-managed complex PC cases."),
    dict(name="complex PC referral\nhazard", eqn="0.06/12", units="1/Months", x=3840, y=1340, lside="bottom", sector=1,
         doc="Monthly specialist escalation reference hazard for unstable complex PC cases."),
    dict(name="specialist stepdown\nOPD hazard", eqn="0.022/12", units="1/Months", x=4740, y=1080, lside="bottom", sector=1,
         doc="Monthly rate at which clinically stabilized Stock 7 specialist patients step down into routine Hospital OPD (Stock 5)."),
    dict(name="base specialist counter\nref hazard", eqn="0.012/12", units="1/Months", x=4060, y=1340, lside="bottom", sector=1,
         doc="Baseline specialist-to-PC counter-referral hazard."),
    dict(name="VBP specialist counter\nref gain", eqn="0.095/12", units="1/Months", x=4260, y=1340, lside="bottom", sector=1,
         doc="Additional specialist-to-PC counter-referral hazard unlocked by Cross-Setting Integration."),
    dict(name="DKA hazard\nundiagnosed", eqn="0.00085/12", units="Visits/People/Months", x=4960, y=940, lside="top", sector=1,
         doc="Monthly DKA admission hazard among undiagnosed T2DM adults."),
    dict(name="DKA hazard\nuncontrolled PC", eqn="0.00055/12", units="Visits/People/Months", x=5180, y=940, lside="top", sector=1,
         doc="Monthly DKA admission hazard among uncontrolled Stock 4 PC T2DM adults."),
    dict(name="DKA hazard\nuncontrolled OPD", eqn="0.00068/12", units="Visits/People/Months", x=4960, y=1090, lside="top", sector=1,
         doc="Monthly DKA admission hazard among uncontrolled Stock 5 Habitual Bypassers."),
    dict(name="DKA hazard\ncomplex", eqn="0.00145/12", units="Visits/People/Months", x=5180, y=1090, lside="top", sector=1,
         doc="Monthly DKA admission hazard among uncontrolled medically complex T2DM adults (Stocks 6 & 7)."),
    dict(name="DKA deaths per\nadmission", eqn="0.04", units="People/Visits", x=4740, y=1340, lside="bottom", sector=1,
         doc="Inpatient DKA case-fatality ratio (~4% per DKA admission)."),
    dict(name="monthly DKA\nadmissions", units="Visits/Months", x=4980, y=1260, lside="bottom", sector=1,
         eqn="Undiagnosed_T2DM*DKA_hazard_undiagnosed+Appropriate_PC_Panel_Uncomplicated_T2DM*(1-Controlled_Glycemic_Share_in_PC)*DKA_hazard_uncontrolled_PC*(1-0.28*PC_DSMS_coverage-0.20*POCT_equipped_team_share)+Habitual_Bypassers_Uncomplicated_T2DM_in_Hospital_OPD*(1-Controlled_Glycemic_Share_in_Hospital_OPD)*DKA_hazard_uncontrolled_OPD*(1-0.20*VBP_P4P_quality_index)+(Complex_T2DM_Co_Managed_in_Primary_Care+Appropriate_Specialist_Care_Complex_T2DM_and_ESRD)*(1-0.5*(Controlled_Glycemic_Share_in_PC+Controlled_Glycemic_Share_in_Hospital_OPD))*DKA_hazard_complex*(1-0.32*Cross_Setting_Care_Integration-0.20*PC_DSMS_coverage)",
         doc="Preventable monthly Diabetic Ketoacidosis (DKA) hospitalisations across all T2DM stocks."),
    dict(name="acute adm hazard\nuncontrolled PC", eqn="0.016/12", units="Visits/People/Months", x=5400, y=940, lside="top", sector=1,
         doc="Monthly non-DKA avoidable acute admission hazard in uncontrolled Stock 4 PC T2DM."),
    dict(name="acute adm hazard\nuncontrolled OPD", eqn="0.020/12", units="Visits/People/Months", x=5400, y=1090, lside="top", sector=1,
         doc="Monthly non-DKA avoidable acute admission hazard in uncontrolled Stock 5 Habitual Bypassers."),
    dict(name="acute adm hazard\ncomplex PC", eqn="0.042/12", units="Visits/People/Months", x=5400, y=1240, lside="bottom", sector=1,
         doc="Monthly avoidable acute admission/readmission hazard in Stock 6 complex PC T2DM."),
    dict(name="acute adm hazard\nspecialist", eqn="0.080/12", units="Visits/People/Months", x=5400, y=1390, lside="bottom", sector=1,
         doc="Monthly avoidable acute admission & 30-day readmission hazard in Stock 7 specialist/ESRD care."),
    dict(name="other avoidable acute\nadmissions and readmissions", units="Visits/Months", x=5180, y=1420, lside="bottom", sector=1,
         eqn="Appropriate_PC_Panel_Uncomplicated_T2DM*(1-Controlled_Glycemic_Share_in_PC)*acute_adm_hazard_uncontrolled_PC*(1-0.25*PC_clinical_capability)+Habitual_Bypassers_Uncomplicated_T2DM_in_Hospital_OPD*(1-Controlled_Glycemic_Share_in_Hospital_OPD)*acute_adm_hazard_uncontrolled_OPD*(1-0.16*VBP_P4P_quality_index)+(Complex_T2DM_Co_Managed_in_Primary_Care*acute_adm_hazard_complex_PC+Appropriate_Specialist_Care_Complex_T2DM_and_ESRD*acute_adm_hazard_specialist)*(1-0.30*Cross_Setting_Care_Integration)",
         doc="Monthly avoidable acute diabetes admissions & 30-day readmissions."),
    dict(name="episode per\ncomplication case", eqn="1", units="Visits/People", x=4940, y=1440, lside="bottom", sector=1,
         doc="1 episode per newly incident chronic complication transition."),
    dict(name="monthly complication\nepisodes all settings", units="Visits/Months", x=4700, y=1460, lside="bottom", sector=1,
         eqn="(gross_new_complications_in_PC+developing_complications_among_bypassers+escalating_undiagnosed_to_specialist)*episode_per_complication_case+monthly_DKA_admissions",
         doc="Desirable Outcome #2 Headline Indicator: Total monthly new complication progressions and acute DKA episodes across all care settings."),

    # --- Sector 2 Converters (Policy #1: Modernize PC, x = 40..2520, y = 1600..2480) ---
    dict(name="policy 1 modernization\nswitch", eqn="0", units="Dimensionless", x=180, y=1720, lside="top", sector=2,
         doc="Policy #1 activation switch (0 = Off / BAU, 1 = Active: 5-yr clinic renovation + 2-yr POCT/Fundus/EMR + recurring IT & maintenance)."),
    dict(name="policy 1 annual\nbudget", eqn="2000000000", units="Baht/Years", x=400, y=1720, lside="top", sector=2,
         doc="Annual national investment ceiling for Policy #1 (baht/year)."),
    dict(name="recurring maintenance\nand IT enabled", eqn="1", units="Dimensionless", x=640, y=1720, lside="top", sector=2,
         doc="Slide 3 Vital Nuance Switch: 1 = fund recurring IT staff, device calibration & facility upkeep; 0 = CapEx-only edge case."),
    dict(name="baseline modernized\nteams", eqn="768", units="Teams", x=880, y=1720, lside="top", sector=2,
         doc="Initial modernized PC clinic hubs in 2026 (15% of 5,123 teams)."),
    dict(name="baseline POCT\nteams", eqn="512", units="Teams", x=1120, y=1720, lside="top", sector=2,
         doc="Initial POCT & digital-ready PC teams in 2026 (10% of 5,123 teams)."),
    dict(name="facility upkeep cost\nper team", eqn="5500", units="Baht/Teams/Months", x=1360, y=1720, lside="top", sector=2,
         doc="Monthly recurring building maintenance cost per modernized PC clinic hub."),
    dict(name="digital IT cost\nper team", eqn="6500", units="Baht/Teams/Months", x=1600, y=1720, lside="top", sector=2,
         doc="Monthly recurring network IT personnel, POCT calibration & staff digital upskilling cost per equipped team."),
    dict(name="facility renovation\nhorizon", eqn="60", units="Months", x=1840, y=1720, lside="top", sector=2,
         doc="Policy #1 target renovation completion horizon (5 years = 60 months)."),
    dict(name="facility renovation\nunit cost", eqn="1200000", units="Baht/Teams", x=390, y=1830, lside="top", sector=2,
         doc="Capital expenditure per renovated SHPH/PCU clinic hub (1.2M baht/team hub)."),
    dict(name="facility service\nlife", eqn="240", units="Months", x=1060, y=1830, lside="top", sector=2,
         doc="20-year (240-month) physical service life of renovated clinic infrastructure."),
    dict(name="digital rollout\nhorizon", eqn="24", units="Months", x=2100, y=1720, lside="top", sector=2,
         doc="Policy #1 target POCT & digital health procurement horizon (2 years = 24 months)."),
    dict(name="digital POCT\nunit cost", eqn="450000", units="Baht/Teams", x=1540, y=1830, lside="top", sector=2,
         doc="Procurement cost per team for POCT (HbA1c, uACR), networked fundus camera & shared EMR integration (450k baht/team)."),
    dict(name="digital service\nlife", eqn="60", units="Months", x=2200, y=1830, lside="top", sector=2,
         doc="5-year (60-month) service life of digital health & POCT equipment."),
    dict(name="reference baht\nflow", eqn="1", units="Baht/Months", x=2340, y=1720, lside="top", sector=2,
         doc="1 baht/month numerical floor preventing zero-division when maintenance demand is zero."),
    dict(name="policy 1 monthly\nenvelope", eqn="policy_1_modernization_switch*(policy_1_annual_budget/months_per_year)", units="Baht/Months", x=220, y=2200, lside="bottom", sector=2,
         doc="Available monthly public funding ceiling for Policy #1."),
    dict(name="required maintenance\nand IT spending", units="Baht/Months", x=520, y=2200, lside="bottom", sector=2,
         eqn="MAX(0,Modernized_PC_Facilities-baseline_modernized_teams)*facility_upkeep_cost_per_team+MAX(0,Digital_Health_and_POCT_Equipped_Teams-baseline_POCT_teams)*digital_IT_cost_per_team",
         doc="Recurring monthly budget needed for network IT staff, facility upkeep, POCT calibration & digital upskilling."),
    dict(name="paid maintenance\nand IT spending", units="Baht/Months", x=820, y=2200, lside="bottom", sector=2,
         eqn="MIN(policy_1_monthly_envelope*recurring_maintenance_and_IT_enabled,required_maintenance_and_IT_spending)",
         doc="Actual monthly spending on recurring facility maintenance and digital IT support."),
    dict(name="policy 1 maintenance\nadequacy", units="Dimensionless", x=1120, y=2200, lside="bottom", sector=2,
         eqn="MIN(1,SAFEDIV(paid_maintenance_and_IT_spending+reference_baht_flow,required_maintenance_and_IT_spending+reference_baht_flow))",
         doc="Adequacy of recurring upkeep and IT support [0..1]; prevents premature asset decay."),
    dict(name="required facility\ncapex monthly", units="Baht/Months", x=520, y=2390, lside="bottom", sector=2,
         eqn="SAFEDIV(MAX(0,Active_Multidisciplinary_PC_Teams-Modernized_PC_Facilities),facility_renovation_horizon)*facility_renovation_unit_cost",
         doc="Monthly CapEx required to modernize remaining PC clinic hubs within 5 years."),
    dict(name="required digital POCT\ncapex monthly", units="Baht/Months", x=1420, y=2390, lside="bottom", sector=2,
         eqn="SAFEDIV(MAX(0,Active_Multidisciplinary_PC_Teams-Digital_Health_and_POCT_Equipped_Teams),digital_rollout_horizon)*digital_POCT_unit_cost",
         doc="Monthly CapEx required to equip remaining PC teams with POCT, fundus cameras & shared EMR within 2 years."),
    dict(name="policy 1 capex\nfunding fraction", units="Dimensionless", x=980, y=2390, lside="bottom", sector=2,
         eqn="MIN(1,SAFEDIV(MAX(0,policy_1_monthly_envelope-paid_maintenance_and_IT_spending),required_facility_capex_monthly+required_digital_POCT_capex_monthly))",
         doc="Proportion of requested facility and digital CapEx affordable within Policy #1's remaining monthly envelope."),
    dict(name="policy 1 facility\ncapex spending", units="Baht/Months", x=220, y=2390, lside="bottom", sector=2,
         eqn="required_facility_capex_monthly*policy_1_capex_funding_fraction",
         doc="Actual monthly capital spending on SHPH & District Hospital PC clinic renovation."),
    dict(name="policy 1 digital POCT\ncapex spending", units="Baht/Months", x=1820, y=2390, lside="bottom", sector=2,
         eqn="required_digital_POCT_capex_monthly*policy_1_capex_funding_fraction",
         doc="Actual monthly procurement spending on POCT analyzers, fundus cameras, and interoperable EMR."),
    dict(name="modernized clinic\nshare", units="Dimensionless", x=1440, y=2200, lside="bottom", sector=2,
         eqn="MIN(1,MAX(0,SAFEDIV(Modernized_PC_Facilities,Active_Multidisciplinary_PC_Teams)))",
         doc="Share of active primary care teams operating in modernized, attractive first-contact facilities."),
    dict(name="POCT equipped\nteam share", units="Dimensionless", x=2120, y=2200, lside="bottom", sector=2,
         eqn="MIN(1,MAX(0,SAFEDIV(Digital_Health_and_POCT_Equipped_Teams,Active_Multidisciplinary_PC_Teams)))",
         doc="Share of active primary care teams equipped with POCT HbA1c/uACR, digital fundus cameras, and shared EMR."),

    # --- Sector 3 Converters (Policy #2: Multidisciplinary PC Workforce, x = 2580..5520, y = 1600..2480) ---
    dict(name="policy 2 workforce\nswitch", eqn="0", units="Dimensionless", x=2720, y=1720, lside="top", sector=3,
         doc="Policy #2 activation switch (0 = Off / BAU, 1 = Active: scale toward 6,700 multidisciplinary PC teams in 5 yrs + ring-fenced MOPH/PAO capitation)."),
    dict(name="policy 2 annual\nbudget", eqn="4000000000", units="Baht/Years", x=2960, y=1720, lside="top", sector=3,
         doc="Annual national investment ceiling for Policy #2 (baht/year)."),
    dict(name="baseline PC\nteams", eqn="5123", units="Teams", x=3200, y=1720, lside="top", sector=3,
         doc="Observed national multidisciplinary primary care team count in 2026 (5,123 teams)."),
    dict(name="BE 2562 target\nPC teams", eqn="6700", units="Teams", x=3440, y=1720, lside="top", sector=3,
         doc="Target of 6,700 multidisciplinary PC teams under Thailand's Primary Health System Act B.E. 2562."),
    dict(name="team attrition\nhazard", eqn="0.025/12", units="1/Months", x=3680, y=1720, lside="top", sector=3,
         doc="Baseline monthly PC team retirement/turnover hazard (2.5%/year)."),
    dict(name="team training\nduration", eqn="12", units="Months", x=3910, y=1830, lside="top", sector=3,
         doc="12-month multidisciplinary team onboarding and family-medicine preparation delay."),
    dict(name="workforce expansion\nadjust time", eqn="42", units="Months", x=4160, y=1720, lside="top", sector=3,
         doc="Stock-adjustment time constant scaling recruitment to reach 6,700 teams within 5 years."),
    dict(name="unfunded team\nrelease time", eqn="6", units="Months", x=4400, y=1720, lside="top", sector=3,
         doc="6-month release delay if recurring expansion salaries are defunded."),
    dict(name="new team monthly\nsalary cost", eqn="145000", units="Baht/Teams/Months", x=4660, y=1720, lside="top", sector=3,
         doc="Recurring pooled MOPH/PAO operational salary budget per additional multidisciplinary PC team."),
    dict(name="team onboarding\nunit cost", eqn="300000", units="Baht/Teams", x=4920, y=1720, lside="top", sector=3,
         doc="Recruitment and multidisciplinary onboarding cost per new PC team (300k baht/team)."),
    dict(name="ringfenced capitation\nper team", eqn="22000", units="Baht/Teams/Months", x=5180, y=1720, lside="top", sector=3,
         doc="Monthly ring-fenced ambulatory capitation & MOPH-PAO operational pooling allocation per PC team."),
    dict(name="base visits per\nteam monthly", eqn="150", units="Visits/Teams/Months", x=5400, y=1980, lside="bottom", sector=3,
         doc="Baseline T2DM unhurried (12-15 min) consultation capacity per team per month across SHPH + Hospital-PCU panels."),
    dict(name="statutory PC team\ntarget", eqn="baseline_PC_teams+policy_2_workforce_switch*(BE_2562_target_PC_teams-baseline_PC_teams)", units="Teams", x=2760, y=2200, lside="bottom", sector=3,
         doc="Active national PC team goal (6,700 when Policy #2 is on vs 5,123 in BAU)."),
    dict(name="policy 2 monthly\nenvelope", eqn="policy_2_workforce_switch*(policy_2_annual_budget/months_per_year)", units="Baht/Months", x=3080, y=2200, lside="bottom", sector=3,
         doc="Monthly incremental budget envelope for Policy #2."),
    dict(name="policy 2 team\nsalary spending", units="Baht/Months", x=3400, y=2200, lside="bottom", sector=3,
         eqn="MIN(policy_2_monthly_envelope,MAX(0,Active_Multidisciplinary_PC_Teams-baseline_PC_teams)*new_team_monthly_salary_cost)",
         doc="Recurring pooled MOPH/PAO personnel budget supporting deployed multidisciplinary teams above the 5,123 baseline."),
    dict(name="policy 2 recruitment\nspending", units="Baht/Months", x=3740, y=2200, lside="bottom", sector=3,
         eqn="MIN(MAX(0,policy_2_monthly_envelope-policy_2_team_salary_spending)*0.60,SAFEDIV(MAX(0,statutory_PC_team_target-Active_Multidisciplinary_PC_Teams-0.5*PC_Teams_in_Training_Pipeline),workforce_expansion_adjust_time)*team_onboarding_unit_cost)",
         doc="Monthly onboarding and training investment to scale toward 6,700 teams within 5 years."),
    dict(name="ringfenced capitation\nspending", units="Baht/Months", x=4080, y=2200, lside="bottom", sector=3,
         eqn="MIN(MAX(0,policy_2_monthly_envelope-policy_2_team_salary_spending-policy_2_recruitment_spending),Active_Multidisciplinary_PC_Teams*ringfenced_capitation_per_team)",
         doc="Ring-fenced primary ambulatory allocation protecting PC capitation from hospital inpatient deficits (Slide 4)."),
    dict(name="ringfenced capitation\nindex", units="Dimensionless", x=4420, y=2200, lside="bottom", sector=3,
         eqn="MIN(1,SAFEDIV(ringfenced_capitation_spending,Active_Multidisciplinary_PC_Teams*ringfenced_capitation_per_team))",
         doc="Degree of ring-fenced ambulatory capitation & MOPH-PAO operational pooling [0..1]."),
    dict(name="workforce expansion\nprogress", units="Dimensionless", x=4780, y=2200, lside="bottom", sector=3,
         eqn="MIN(1,MAX(0,SAFEDIV(Active_Multidisciplinary_PC_Teams-baseline_PC_teams,BE_2562_target_PC_teams-baseline_PC_teams)))",
         doc="Progress from 5,123 baseline PC teams toward the 6,700 statutory target [0..1]."),
    dict(name="PC routine and complex\nvisit demand", units="Visits/Months", x=3160, y=2390, lside="bottom", sector=3,
         eqn="Appropriate_PC_Panel_Uncomplicated_T2DM*routine_T2DM_visit_frequency+Complex_T2DM_Co_Managed_in_Primary_Care*complex_PC_visit_frequency",
         doc="Total monthly T2DM visits demanded in Designated Primary Care (Stock 4 + Stock 6)."),
    dict(name="standard PC visit\ncapacity", units="Visits/Months", x=3580, y=2390, lside="bottom", sector=3,
         eqn="Active_Multidisciplinary_PC_Teams*base_visits_per_team_monthly*(1+0.55*ringfenced_capitation_index+0.25*POCT_equipped_team_share)",
         doc="Monthly unhurried (12-15 min) T2DM visit capacity across active PC teams."),
    dict(name="PC workload\npressure", units="Dimensionless", x=4000, y=2390, lside="bottom", sector=3,
         eqn="SAFEDIV(PC_routine_and_complex_visit_demand,standard_PC_visit_capacity)",
         doc="Ratio of PC visit demand to standard unhurried visit capacity (>1 compresses consultations to 2-3 minutes and triggers burnout Loop R2)."),
    dict(name="PC encounter time\adequacy".replace('\a', '\na'), units="Dimensionless", x=4420, y=2390, lside="bottom", sector=3,
         eqn="SAFEDIV(1,1+0.90*MAX(0,PC_workload_pressure-0.75))",
         doc="Index of clinical consultation thoroughness [0..1]."),
    dict(name="PC capacity\nabsorption gate", units="Dimensionless", x=4860, y=2390, lside="bottom", sector=3,
         eqn="SAFEDIV(1,1+EXP(5.5*(PC_workload_pressure-1.08)))",
         doc="Smooth logistic capacity gate (Sterman Ch. 14): PC clinics absorb hospital counter-referrals smoothly when capacity permits."),

    # --- Sector 4 Converters (Policies #3 & #4, y = 2560..3620) ---
    dict(name="policy 3 prevention\nand CDE switch", eqn="0", units="Dimensionless", x=180, y=2700, lside="top", sector=4,
         doc="Policy #3 activation switch (0 = Off / BAU, 1 = Active: designated CDE teams + subsidized backfill + bundled DSMS & IFG prevention tariffs)."),
    dict(name="policy 3 annual\nbudget", eqn="2500000000", units="Baht/Years", x=410, y=2700, lside="top", sector=4,
         doc="Annual national investment ceiling for Policy #3 (baht/year)."),
    dict(name="subsidized backfill\nenabled", eqn="1", units="Dimensionless", x=640, y=2700, lside="top", sector=4,
         doc="Slide 5 Vital Nuance Switch: 1 = fund subsidized auxiliary/locum backfill to protect CDE counseling hours; 0 = unbacked task-shifting."),
    dict(name="baseline CDE\nFTE", eqn="512", units="FTE", x=870, y=2700, lside="top", sector=4,
         doc="Baseline educator FTE across PC clinics in 2026 (0.10 FTE/team)."),
    dict(name="CDE target\nper team", eqn="1", units="FTE/Teams", x=1100, y=2700, lside="top", sector=4,
         doc="Target of 1 prepared CDE lead FTE per multidisciplinary primary care team."),
    dict(name="CDE preparation\ntime", eqn="12", units="Months", x=1330, y=2700, lside="top", sector=4,
         doc="12-month CDE certification and preparation duration."),
    dict(name="CDE training cost\nper FTE", eqn="48000", units="Baht/FTE", x=350, y=2820, lside="top", sector=4,
         doc="Training and curriculum preparation cost per Certified Diabetes Educator."),
    dict(name="CDE role allowance\nmonthly", eqn="3000", units="Baht/FTE/Months", x=180, y=3180, lside="bottom", sector=4,
         doc="Monthly role retention allowance per designated CDE FTE."),
    dict(name="CDE attrition\nhazard", eqn="0.05/12", units="1/Months", x=410, y=3180, lside="bottom", sector=4,
         doc="Baseline monthly role exit hazard among designated CDE educators (5%/year)."),
    dict(name="backfill monthly cost\nper CDE", eqn="9000", units="Baht/FTE/Months", x=640, y=3180, lside="bottom", sector=4,
         doc="Monthly subsidized backfill staffing cost per active CDE (0.30 auxiliary/locum FTE x 30,000 baht/FTE-month)."),
    dict(name="baseline DPP reach\nper CDE", eqn="400", units="People/FTE", x=870, y=3180, lside="bottom", sector=4,
         doc="Baseline IFG group prevention reach per unprotected educator FTE."),
    dict(name="CDE DPP panel\ncapacity", eqn="650", units="People/FTE", x=1100, y=3180, lside="bottom", sector=4,
         doc="Group lifestyle prevention participant capacity per protected CDE FTE."),
    dict(name="DPP monthly tariff\nper person", eqn="38", units="Baht/People/Months", x=1330, y=3180, lside="bottom", sector=4,
         doc="Bundled group lifestyle prevention session tariff per participant-month."),
    dict(name="baseline DSMS reach\nper CDE", eqn="350", units="People/FTE", x=1560, y=3180, lside="bottom", sector=4,
         doc="Baseline DSMS reach per unprotected educator FTE."),
    dict(name="CDE DSMS panel\ncapacity", eqn="450", units="People/FTE", x=1790, y=3180, lside="bottom", sector=4,
         doc="Structured DSMS patient panel capacity per protected CDE FTE."),
    dict(name="DSMS monthly tariff\nper person", eqn="65", units="Baht/People/Months", x=2020, y=3180, lside="bottom", sector=4,
         doc="Bundled DSMS behavioral session & modest glycemic/screening P4P tariff per participant-month."),
    dict(name="policy 3 monthly\nenvelope", eqn="policy_3_prevention_and_CDE_switch*(policy_3_annual_budget/months_per_year)", units="Baht/Months", x=200, y=3370, lside="bottom", sector=4,
         doc="Available monthly public funding ceiling for Policy #3."),
    dict(name="policy 3 CDE allowance\nspending", units="Baht/Months", x=520, y=3370, lside="bottom", sector=4,
         eqn="MIN(policy_3_monthly_envelope*0.15,MAX(0,Prepared_CDE_Educators-baseline_CDE_FTE)*CDE_role_allowance_monthly)",
         doc="Monthly role retention allowances paid to designated Certified Diabetes Educators."),
    dict(name="CDE allowance\ncoverage", units="Dimensionless", x=840, y=3370, lside="bottom", sector=4,
         eqn="MIN(1,SAFEDIV(policy_3_CDE_allowance_spending+reference_baht_flow,MAX(0,Prepared_CDE_Educators-baseline_CDE_FTE)*CDE_role_allowance_monthly+reference_baht_flow))",
         doc="Coverage of designated CDE role allowances [0..1]."),
    dict(name="policy 3 CDE training\nspending", units="Baht/Months", x=260, y=3540, lside="bottom", sector=4,
         eqn="MIN(MAX(0,policy_3_monthly_envelope*0.25-policy_3_CDE_allowance_spending),SAFEDIV(MAX(0,(baseline_CDE_FTE+policy_3_prevention_and_CDE_switch*MAX(0,Active_Multidisciplinary_PC_Teams*CDE_target_per_team-baseline_CDE_FTE))-Prepared_CDE_Educators),CDE_preparation_time)*CDE_training_cost_per_FTE)",
         doc="Monthly spending on preparing 1 designated CDE lead per primary care team."),
    dict(name="policy 3 backfill\nspending", units="Baht/Months", x=620, y=3540, lside="bottom", sector=4,
         eqn="MIN(MAX(0,policy_3_monthly_envelope-policy_3_CDE_allowance_spending-policy_3_CDE_training_spending)*0.45*subsidized_backfill_enabled,MAX(0,Prepared_CDE_Educators-baseline_CDE_FTE)*backfill_monthly_cost_per_CDE)",
         doc="Monthly spending on subsidized backfill staff covering routine administrative & ward duties (Slide 5)."),
    dict(name="backfill protection\ncoverage", units="Dimensionless", x=980, y=3540, lside="bottom", sector=4,
         eqn="MIN(1,SAFEDIV(policy_3_backfill_spending,MAX(reference_baht_flow,MAX(0,Prepared_CDE_Educators-baseline_CDE_FTE)*backfill_monthly_cost_per_CDE)))",
         doc="Proportion of required CDE backfill staffing funded [0..1]."),
    dict(name="protected CDE\ncounseling FTE", units="FTE", x=1220, y=3370, lside="bottom", sector=4,
         eqn="Prepared_CDE_Educators*(0.25*PC_encounter_time_adequacy+(0.95-0.25*PC_encounter_time_adequacy)*backfill_protection_coverage)",
         doc="Effective protected educator FTE actually delivering lifestyle prevention & DSMS."),
    dict(name="bundled DSMS and\nDPP tariff pool", units="Baht/Months", x=1360, y=3540, lside="bottom", sector=4,
         eqn="MAX(0,policy_3_monthly_envelope-policy_3_CDE_allowance_spending-policy_3_CDE_training_spending-policy_3_backfill_spending)",
         doc="Remaining Policy #3 funds financing bundled DSMS & group DPP lifestyle sessions plus modest P4P."),
    dict(name="IFG prevention\ncoverage", units="Dimensionless", x=1620, y=3370, lside="bottom", sector=4,
         eqn="MIN(0.75,SAFEDIV(baseline_CDE_FTE*0.25*PC_encounter_time_adequacy*baseline_DPP_reach_per_CDE+MIN(protected_CDE_counseling_FTE*CDE_DPP_panel_capacity,(0.50*bundled_DSMS_and_DPP_tariff_pool)/DPP_monthly_tariff_per_person),Adults_With_Prediabetes_IFG))",
         doc="Share of IFG prediabetic adults reached by structured group lifestyle modification (Balancing Loop B1)."),
    dict(name="PC DSMS\ncoverage", units="Dimensionless", x=1960, y=3370, lside="bottom", sector=4,
         eqn="MIN(0.85,SAFEDIV(baseline_CDE_FTE*0.25*PC_encounter_time_adequacy*baseline_DSMS_reach_per_CDE+MIN(protected_CDE_counseling_FTE*CDE_DSMS_panel_capacity,(0.50*bundled_DSMS_and_DPP_tariff_pool)/DSMS_monthly_tariff_per_person),Appropriate_PC_Panel_Uncomplicated_T2DM+Complex_T2DM_Co_Managed_in_Primary_Care))",
         doc="Share of PC T2DM patients receiving structured Diabetes Self-Management Support (DSMS)."),

    # Policy #4 & Delay Time Constants in Sector 4
    dict(name="policy 4 VBP\nswitch", eqn="0", units="Dimensionless", x=2420, y=2700, lside="top", sector=4,
         doc="Policy #4 activation switch (0 = Off / Siloed Capitation & DRG, 1 = Active: Quality P4P across PC & Non-PC + Cross-Setting Bundled & Shared-Savings Pool)."),
    dict(name="policy 4 annual\nbudget", eqn="3000000000", units="Baht/Years", x=2680, y=2700, lside="top", sector=4,
         doc="Annual national investment ceiling for Policy #4 Value-Based Payment & Shared-Savings Pool (baht/year)."),
    dict(name="VBP benchmark per\npatient month", eqn="50", units="Baht/People/Months", x=2940, y=2700, lside="top", sector=4,
         doc="Full population-level VBP & shared-savings pool benchmark per diagnosed T2DM patient-month (50 baht/patient-month)."),
    dict(name="glycemic control\nresponse time", eqn="6", units="Months", x=1980, y=2700, lside="top", sector=4,
         doc="6-month clinical HbA1c equilibration time constant."),
    dict(name="trust building\ntime", eqn="12", units="Months", x=3460, y=2700, lside="top", sector=4,
         doc="12-month patient perception adjustment delay for building trust in primary care."),
    dict(name="trust erosion\ntime", eqn="8", units="Months", x=4060, y=2700, lside="top", sector=4,
         doc="8-month faster erosion time when clinic service quality deteriorates."),
    dict(name="integration building\ntime", eqn="15", units="Months", x=4500, y=2700, lside="top", sector=4,
         doc="15-month institutional learning & specialist trust-building time for cross-setting IPU care."),
    dict(name="integration erosion\ntime", eqn="24", units="Months", x=5110, y=2700, lside="top", sector=4,
         doc="24-month institutional memory decay time for cross-setting care integration."),
    dict(name="initial hospital\nweighted panel", eqn="1242465+2.2*838795", units="People", x=2360, y=3180, lside="bottom", sector=4,
         doc="Initial weighted hospital T2DM outpatient panel in 2026 used to benchmark hospital crowding."),
    dict(name="policy 4 monthly\ndisbursement", units="Baht/Months", x=2920, y=3200, lside="bottom", sector=4,
         eqn="MIN(policy_4_VBP_switch*(policy_4_annual_budget/months_per_year),(Appropriate_PC_Panel_Uncomplicated_T2DM+Habitual_Bypassers_Uncomplicated_T2DM_in_Hospital_OPD+Complex_T2DM_Co_Managed_in_Primary_Care+Appropriate_Specialist_Care_Complex_T2DM_and_ESRD)*VBP_benchmark_per_patient_month)",
         doc="Actual monthly VBP quality & shared-savings pool disbursement across PC and referral hospitals."),
    dict(name="VBP P4P quality\nindex", units="Dimensionless", x=2920, y=3460, lside="bottom", sector=4,
         eqn="MIN(1,SAFEDIV(policy_4_monthly_disbursement,(Appropriate_PC_Panel_Uncomplicated_T2DM+Habitual_Bypassers_Uncomplicated_T2DM_in_Hospital_OPD+Complex_T2DM_Co_Managed_in_Primary_Care+Appropriate_Specialist_Care_Complex_T2DM_and_ESRD)*VBP_benchmark_per_patient_month))",
         doc="Population-level VBP alignment intensity [0..1] across both Primary Care and Non-PC Hospital providers (Slide 6)."),
    dict(name="PC clinical\ncapability", units="Dimensionless", x=2360, y=3460, lside="bottom", sector=4,
         eqn="MIN(0.95,0.35+0.22*PC_encounter_time_adequacy+0.16*POCT_equipped_team_share+0.14*PC_DSMS_coverage+0.10*VBP_P4P_quality_index)",
         doc="Composite clinical capability of PC teams [0..1]."),
    dict(name="target PC\nglycemic control", units="Dimensionless", x=1680, y=2700, lside="top", sector=4,
         eqn="MIN(0.76,0.20+0.22*PC_encounter_time_adequacy+0.11*POCT_equipped_team_share+0.15*PC_DSMS_coverage+0.10*VBP_P4P_quality_index)",
         doc="Equilibrium HbA1c control share in Primary Care."),
    dict(name="hospital OPD\nadequacy", units="Dimensionless", x=2640, y=3360, lside="bottom", sector=4,
         eqn="SAFEDIV(1,1+0.40*MAX(0,SAFEDIV(Habitual_Bypassers_Uncomplicated_T2DM_in_Hospital_OPD+2.2*Appropriate_Specialist_Care_Complex_T2DM_and_ESRD,initial_hospital_weighted_panel)-1))",
         doc="Hospital outpatient service adequacy [0..1]; degrades when hospital clinics are flooded by Stock 5 Habitual Bypassers."),
    dict(name="target hospital\nglycemic control", units="Dimensionless", x=3260, y=3360, lside="bottom", sector=4,
         eqn="MIN(0.72,0.30+0.08*hospital_OPD_adequacy+0.14*VBP_P4P_quality_index+0.06*Cross_Setting_Care_Integration)",
         doc="Equilibrium HbA1c control share in Hospital OPD."),
    dict(name="target patient\ntrust", units="Dimensionless", x=3760, y=3360, lside="bottom", sector=4,
         eqn="MIN(0.92,0.22+0.18*modernized_clinic_share+0.16*POCT_equipped_team_share+0.22*PC_encounter_time_adequacy+0.16*Controlled_Glycemic_Share_in_PC)",
         doc="Target patient trust in Primary Care driven by modernized spaces, one-stop POCT, unhurried visits, and clinical outcomes."),
    dict(name="target cross setting\nintegration", units="Dimensionless", x=4800, y=3360, lside="bottom", sector=4,
         eqn="MIN(0.92,0.14+0.14*POCT_equipped_team_share+0.14*PC_encounter_time_adequacy+0.32*VBP_P4P_quality_index+0.20*VBP_P4P_quality_index*(0.5*POCT_equipped_team_share+0.5*workforce_expansion_progress))",
         doc="Target cross-setting IPU & counter-referral alignment."),

    # --- Sector 5 Unit Costs, Breakdowns & Policy Optimization Payoffs (y = 3700..4760) ---
    dict(name="annual discount\nrate", eqn="0.03", units="1/Years", x=3560, y=4260, lside="bottom", sector=5,
         doc="Real social discount rate of 3% per year per Thai HTA guidelines."),
    dict(name="discount\nfactor", eqn="EXP(-SAFEDIV(annual_discount_rate,months_per_year)*TIME)", units="Dimensionless", x=3840, y=4260, lside="bottom", sector=5,
         doc="Continuous monthly present-value discount factor."),
    dict(name="PC routine\nvisit cost", eqn="380", units="Baht/Visits", x=220, y=4260, lside="bottom", sector=5,
         doc="Unit resource & medicine cost per routine T2DM visit in Primary Care (380 baht/visit)."),
    dict(name="PC complex\nvisit cost", eqn="550", units="Baht/Visits", x=480, y=4260, lside="bottom", sector=5,
         doc="Unit resource & medicine cost per co-managed complex T2DM visit in Primary Care (550 baht/visit)."),
    dict(name="hospital bypass\nvisit cost", eqn="1150", units="Baht/Visits", x=1620, y=4260, lside="bottom", sector=5,
         doc="Unit cost per avoidable T2DM outpatient visit in Hospital OPD (1,150 baht/visit vs 380 baht in PC — saving 770 baht per avoided bypass visit!)."),
    dict(name="DKA admission\ncost", eqn="32000", units="Baht/Visits", x=1920, y=4260, lside="bottom", sector=5,
         doc="Inpatient hospitalisation cost per Diabetic Ketoacidosis (DKA) admission (32,000 baht/admission)."),
    dict(name="other acute\nadmission cost", eqn="20500", units="Baht/Visits", x=2220, y=4260, lside="bottom", sector=5,
         doc="Inpatient hospitalisation cost per non-DKA acute diabetes admission/readmission (20,500 baht/admission)."),
    dict(name="ESRD monthly\ndialysis cost", eqn="16500", units="Baht/People/Months", x=2540, y=4260, lside="bottom", sector=5,
         doc="Monthly public renal replacement therapy (CAPD/HD + EPO) cost per ESRD patient (16,500 baht/month)."),
    dict(name="specialist OPD\nmonthly cost", eqn="0.65*1650", units="Baht/People/Months", x=2860, y=4260, lside="bottom", sector=5,
         doc="Monthly specialist outpatient & complex pharmacotherapy cost per non-ESRD specialist patient."),
    dict(name="QALY rate per\nperson month", eqn="1/12", units="QALY/People/Months", x=4380, y=4260, lside="bottom", sector=5,
         doc="Conversion of 1 utility-weighted person-month into 1/12 QALY."),
    dict(name="Thai HTA WTP\nper QALY", eqn="160000", units="Baht/QALY", x=4700, y=4260, lside="bottom", sector=5,
         doc="Official Thailand Health Technology Assessment societal willingness-to-pay threshold (160,000 baht/QALY)."),
    dict(name="billion baht\nscale", eqn="1000000000", units="Baht", x=5020, y=4260, lside="bottom", sector=5,
         doc="1 billion baht reporting scale factor."),
    dict(name="ESRD patients in\nspecialist care", units="People", x=3200, y=4260, lside="bottom", sector=5,
         eqn="Appropriate_Specialist_Care_Complex_T2DM_and_ESRD*0.145*(1-0.30*(0.45*POCT_equipped_team_share+0.55*Cross_Setting_Care_Integration))",
         doc="Active end-stage renal disease (dialysis) subgroup within Stock 7."),
    dict(name="baseline PC service\ncost monthly", units="Baht/Months", x=320, y=4480, lside="bottom", sector=5,
         eqn="Appropriate_PC_Panel_Uncomplicated_T2DM*routine_T2DM_visit_frequency*PC_routine_visit_cost+Complex_T2DM_Co_Managed_in_Primary_Care*complex_PC_visit_frequency*PC_complex_visit_cost",
         doc="Monthly baseline Primary Care clinical service & essential medicine cost (Stock 4 + Stock 6)."),
    dict(name="policy 1 actual\nspending monthly", units="Baht/Months", x=680, y=4480, lside="bottom", sector=5,
         eqn="paid_maintenance_and_IT_spending+policy_1_facility_capex_spending+policy_1_digital_POCT_capex_spending",
         doc="Actual monthly Policy #1 expenditure."),
    dict(name="policy 2 actual\nspending monthly", units="Baht/Months", x=1020, y=4480, lside="bottom", sector=5,
         eqn="policy_2_team_salary_spending+policy_2_recruitment_spending+ringfenced_capitation_spending",
         doc="Actual monthly Policy #2 expenditure."),
    dict(name="policy 3 actual\nspending monthly", units="Baht/Months", x=1360, y=4480, lside="bottom", sector=5,
         eqn="policy_3_CDE_allowance_spending+policy_3_CDE_training_spending+policy_3_backfill_spending+MIN(bundled_DSMS_and_DPP_tariff_pool,protected_CDE_counseling_FTE*(CDE_DPP_panel_capacity*DPP_monthly_tariff_per_person*0.5+CDE_DSMS_panel_capacity*DSMS_monthly_tariff_per_person*0.5))",
         doc="Actual monthly Policy #3 expenditure."),
    dict(name="primary care specific\ninvestment monthly", units="Baht/Months", x=840, y=4680, lside="bottom", sector=5,
         eqn="policy_1_actual_spending_monthly+policy_2_actual_spending_monthly+policy_3_actual_spending_monthly+0.55*policy_4_monthly_disbursement",
         doc="Speaker Notes Breakdown: Incremental investments dedicated specifically to Primary Care infrastructure, workforce, CDEs, and PC quality incentives."),
    dict(name="cross setting system\nalignment spending monthly", units="Baht/Months", x=1360, y=4680, lside="bottom", sector=5,
         eqn="0.45*policy_4_monthly_disbursement",
         doc="Speaker Notes Breakdown: Health-system-wide cross-setting shared-savings & hospital VBP alignment expenditure."),
    dict(name="hospital bypass OPD\ncost monthly", units="Baht/Months", x=1740, y=4480, lside="bottom", sector=5,
         eqn="monthly_hospital_bypass_visits*hospital_bypass_visit_cost",
         doc="Monthly hospital outpatient expenditure spent directly on Bypasser visits (Habitual Stock 5 + Episodic Stock 4 subset)."),
    dict(name="hospital DKA and acute\nadmission cost monthly", units="Baht/Months", x=2180, y=4480, lside="bottom", sector=5,
         eqn="monthly_DKA_admissions*DKA_admission_cost+other_avoidable_acute_admissions_and_readmissions*other_acute_admission_cost",
         doc="Monthly inpatient expenditure for preventable DKA admissions and other acute diabetes admissions/readmissions."),
    dict(name="hospital specialist and\nESRD cost monthly", units="Baht/Months", x=2660, y=4480, lside="bottom", sector=5,
         eqn="ESRD_patients_in_specialist_care*ESRD_monthly_dialysis_cost+(Appropriate_Specialist_Care_Complex_T2DM_and_ESRD-ESRD_patients_in_specialist_care)*specialist_OPD_monthly_cost",
         doc="Monthly specialist outpatient and renal dialysis/ESRD expenditure (Stock 7)."),
    dict(name="primary care total\nexpenditure monthly", units="Baht/Months", x=1920, y=4680, lside="bottom", sector=5,
         eqn="baseline_PC_service_cost_monthly+primary_care_specific_investment_monthly",
         doc="Total monthly T2DM expenditure in Primary Care settings (baseline services + PC policy investments)."),
    dict(name="hospital total\nexpenditure monthly", units="Baht/Months", x=2420, y=4680, lside="bottom", sector=5,
         eqn="hospital_bypass_OPD_cost_monthly+hospital_DKA_and_acute_admission_cost_monthly+hospital_specialist_and_ESRD_cost_monthly+cross_setting_system_alignment_spending_monthly",
         doc="Total monthly T2DM expenditure in Hospital settings."),
    dict(name="total monthly\nT2DM expenditure", units="Baht/Months", x=2920, y=4680, lside="bottom", sector=5,
         eqn="primary_care_total_expenditure_monthly+hospital_total_expenditure_monthly",
         doc="Desirable Outcome #4 Headline Indicator: Total monthly T2DM healthcare expenditure across Primary Care and Hospital settings."),
    dict(name="monthly cohort\nQALYs", units="QALY/Months", x=4580, y=4480, lside="bottom", sector=5,
         eqn="(Normoglycemic_Adults_35_Plus*0.929+Adults_With_Prediabetes_IFG*0.905+(Undiagnosed_T2DM+Appropriate_PC_Panel_Uncomplicated_T2DM+Habitual_Bypassers_Uncomplicated_T2DM_in_Hospital_OPD)*0.852+Complex_T2DM_Co_Managed_in_Primary_Care*0.740+(Appropriate_Specialist_Care_Complex_T2DM_and_ESRD-ESRD_patients_in_specialist_care)*0.700+ESRD_patients_in_specialist_care*0.560)*QALY_rate_per_person_month",
         doc="Monthly quality-adjusted life years accrued across the Thai 35+ cohort."),
    dict(name="BAU reference PV\nexpenditure", eqn="1840957048354.24", units="Baht", x=3740, y=4680, lside="bottom", sector=5,
         doc="Exact 40-year discounted PV Total Health System Expenditure under Policy #0 (BAU; dynamically verified at build time)."),
    dict(name="BAU reference PV\nQALYs", eqn="882427342.83", units="QALY", x=4120, y=4680, lside="bottom", sector=5,
         doc="Exact 40-year discounted PV Cohort QALYs under Policy #0 (BAU; dynamically verified at build time)."),
    dict(name="net PV fiscal savings\nvs BAU billion baht", units="Dimensionless", x=4560, y=4680, lside="bottom", sector=5,
         eqn="SAFEDIV(BAU_reference_PV_expenditure-PV_Total_Health_System_Expenditure,billion_baht_scale)",
         doc="40-year discounted Net Fiscal Savings vs BAU (billion baht; positive = net health-system cost savings!)."),
    dict(name="net monetary benefit\nbillion baht", units="Dimensionless", x=5040, y=4680, lside="bottom", sector=5,
         eqn="SAFEDIV((PV_Cohort_QALYs-BAU_reference_PV_QALYs)*Thai_HTA_WTP_per_QALY+(BAU_reference_PV_expenditure-PV_Total_Health_System_Expenditure),billion_baht_scale)",
         doc="Policy Optimization Objective (Payoff): 40-year Net Monetary Benefit vs BAU in billion baht at 160,000 baht/QALY."),
    dict(name="excess expenditure from\nbypassing monthly", units="Baht/Months", x=5340, y=4260, lside="bottom", sector=5,
         eqn="monthly_hospital_bypass_visits*(hospital_bypass_visit_cost-PC_routine_visit_cost)",
         doc="Desirable Outcome #5 Headline Indicator to Minimize: Monthly avoidable excess expenditure caused by hospital OPD bypassing vs Primary Care (770 baht excess cost per bypass visit)."),
    dict(name="BAU reference PV\nexcess bypass cost", eqn="218000000000", units="Baht", x=5340, y=4480, lside="bottom", sector=5,
         doc="Exact 40-year discounted PV Excess Bypass Expenditure under Policy #0 (BAU; dynamically verified at build time)."),
    dict(name="PV bypass cost savings\nbillion baht", units="Dimensionless", x=5420, y=4680, lside="bottom", sector=5,
         eqn="SAFEDIV(BAU_reference_PV_excess_bypass_cost-PV_Excess_Bypass_Expenditure,billion_baht_scale)",
         doc="40-year discounted cumulative cost savings achieved specifically from reducing bypassing (billion baht)."),
]

# ==============================================================================
# 4. VERIFY CASING RULES, IDENTIFIERS & DIMENSIONAL CONSISTENCY
# ==============================================================================
ALLOWED_PROPER = {
    "T2DM", "IFG", "PC", "PCU", "SHPH", "OPD", "POCT", "EMR", "IT",
    "CDE", "DSMS", "DPP", "VBP", "P4P", "DKA", "ESRD", "FTE",
    "PV", "QALY", "QALYs", "BAU", "Thai", "HTA", "WTP", "BE"
}

for item_kind, coll in [("flow", FLOWS), ("aux", AUXS)]:
    for item in coll:
        words = item['name'].replace('\n', ' ').split()
        for w in words:
            if w in ALLOWED_PROPER or w.isdigit():
                continue
            if any(ch.isupper() for ch in w):
                raise ValueError(f"Casing rule violation on {item_kind} {item['name']!r}: word {w!r} must be lowercase!")

for s in STOCKS:
    first_ch = s['name'].strip()[0]
    if not first_ch.isupper():
        raise ValueError(f"Stock {s['name']!r} must start with Capital Letter!")

all_entities = {}
for s in STOCKS:
    all_entities[cid(s['name'])] = ('stock', s)
for f in FLOWS:
    all_entities[cid(f['name'])] = ('flow', f)
for a in AUXS:
    all_entities[cid(a['name'])] = ('aux', a)

# Check minimum spacing between any two primary elements!
coords_list = [(k, ed['x'], ed['y'], et) for k, (et, ed) in all_entities.items()]
for i in range(len(coords_list)):
    k1, x1, y1, t1 = coords_list[i]
    for j in range(i + 1, len(coords_list)):
        k2, x2, y2, t2 = coords_list[j]
        d = math.hypot(x1 - x2, y1 - y2)
        if d < 75:
            raise ValueError(f"Layout collision: {k1} ({x1},{y1}) too close ({d:.1f}px) to {k2} ({x2},{y2})!")

BUILTINS = {'TIME', 'DT', 'MIN', 'MAX', 'SAFEDIV', 'EXP', 'ABS', 'INT', 'SQRT', 'SMTH1', 'INIT', 'STEP', 'PULSE'}
tok_re = re.compile(r'[A-Za-z_][A-Za-z0-9_]*')

eqn_deps = {}
for k, (etype, edata) in all_entities.items():
    if etype == 'stock':
        eqn_deps[k] = []
        continue
    refs = []
    for m in tok_re.finditer(edata['eqn']):
        tok = m.group(0)
        if tok.upper() in BUILTINS:
            continue
        if tok not in all_entities:
            raise ValueError(f"Undefined identifier {tok!r} in equation of {k}: {edata['eqn']}")
        if tok != k and tok not in refs:
            refs.append(tok)
    eqn_deps[k] = refs

def parse_unit(ustr):
    u = Counter()
    if not ustr or ustr in ('Dimensionless', '1'):
        return u
    parts = ustr.split('/')
    num = parts[0].strip()
    if num and num != '1':
        for p in num.split('*'):
            p = p.strip()
            if p == 'Years': p = 'Months'
            if p and p != 'Dimensionless': u[p] += 1
    for den in parts[1:]:
        den = den.strip()
        if den == 'Years': den = 'Months'
        if den and den != 'Dimensionless': u[den] -= 1
    return Counter({k: v for k, v in u.items() if v != 0})

for s in STOCKS:
    su = parse_unit(s['units'])
    expected_fu = Counter(su); expected_fu['Months'] -= 1
    expected_fu = Counter({k: v for k, v in expected_fu.items() if v != 0})
    for fn in s['inflows'] + s['outflows']:
        if fn not in all_entities:
            raise ValueError(f"Stock {s['name']} references missing flow {fn}")
        fu = parse_unit(all_entities[fn][1]['units'])
        if fu != expected_fu:
            raise ValueError(f"Stock-flow unit mismatch on {s['name']} ({su}) vs flow {fn} ({fu}, expected {expected_fu})")

def write_stmx():
    uid_counter = [100]
    def next_uid():
        uid_counter[0] += 1
        return uid_counter[0]

    lines = []
    lines.append('<?xml version="1.0" encoding="utf-8"?>')
    lines.append('<xmile version="1.0" xmlns="http://docs.oasis-open.org/xmile/ns/XMILE/v1.0" xmlns:isee="http://iseesystems.com/XMILE">')
    lines.append('\t<header>')
    lines.append('\t\t<smile version="1.0" namespace="std, isee"/>')
    lines.append('\t\t<name>Adequate Primary Care Financing - V64 Sterman Simplified</name>')
    lines.append('\t\t<uuid>64b0c303-2026-4d8a-9f12-57e2a0000064</uuid>')
    lines.append('\t\t<vendor>isee systems, inc.</vendor>')
    lines.append('\t\t<product version="1.9.1" isee:build_number="1875" isee:saved_by_v1="true" lang="en">Stella Architect</product>')
    lines.append('\t</header>')
    lines.append('\t<sim_specs isee:simulation_delay="0.002" isee:restore_on_start="false" method="Euler" time_units="Months" isee:instantaneous_flows="false" isee:sim_duration="0.8">')
    lines.append('\t\t<start>0</start>')
    lines.append('\t\t<stop>480</stop>')
    lines.append('\t\t<dt reciprocal="true">4</dt>')
    lines.append('\t</sim_specs>')
    lines.append('\t<isee:prefs show_module_prefix="true" live_update_on_drag="true" show_restore_buttons="false" layer="model" interface_scale_ui="true" interface_max_page_width="10000" interface_max_page_height="10000" interface_min_page_width="0" interface_min_page_height="0" saved_runs="10" keep="false" rifp="true"/>')
    lines.append('\t<isee:multiplayer_settings include_chat="true" allow_observers="false" advance_time_increment="1" observer_start_page="home_page" enabled="false"/>')
    lines.append('\t<isee:time_formats default_format="Calendar years">')
    lines.append('\t\t<isee:time_format name="Builtin" type="adaptive"/>')
    lines.append('\t\t<isee:time_format name="Calendar years" type="grouped" start_offset="2026" start_offset_units="years">')
    lines.append('\t\t\t<isee:time_format_groupings>')
    lines.append('\t\t\t\t<isee:time_format_grouping unit="years" prefix=""/>')
    lines.append('\t\t\t</isee:time_format_groupings>')
    lines.append('\t\t</isee:time_format>')
    lines.append('\t</isee:time_formats>')
    lines.append('\t<default_format/>')

    lines.append('\t<isee:payoff_specs_list>')
    lines.append('\t\t<isee:payoff_specs name="Maximize_Net_Monetary_Benefit">')
    lines.append('\t\t\t<isee:payoff_element name="net_monetary_benefit_billion_baht" weight="1" type="terminal_value"/>')
    lines.append('\t\t</isee:payoff_specs>')
    lines.append('\t\t<isee:payoff_specs name="Maximize_Fiscal_Cost_Savings">')
    lines.append('\t\t\t<isee:payoff_element name="net_PV_fiscal_savings_vs_BAU_billion_baht" weight="1" type="terminal_value"/>')
    lines.append('\t\t</isee:payoff_specs>')
    lines.append('\t</isee:payoff_specs_list>')
    lines.append('\t<isee:optimizer_specs_list active_index="0">')
    lines.append('\t\t<isee:optimizer_specs name="Optimize_4_Policy_Portfolio_NMB" method="powell" additional_starts="2" report_interval="1" confidence_range="0" action="maximize">')
    lines.append('\t\t\t<isee:payoff name="Maximize_Net_Monetary_Benefit"/>')
    lines.append('\t\t\t<isee:parameter name="policy_1_annual_budget" min="500000000" max="6000000000"/>')
    lines.append('\t\t\t<isee:parameter name="policy_2_annual_budget" min="500000000" max="8000000000"/>')
    lines.append('\t\t\t<isee:parameter name="policy_3_annual_budget" min="500000000" max="6000000000"/>')
    lines.append('\t\t\t<isee:parameter name="policy_4_annual_budget" min="500000000" max="6000000000"/>')
    lines.append('\t\t</isee:optimizer_specs>')
    lines.append('\t</isee:optimizer_specs_list>')

    lines.append('\t<model_units>')
    units_defs = [
        ("People", None, ["person", "persons"]),
        ("Dimensionless", "1", ["dmnl", "unitless", "fraction"]),
        ("Months", None, ["mo", "month"]),
        ("Years", "12*Months", ["yr", "year"]),
        ("Visits", None, ["visit", "episodes"]),
        ("Teams", None, ["team"]),
        ("FTE", None, ["fte"]),
        ("Baht", None, ["THB"]),
        ("QALY", None, ["qalys"]),
    ]
    for uname, ueqn, aliases in units_defs:
        lines.append(f'\t\t<unit name="{uname}">')
        lines.append(f'\t\t\t<eqn>{ueqn}</eqn>' if ueqn else '\t\t\t<eqn/>')
        for al in aliases:
            lines.append(f'\t\t\t<alias>{al}</alias>')
        lines.append('\t\t</unit>')
    lines.append('\t</model_units>')

    lines.append('\t<model>')
    lines.append('\t\t<variables>')
    for s in STOCKS:
        nm_attr = escape(s['name']).replace('\n', '\\n')
        lines.append(f'\t\t\t<stock name="{nm_attr}">')
        lines.append(f'\t\t\t\t<doc>{escape(s["doc"])}</doc>')
        lines.append(f'\t\t\t\t<eqn>{escape(s["eqn"])}</eqn>')
        for inf in s['inflows']:
            lines.append(f'\t\t\t\t<inflow>{inf}</inflow>')
        for outf in s['outflows']:
            lines.append(f'\t\t\t\t<outflow>{outf}</outflow>')
        lines.append('\t\t\t\t<non_negative/>')
        lines.append(f'\t\t\t\t<units>{escape(s["units"])}</units>')
        lines.append('\t\t\t</stock>')

    for f in FLOWS:
        nm_attr = escape(f['name']).replace('\n', '\\n')
        lines.append(f'\t\t\t<flow name="{nm_attr}">')
        lines.append(f'\t\t\t\t<doc>{escape(f["doc"])}</doc>')
        lines.append(f'\t\t\t\t<eqn>{escape(f["eqn"])}</eqn>')
        lines.append('\t\t\t\t<non_negative/>')
        lines.append(f'\t\t\t\t<units>{escape(f["units"])}</units>')
        lines.append('\t\t\t</flow>')

    for a in AUXS:
        nm_attr = escape(a['name']).replace('\n', '\\n')
        lines.append(f'\t\t\t<aux name="{nm_attr}">')
        lines.append(f'\t\t\t\t<doc>{escape(a["doc"])}</doc>')
        lines.append(f'\t\t\t\t<eqn>{escape(a["eqn"])}</eqn>')
        if 'gf' in a:
            gf = a['gf']
            lines.append('\t\t\t\t<gf>')
            lines.append(f'\t\t\t\t\t<xscale min="{gf["xmin"]}" max="{gf["xmax"]}"/>')
            lines.append('\t\t\t\t\t<yscale min="500000" max="1100000"/>')
            lines.append(f'\t\t\t\t\t<xpts>{gf["xpts"]}</xpts>')
            lines.append(f'\t\t\t\t\t<ypts>{gf["ypts"]}</ypts>')
            lines.append('\t\t\t\t</gf>')
        lines.append(f'\t\t\t\t<units>{escape(a["units"])}</units>')
        lines.append('\t\t\t</aux>')

    SECTORS_META = [
        (1, "Sector 1: Thai Adult 35+ T2DM Tracer Population and Bypasser Anatomy", "#1D4ED8", 30, 30, 5540, 1520,
         "Conserved 7-stock epidemiological & care-setting chain (38.28M Thai adults aged 35+, NHES VII & DOPA). Explicitly separates Habitual Bypassers (Stock 5), Episodic Bypassers inside Designated PC (Stock 4 subset), and Clinically Appropriate Specialist Care (Stock 7)."),
        (2, "Sector 2: Policy 1 Primary Care Modernization and POCT Diagnostics", "#0057B8", 30, 1580, 2500, 940,
         "Policy #1 capital & operational stocks: 5-year clinic renovation (20-yr life) and 2-year POCT HbA1c/uACR, digital fundus camera & shared EMR rollout (5-yr life), protected by recurring maintenance & IT staff."),
        (3, "Sector 3: Policy 2 Multidisciplinary Primary Care Workforce", "#047857", 2560, 1580, 3010, 940,
         "Policy #2 workforce pipeline scaling from 5,123 to 6,700 multidisciplinary PC teams within 5 years (Primary Health System Act B.E. 2562) plus ring-fenced MOPH/PAO ambulatory capitation."),
        (4, "Sector 4: Policies 3 and 4 CDE Teams Glycemic Control Trust and VBP", "#6D28D9", 30, 2550, 5540, 1120,
         "Policy #3 dedicated CDE roles + subsidized backfill staffing + bundled DSMS/DPP tariffs, coupled with Policy #4 Cross-Setting Value-Based Payment (PC & Hospital P4P + Shared-Savings Pool)."),
        (5, "Sector 5: Desirable Outcomes Cost Breakdown and Policy Optimization", "#334155", 30, 3700, 5540, 1120,
         "40-year cumulative outcomes, PC vs Hospital expenditure breakdown, discounted Present Value accounts (3%/yr), and Net Monetary Benefit (160,000 baht/QALY) for Policy Optimization."),
    ]

    for s_id, s_title, _, _, _, _, _, s_doc in SECTORS_META:
        lines.append(f'\t\t\t<group locked="false" name="{escape(s_title)}">')
        lines.append(f'\t\t\t\t<doc>{escape(s_doc)}</doc>')
        for k, (_, edata) in all_entities.items():
            if edata['sector'] == s_id:
                lines.append(f'\t\t\t\t<entity name="{k}"/>')
        lines.append('\t\t\t</group>')
    lines.append('\t\t</variables>')

    # <views> — Styled directly after user's image.png!
    lines.append('\t\t<views>')
    lines.append('\t\t\t<style color="black" background="white" font_style="normal" font_weight="normal" text_decoration="none" text_align="center" vertical_text_align="center" font_color="black" font_family="Arial" font_size="10.5pt" padding="2" border_color="black" border_width="thin" border_style="none">')
    lines.append('\t\t\t\t<stock color="#1D4ED8" background="white" font_color="#1D4ED8" font_size="11pt" font_weight="bold" label_side="center"><shape type="rectangle" width="196" height="106"/></stock>')
    lines.append('\t\t\t\t<flow color="#1E40AF" background="white" font_color="#1E40AF" font_size="10.5pt" label_side="bottom"/>')
    lines.append('\t\t\t\t<aux color="#1E293B" background="white" font_color="#1E293B" font_size="10.5pt" label_side="top"><shape type="circle" radius="18"/></aux>')
    lines.append('\t\t\t\t<connector color="#94A3B8" isee:thickness="1.2"/>')
    lines.append('\t\t\t\t<alias font_style="italic" font_size="9pt" color="#64748B" font_color="#475569" background="white"><shape type="circle" radius="14"/></alias>')
    lines.append('\t\t\t</style>')

    lines.append('\t\t\t<view isee:show_pages="false" background="white" isee:name="System Dynamics Model" page_width="5620" page_height="4860" isee:scroll_x="0" isee:scroll_y="0" zoom="75" isee:popup_graphs_are_comparative="true" type="stock_flow">')
    lines.append('\t\t\t\t<style color="black" background="white" font_style="normal" font_weight="normal" text_decoration="none" text_align="center" vertical_text_align="center" font_color="black" font_family="Arial" font_size="10.5pt" padding="2" border_color="black" border_width="thin" border_style="none"/>')

    for s_id, s_title, s_col, gx, gy, gw, gh, _ in SECTORS_META:
        lines.append(f'\t\t\t\t<group locked="false" color="{s_col}" font_color="{s_col}" font_weight="bold" font_size="13pt" uid="{next_uid()}" x="{gx}" y="{gy}" width="{gw}" height="{gh}" name="{escape(s_title)}"/>')

    for s in STOCKS:
        nm_attr = escape(s['name']).replace('\n', '\\n')
        lines.append(f'\t\t\t\t<stock color="{s["color"]}" font_color="{s["color"]}" background="white" font_weight="bold" font_size="11pt" label_side="center" x="{s["x"]}" y="{s["y"]}" width="196" height="106" name="{nm_attr}"/>')

    for f in FLOWS:
        nm_attr = escape(f['name']).replace('\n', '\\n')
        fcol = "#DC2626" if ("bypass" in f['name'] or "retaining stabilized" in f['name']) else ("#047857" if "counter referring" in f['name'] else "#1E40AF")
        ls = f.get('lside', 'bottom')
        lines.append(f'\t\t\t\t<flow color="{fcol}" font_color="{fcol}" font_size="10.5pt" label_side="{ls}" x="{f["x"]}" y="{f["y"]}" name="{nm_attr}">')
        lines.append('\t\t\t\t\t<pts>')
        for px, py in f['pts']:
            lines.append(f'\t\t\t\t\t\t<pt x="{px}" y="{py}"/>')
        lines.append('\t\t\t\t\t</pts>')
        lines.append('\t\t\t\t</flow>')

    for a in AUXS:
        nm_attr = escape(a['name']).replace('\n', '\\n')
        acol = "#EA580C" if ("bypasser" in a['name'] or "bypass" in a['name']) else ("#0F766E" if 'gf' in a else "#1E293B")
        ls = a.get('lside', 'top')
        lines.append(f'\t\t\t\t<aux color="{acol}" font_color="{acol}" background="white" font_size="10.5pt" label_side="{ls}" x="{a["x"]}" y="{a["y"]}" name="{nm_attr}"/>')

    # Smart Connectors & Breathable Non-Overlapping Aliases (modeled on image.png!)
    alias_elements = []
    connector_elements = []
    for target_k, src_list in eqn_deps.items():
        ttype, tdata = all_entities[target_k]
        tx, ty = tdata['x'], tdata['y']
        tls = tdata.get('lside', 'bottom')

        # Separate direct same-sector close links vs clean ghost (<alias>) links
        remote_srcs = []
        for src_k in src_list:
            stype, sdata = all_entities[src_k]
            sx, sy = sdata['x'], sdata['y']
            dist = math.hypot(tx - sx, ty - sy)
            same_sector = (tdata['sector'] == sdata['sector'])
            if same_sector and dist <= 720:
                # Graceful outward arc matching image.png!
                base_ang = math.degrees(math.atan2(-(ty - sy), tx - sx))
                curve_offset = -32.0 if sx >= tx else 32.0
                ang = (base_ang + curve_offset) % 360.0
                cuid = next_uid()
                connector_elements.append(
                    f'\t\t\t\t<connector uid="{cuid}" color="#94A3B8" angle="{ang:.1f}">\n'
                    f'\t\t\t\t\t<from>{src_k}</from>\n'
                    f'\t\t\t\t\t<to>{target_k}</to>\n'
                    f'\t\t\t\t</connector>'
                )
            else:
                remote_srcs.append((src_k, stype, sdata))

        # Place remote aliases cleanly in the opposite hemisphere from the target's own text label!
        # If target's label is on "bottom" -> place aliases in an open fan ABOVE target (label_side="top")!
        # If target's label is on "top"    -> place aliases in an open fan BELOW target (label_side="bottom")!
        n_rem = len(remote_srcs)
        for r_idx, (src_k, stype, sdata) in enumerate(remote_srcs):
            auid = next_uid()
            cuid = next_uid()
            tier = r_idx // 5
            idx_in_tier = r_idx % 5
            cnt_in_tier = min(5, n_rem - tier * 5)
            spread = 34.0  # degrees between aliases -> ~72px arc spacing at radius 122px!
            offset_deg = (idx_in_tier - (cnt_in_tier - 1) / 2.0) * spread
            rad = 118 + tier * 68

            if tls == 'top':
                # Target label is ABOVE -> put aliases BELOW target with label_side="bottom"
                center_deg = 270.0
                a_lside = "bottom"
            elif tls == 'left':
                center_deg = 0.0
                a_lside = "right"
            elif tls == 'right':
                center_deg = 180.0
                a_lside = "left"
            else:
                # Target label is BELOW -> put aliases ABOVE target with label_side="top" (just like image.png!)
                center_deg = 90.0
                a_lside = "top"

            theta = math.radians(center_deg + offset_deg)
            ax = max(75.0, min(5520.0, round(tx + rad * math.cos(theta), 1)))
            ay = max(75.0, min(4790.0, round(ty - rad * math.sin(theta), 1)))
            base_ang = math.degrees(math.atan2(-(ty - ay), tx - ax))
            ang = (base_ang + (24.0 if offset_deg <= 0 else -24.0)) % 360.0

            if stype == 'stock':
                alias_elements.append(
                    f'\t\t\t\t<alias color="#64748B" font_color="#475569" background="white" font_style="italic" font_size="8.5pt" label_side="{a_lside}" uid="{auid}" x="{ax-22:.1f}" y="{ay-14:.1f}" width="44" height="28">\n'
                    f'\t\t\t\t\t<shape type="rectangle" width="44" height="28"/>\n'
                    f'\t\t\t\t\t<of>{src_k}</of>\n'
                    f'\t\t\t\t</alias>'
                )
            else:
                alias_elements.append(
                    f'\t\t\t\t<alias color="#64748B" font_color="#475569" background="white" font_style="italic" font_size="8.5pt" label_side="{a_lside}" uid="{auid}" x="{ax:.1f}" y="{ay:.1f}">\n'
                    f'\t\t\t\t\t<shape type="circle" radius="14"/>\n'
                    f'\t\t\t\t\t<of>{src_k}</of>\n'
                    f'\t\t\t\t</alias>'
                )
            connector_elements.append(
                f'\t\t\t\t<connector uid="{cuid}" color="#94A3B8" angle="{ang:.1f}">\n'
                f'\t\t\t\t\t<from><alias uid="{auid}"/></from>\n'
                f'\t\t\t\t\t<to>{target_k}</to>\n'
                f'\t\t\t\t</connector>'
            )

    for al_xml in alias_elements:
        lines.append(al_xml)
    for cn_xml in connector_elements:
        lines.append(cn_xml)

    # Clean, unobstructed Sector & Bypasser Callout Banners positioned in dedicated open margins!
    diagram_callouts = [
        (4230, 88, 460, 42, "#DC2626", "#FEF2F2", "BYPASSER GROUP A (STOCK 5): Habitual Hospital-OPD Bypassers"),
        (4860, 175, 480, 42, "#EA580C", "#FFF7ED", "BYPASSER GROUP B (Subset of Stock 4): Episodic Walk-in Bypassers"),
        (3090, 88, 450, 42, "#047857", "#ECFDF5", "STOCK 4: Appropriate Primary Care Panel (SHPH + PCU)"),
        (4220, 1455, 480, 40, "#7F1D1D", "#F8FAFC", "STOCK 7: Clinically Necessary Specialist & ESRD (NOT Bypassers)"),
        (3720, 470, 340, 30, "#DC2626", "#F8FAFC", "R1: Bypassing & Hospital Crowding Trap"),
        (4780, 1840, 340, 30, "#B45309", "#F8FAFC", "R2: PC Workload & Burnout Loop"),
        (3590, 2810, 340, 30, "#7C3AED", "#F8FAFC", "R3: Trust & First-Contact Decentralization"),
        (1690, 465, 340, 30, "#047857", "#F8FAFC", "B1: Targeted IFG Prevention & Screening"),
        (3740, 1840, 350, 30, "#059669", "#F8FAFC", "B2: 6,700-Team Workforce Stock Adjustment"),
        (4630, 2810, 350, 30, "#6D28D9", "#F8FAFC", "B3: Cross-Setting VBP & Counter-Referral"),
    ]
    for lx, ly, lw, lh, lcol, lbg, ltxt in diagram_callouts:
        lines.append(f'\t\t\t\t<text_box font_weight="bold" font_size="10.5pt" font_color="{lcol}" background="{lbg}" border_color="{lcol}" border_width="thin" border_style="solid" uid="{next_uid()}" x="{lx}" y="{ly}" width="{lw}" height="{lh}">{escape(ltxt)}</text_box>')

    lines.append('\t\t\t</view>')

    # Exact Stella 1.9.1 Interface <style> + <isee:templates> + <isee:stories/>
    full_if_style = (
        '\t\t\t\t<style>\n'
        '\t\t\t\t\t<text_box font_size="14pt"/>\n'
        '\t\t\t\t\t<isee:loop_indicator font_size="14pt"/>\n'
        '\t\t\t\t\t<numeric_display font_size="14pt"/>\n'
        '\t\t\t\t\t<graph font_size="12pt"/>\n'
        '\t\t\t\t\t<table font_size="14pt" interval="1" report_balances="beginning" report_flows="instantaneous"/>\n'
        '\t\t\t\t\t<button font_size="13pt"/>\n'
        '\t\t\t\t\t<isee:annotation font_size="14pt"/>\n'
        '\t\t\t\t\t<slider font_size="12pt"/>\n'
        '\t\t\t\t\t<isee:sim_speed_slider font_size="14pt"/>\n'
        '\t\t\t\t\t<isee:time_slider font_size="14pt"/>\n'
        '\t\t\t\t\t<isee:pie_input font_size="14pt"/>\n'
        '\t\t\t\t\t<knob font_size="14pt"/>\n'
        '\t\t\t\t\t<numeric_input font_size="14pt"/>\n'
        '\t\t\t\t\t<switch font_size="14pt"/>\n'
        '\t\t\t\t\t<options font_size="14pt"/>\n'
        '\t\t\t\t\t<graphical_input font_size="14pt"/>\n'
        '\t\t\t\t\t<group_input font_size="14pt" header_font_size="14pt"/>\n'
        '\t\t\t\t\t<lamp font_size="14pt"/>\n'
        '\t\t\t\t\t<gauge font_size="14pt"/>\n'
        '\t\t\t\t\t<isee:spatial_map font_size="14pt"/>\n'
        '\t\t\t\t\t<isee:animation_object font_size="14pt"/>\n'
        '\t\t\t\t\t<isee:navigation_widget font_size="14pt"/>\n'
        '\t\t\t\t\t<isee:shape font_size="14pt"/>\n'
        '\t\t\t\t\t<isee:selector font_size="14pt"/>\n'
        '\t\t\t\t\t<isee:iframe font_size="14pt"/>\n'
        '\t\t\t\t\t<isee:financial_table font_size="14pt"/>\n'
        '\t\t\t\t</style>'
    )

    def preset_button(label, x, y, w, h, bg, fg, p1s, p1b, p2s, p2b, p3s, p3b, p4s, p4b):
        b_uid = next_uid()
        return (
            f'\t\t\t\t<button background="{bg}" font_color="{fg}" transparent="false" font_weight="bold" font_size="11pt" label="{escape(label)}" uid="{b_uid}" x="{x}" y="{y}" width="{w}" height="{h}">\n'
            f'\t\t\t\t\t<actions>\n'
            f'\t\t\t\t\t\t<action isee:reset_after="never" isee:reset_value="{p1s}" isee:controller_value="{p1s}" isee:entity="policy_1_modernization_switch">control_entity</action>\n'
            f'\t\t\t\t\t\t<action isee:reset_after="never" isee:reset_value="{p1b}" isee:controller_value="{p1b}" isee:entity="policy_1_annual_budget">control_entity</action>\n'
            f'\t\t\t\t\t\t<action isee:reset_after="never" isee:reset_value="{p2s}" isee:controller_value="{p2s}" isee:entity="policy_2_workforce_switch">control_entity</action>\n'
            f'\t\t\t\t\t\t<action isee:reset_after="never" isee:reset_value="{p2b}" isee:controller_value="{p2b}" isee:entity="policy_2_annual_budget">control_entity</action>\n'
            f'\t\t\t\t\t\t<action isee:reset_after="never" isee:reset_value="{p3s}" isee:controller_value="{p3s}" isee:entity="policy_3_prevention_and_CDE_switch">control_entity</action>\n'
            f'\t\t\t\t\t\t<action isee:reset_after="never" isee:reset_value="{p3b}" isee:controller_value="{p3b}" isee:entity="policy_3_annual_budget">control_entity</action>\n'
            f'\t\t\t\t\t\t<action isee:reset_after="never" isee:reset_value="{p4s}" isee:controller_value="{p4s}" isee:entity="policy_4_VBP_switch">control_entity</action>\n'
            f'\t\t\t\t\t\t<action isee:reset_after="never" isee:reset_value="{p4b}" isee:controller_value="{p4b}" isee:entity="policy_4_annual_budget">control_entity</action>\n'
            f'\t\t\t\t\t</actions>\n'
            f'\t\t\t\t</button>'
        )

    def make_graph(w, h, title, ytitle, entities_and_colors, comparative=True):
        comp_str = "true" if comparative else "false"
        g = [
            f'\t\t\t\t\t<graph font_family="Arial" font_size="12pt" legend_position="bottom" axis_title_font_size="10pt" axis_label_font_size="10pt" width="{w}" height="{h}" comparative="{comp_str}" type="time_series" isee:points_only="false" show_grid="true" include_units_in_legend="false" plot_numbers="false" isee:label_pie_slices="false" num_x_grid_lines="0" num_y_grid_lines="3" num_x_labels="5" num_y_labels="4" title="{escape(title)}" isee:fill_intensity="0.1" to="480" from="0" x_axis_title="Calendar year" left_axis_title="{escape(ytitle)}" left_axis_multi_scale="false" left_axis_auto_scale="true" right_axis_multi_scale="false" right_axis_auto_scale="true" isee:page_title="{escape(title)}">'
        ]
        for idx, (ent, col) in enumerate(entities_and_colors):
            if ent not in all_entities:
                raise ValueError(f"Graph {title!r} references missing entity {ent!r}")
            g.append(f'\t\t\t\t\t\t<plot color="{col}" isee:keep_zero_visible="true" pen_width="2" index="{idx}" show_y_axis="true"><entity name="{ent}"/></plot>')
        g.append('\t\t\t\t\t</graph>')
        return '\n'.join(g)

    def nav_button(label, x, y, w, h, bg, fg, page_idx):
        steps = ''.join('<action target="next_page">navigate</action>' for _ in range(page_idx))
        return f'\t\t\t\t<button background="{bg}" font_color="{fg}" transparent="false" font_weight="bold" font_size="11pt" label="{escape(label)}" uid="{next_uid()}" x="{x}" y="{y}" width="{w}" height="{h}"><actions><action target="home_page">navigate</action>{steps}</actions></button>'

    # ---------------- PAGE 1: SIMULATION & POLICY OPTIMIZATION ----------------
    lines.append('\t\t\t<view isee:name="Simulation and Policy Optimization" background="white" page_width="1600" page_height="900" zoom="80" home_view="true" type="interface">')
    lines.append(full_if_style)
    lines.append(f'\t\t\t\t<text_box font_weight="bold" font_size="20pt" font_color="#0F172A" appearance="transparent" uid="{next_uid()}" x="20" y="10" width="750" height="34">Adequate Primary Care Financing | Simulation &amp; Optimization</text_box>')
    lines.append(f'\t\t\t\t<text_box font_size="10.5pt" font_color="#475569" appearance="transparent" uid="{next_uid()}" x="20" y="42" width="750" height="22">Tracer Panel: Thai Adults 35+ Living with T2DM | Sterman (2000) Parsimonious Endogenous SD Model</text_box>')

    lines.append(f'\t\t\t\t<button background="#0F172A" font_color="white" transparent="false" font_weight="bold" font_size="14pt" label="Run" uid="{next_uid()}" x="780" y="14" width="100" height="40"><actions><action>stop_stella_live</action><action>start</action></actions></button>')
    lines.append(f'\t\t\t\t<button background="#E2E8F0" font_color="#1E293B" transparent="false" font_size="11pt" label="Clear runs" uid="{next_uid()}" x="888" y="14" width="110" height="40"><actions><action>stop_stella_live</action><action>restore_all_outputs</action></actions></button>')
    lines.append(preset_button("Policy #0: BAU", 1006, 14, 130, 40, "#F1F5F9", "#334155", 0, 2000000000, 0, 4000000000, 0, 2500000000, 0, 3000000000))
    lines.append(preset_button("Fiscal-Saving Opt (9B/yr)", 1144, 14, 210, 40, "#DCFCE7", "#065F46", 1, 1600000000, 1, 4400000000, 1, 800000000, 1, 2200000000))
    lines.append(preset_button("Max Health & NMB Opt (12B/yr)", 1362, 14, 222, 40, "#DBEAFE", "#1E40AF", 1, 1400000000, 1, 4000000000, 1, 3600000000, 1, 3000000000))

    pol_cards = [
        ("#DBEAFE", "#0057B8", 74,
         "Policy #1: New investment to modernize primary care",
         "• Renovate SHPH & District Hospital PC clinics in 5 yrs + recurring upkeep\n• Equip POCT (HbA1c, uACR), fundus cameras & shared EMR in 2 yrs + IT staff",
         "policy_1_modernization_switch", "policy_1_annual_budget", 2000000000, 8000000000),
        ("#DCFCE7", "#047857", 252,
         "Policy #2: New investment on primary care workforce",
         "• Scale toward 6,700 multidisciplinary PC teams within 5 yrs (B.E. 2562 Act)\n• Ring-fenced capitation & MOPH-PAO pooling (relieves 2-3 min rushed visits)",
         "policy_2_workforce_switch", "policy_2_annual_budget", 4000000000, 10000000000),
        ("#FEF3C7", "#B45309", 430,
         "Policy #3: Disease prevention, promotion & CDE teams",
         "• Prepare designated CDE leads + subsidized backfill to protect counseling time\n• Bundled tariffs & P4P for structured DSMS & high-risk IFG lifestyle prevention",
         "policy_3_prevention_and_CDE_switch", "policy_3_annual_budget", 2500000000, 8000000000),
        ("#F3E8FF", "#6D28D9", 608,
         "Policy #4: Value-based payment across PC & Hospital",
         "• Population quality P4P across PC & Non-PC providers (HbA1c, uACR/eye, BP)\n• Cross-setting bundled & shared-savings pool (counter-referral, DKA & ESRD)",
         "policy_4_VBP_switch", "policy_4_annual_budget", 3000000000, 8000000000),
    ]

    for bg, fg, cy, ptitle, pbullets, sw_ent, sl_ent, def_val, max_val in pol_cards:
        lines.append(f'\t\t\t\t<text_box background="{bg}" font_color="{fg}" font_weight="bold" font_size="12pt" text_align="left" vertical_text_align="top" padding="6" uid="{next_uid()}" x="20" y="{cy}" width="555" height="30">{escape(ptitle)}</text_box>')
        lines.append(f'\t\t\t\t<text_box background="{bg}" font_color="#1E293B" font_size="10pt" text_align="left" vertical_text_align="top" padding="6" uid="{next_uid()}" x="20" y="{cy+30}" width="555" height="46">{escape(pbullets)}</text_box>')
        lines.append(f'\t\t\t\t<switch color="{fg}" background="{bg}" font_color="{fg}" font_size="12pt" label_side="bottom" wrap_title="true" isee:appearance="switch" isee:on_color="{fg}" uid="{next_uid()}" x="32" y="{cy+92}" width="72" height="30" show_name="false"><entity name="{sw_ent}"/><reset_to after="never">0</reset_to></switch>')
        lines.append(f'\t\t\t\t<slider color="{fg}" background="{bg}" font_color="{fg}" font_size="10pt" label_side="top" uid="{next_uid()}" x="125" y="{cy+82}" width="440" height="52" increment="100000000" min="0" max="{max_val}" title="Annual national budget ceiling (baht/year)" isee:navigate_to="false" show_name="false"><entity name="{sl_ent}"/><reset_to after="never">{def_val}</reset_to></slider>')

    # Right 2x2 Grid: 4 Desirable Outcomes
    lines.append(f'\t\t\t\t<stacked_container uid="{next_uid()}" x="595" y="74" width="485" height="335" isee:appearance="dropdown">')
    lines.append(make_graph(485, 335, "1. T2DM Onset Rate (per 1,000 adults 35+/yr)", "Cases / 1,000 / yr", [("annual_T2DM_onset_rate_per_1000_at_risk", "#1D4ED8")]))
    lines.append(make_graph(485, 335, "1b. Monthly New T2DM Onset (People/month)", "People / month", [("monthly_new_T2DM_onset", "#1D4ED8")]))
    lines.append(make_graph(485, 335, "1c. Cumulative New T2DM Onset (People)", "People", [("Cumulative_New_T2DM_Onset", "#1D4ED8")]))
    lines.append('\t\t\t\t</stacked_container>')

    lines.append(f'\t\t\t\t<stacked_container uid="{next_uid()}" x="1098" y="74" width="485" height="335" isee:appearance="dropdown">')
    lines.append(make_graph(485, 335, "2. Preventable DKA Admissions (per month)", "Admissions / month", [("monthly_DKA_admissions", "#B91C1C")]))
    lines.append(make_graph(485, 335, "2b. All T2DM Complication Episodes (per month)", "Episodes / month", [("monthly_complication_episodes_all_settings", "#DC2626")]))
    lines.append(make_graph(485, 335, "2c. PC Complication Rate (per 1,000 PC adults/yr)", "Episodes / 1,000 / yr", [("PC_complication_rate_per_1000_per_year", "#047857")]))
    lines.append(make_graph(485, 335, "2d. Controlled HbA1c Share in PC (0-1)", "Controlled Share", [("Controlled_Glycemic_Share_in_PC", "#047857")]))
    lines.append('\t\t\t\t</stacked_container>')

    lines.append(f'\t\t\t\t<stacked_container uid="{next_uid()}" x="595" y="424" width="485" height="335" isee:appearance="dropdown">')
    lines.append(make_graph(485, 335, "3. Total Active Bypassers: Stock 5 + Stock 4 Subset", "Bypasser People", [("total_active_bypasser_patients", "#DC2626")]))
    lines.append(make_graph(485, 335, "3b. Habitual Bypassers [Stock 5] (People)", "People", [("Habitual_Bypassers_Uncomplicated_T2DM_in_Hospital_OPD", "#DC2626")]))
    lines.append(make_graph(485, 335, "3c. Hospital Bypass Visits (Visits/month)", "Visits / month", [("monthly_hospital_bypass_visits", "#D97706")]))
    lines.append(make_graph(485, 335, "3d. Appropriate PC [Stock 4] vs Habitual Bypass [Stock 5]", "People", [("Appropriate_PC_Panel_Uncomplicated_T2DM", "#047857"), ("Habitual_Bypassers_Uncomplicated_T2DM_in_Hospital_OPD", "#DC2626")], comparative=False))
    lines.append('\t\t\t\t</stacked_container>')

    lines.append(f'\t\t\t\t<stacked_container uid="{next_uid()}" x="1098" y="424" width="485" height="335" isee:appearance="dropdown">')
    lines.append(make_graph(485, 335, "4. Total T2DM Expenditure: PC + Hospital (baht/mo)", "Baht / month", [("total_monthly_T2DM_expenditure", "#0F172A")]))
    lines.append(make_graph(485, 335, "4b. Hospital vs Primary Care Spending (Latest Run)", "Baht / month", [("hospital_total_expenditure_monthly", "#DC2626"), ("primary_care_total_expenditure_monthly", "#0057B8")], comparative=False))
    lines.append(make_graph(485, 335, "4c. 40-Yr Discounted PV Expenditure (Baht)", "PV Baht", [("PV_Total_Health_System_Expenditure", "#0F172A")]))
    lines.append(make_graph(485, 335, "4d. Net Monetary Benefit vs BAU (Billion Baht)", "Billion Baht", [("net_monetary_benefit_billion_baht", "#047857")]))
    lines.append('\t\t\t\t</stacked_container>')

    kpis = [
        (595, "40-Yr Net Fiscal PV Savings (B Baht)", "net_PV_fiscal_savings_vs_BAU_billion_baht", "#047857"),
        (845, "40-Yr Net Monetary Benefit (B Baht)", "net_monetary_benefit_billion_baht", "#0057B8"),
        (1095, "Total Active Bypassers (People)", "total_active_bypasser_patients", "#DC2626"),
        (1340, "Active PC Teams", "Active_Multidisciplinary_PC_Teams", "#0F766E"),
    ]
    for kx, klbl, kent, kcol in kpis:
        lines.append(f'\t\t\t\t<text_box font_size="9.5pt" font_weight="bold" font_color="#475569" appearance="transparent" uid="{next_uid()}" x="{kx}" y="768" width="235" height="18">{escape(klbl)}</text_box>')
        lines.append(f'\t\t\t\t<numeric_display background="#F8FAFC" font_color="{kcol}" font_weight="bold" font_size="14pt" uid="{next_uid()}" x="{kx}" y="788" width="235" height="32" retain_ending_value="true" isee:navigate_to="false" show_name="false"><format precision="1" delimit_000s="true"/><entity name="{kent}"/></numeric_display>')

    lines.append(nav_button("Page 2: Who Are the Bypassers? (Stock Anatomy)", 20, 838, 500, 38, "#DC2626", "white", 1))
    lines.append(nav_button("Page 3: Cost Breakdown & System vs PC Drivers", 535, 838, 510, 38, "#1E293B", "white", 2))
    lines.append(nav_button("Page 4: Feedback Loops & Vital Nuances", 1060, 838, 520, 38, "#475569", "white", 3))
    lines.append('\t\t\t</view>')

    lines.append('\t\t\t<isee:templates>')
    lines.append('\t\t\t\t<view background="white" page_width="1066" page_height="600" type="template">')
    lines.append('\t\t\t\t\t<style/>')
    lines.append('\t\t\t\t</view>')
    lines.append('\t\t\t</isee:templates>')
    lines.append('\t\t\t<isee:stories/>')

    # ---------------- PAGE 2: WHO ARE THE BYPASSERS? ----------------
    lines.append('\t\t\t<view isee:name="Who Are the Bypassers Stock Anatomy" background="white" page_width="1600" page_height="900" zoom="80" type="interface">')
    lines.append(full_if_style)
    lines.append(f'\t\t\t\t<text_box font_weight="bold" font_size="20pt" font_color="#991B1B" appearance="transparent" uid="{next_uid()}" x="24" y="14" width="1020" height="36">Who Are the Bypassers &amp; Which Stocks Are They in the Model?</text_box>')
    lines.append(nav_button("← Back to Page 1: Simulation", 1080, 14, 240, 38, "#0F172A", "white", 0))
    lines.append(f'\t\t\t\t<button background="#047857" font_color="white" transparent="false" font_weight="bold" label="Run" uid="{next_uid()}" x="1335" y="14" width="110" height="38"><actions><action>stop_stella_live</action><action>start</action></actions></button>')
    lines.append(f'\t\t\t\t<button background="#E2E8F0" font_color="#1E293B" transparent="false" label="Clear" uid="{next_uid()}" x="1455" y="14" width="110" height="38"><actions><action>stop_stella_live</action><action>restore_all_outputs</action></actions></button>')

    bypasser_guide = (
        "EXACT BYPASSER CLASSIFICATION ACROSS THE 7 POPULATION STOCKS:\n"
        "• [BYPASSER GROUP A — STOCK 5] Habitual Bypassers Uncomplicated T2DM in Hospital OPD (People): Clinically uncomplicated, PC-manageable T2DM patients using secondary/tertiary Hospital OPD as their usual clinic (79% of non-PCU hospital routine OPD = 1.24M in 2026). Fed by: (1) entry bypassing at diagnosis, (2) switching from PC to habitual hospital bypass (rushed 2-3 min PC visits / no POCT), and (3) hospital retaining stabilized patients in OPD (DRG/OPD volume silos).\n"
        "• [BYPASSER GROUP B — SUBSET OF STOCK 4] episodic bypassers in PC panel (People): Patients registered in Stock 4 (Appropriate PC Panel Uncomplicated T2DM) who episodically walk into Hospital OPD for labs/drugs when local POCT or trust is lacking.\n"
        "• [EXPLICITLY NOT BYPASSERS]: Stock 4 non-bypassing majority + 21% legitimate Hospital-Hosted PCU catchment; Stock 6 (Complex T2DM Co Managed in Primary Care); and Stock 7 (Appropriate Specialist Care Complex T2DM and ESRD — clinically necessary specialist/ESRD care!)."
    )
    lines.append(f'\t\t\t\t<text_box background="#FEF2F2" border_color="#DC2626" border_width="thin" border_style="solid" font_color="#1E293B" font_size="11.5pt" text_align="left" vertical_text_align="top" padding="12" uid="{next_uid()}" x="24" y="66" width="1546" height="162">{escape(bypasser_guide)}</text_box>')

    lines.append(f'\t\t\t\t<stacked_container uid="{next_uid()}" x="24" y="244" width="760" height="305" isee:appearance="dropdown">')
    lines.append(make_graph(760, 305, "Bypasser People: Habitual [Stock 5] vs Episodic [Stock 4 Subset]", "People", [
        ("Habitual_Bypassers_Uncomplicated_T2DM_in_Hospital_OPD", "#DC2626"),
        ("episodic_bypassers_in_PC_panel", "#EA580C"),
    ], comparative=False))
    lines.append(make_graph(760, 305, "Total Active Bypasser Patients Across Runs (People)", "People", [("total_active_bypasser_patients", "#DC2626")], comparative=True))
    lines.append('\t\t\t\t</stacked_container>')

    lines.append(f'\t\t\t\t<stacked_container uid="{next_uid()}" x="810" y="244" width="760" height="305" isee:appearance="dropdown">')
    lines.append(make_graph(760, 305, "Care Setting Balance: Appropriate PC [Stock 4] vs Habitual Bypass [Stock 5] vs Specialist [Stock 7]", "People", [
        ("Appropriate_PC_Panel_Uncomplicated_T2DM", "#047857"),
        ("Habitual_Bypassers_Uncomplicated_T2DM_in_Hospital_OPD", "#DC2626"),
        ("Appropriate_Specialist_Care_Complex_T2DM_and_ESRD", "#7F1D1D"),
    ], comparative=False))
    lines.append('\t\t\t\t</stacked_container>')

    lines.append(f'\t\t\t\t<stacked_container uid="{next_uid()}" x="24" y="566" width="760" height="305" isee:appearance="dropdown">')
    lines.append(make_graph(760, 305, "Inflows Creating Habitual Bypassers vs Counter-Referral Back to PC", "People / month", [
        ("entry_bypassing_at_diagnosis", "#D97706"),
        ("switching_from_PC_to_habitual_hospital_bypass", "#DC2626"),
        ("hospital_retaining_stabilized_patients_in_OPD", "#991B1B"),
        ("counter_referring_bypassers_back_to_PC", "#047857"),
    ], comparative=False))
    lines.append('\t\t\t\t</stacked_container>')

    lines.append(f'\t\t\t\t<stacked_container uid="{next_uid()}" x="810" y="566" width="760" height="305" isee:appearance="dropdown">')
    lines.append(make_graph(760, 305, "Monthly Bypass Visits: Habitual OPD Visits vs Episodic Direct Walk-ins", "Visits / month", [
        ("habitual_bypasser_OPD_visits_monthly", "#DC2626"),
        ("episodic_direct_bypass_visits", "#EA580C"),
    ], comparative=False))
    lines.append('\t\t\t\t</stacked_container>')
    lines.append('\t\t\t</view>')

    # ---------------- PAGE 3: ALLOCATION & COST BREAKDOWN ----------------
    lines.append('\t\t\t<view isee:name="Allocation and Cost Breakdown" background="white" page_width="1600" page_height="900" zoom="80" type="interface">')
    lines.append(full_if_style)
    lines.append(f'\t\t\t\t<text_box font_weight="bold" font_size="20pt" font_color="#0F172A" appearance="transparent" uid="{next_uid()}" x="24" y="14" width="980" height="36">Where Money Goes &amp; Where Savings Come From (PC-Specific vs Cross-Setting System Drivers)</text_box>')
    lines.append(nav_button("← Back to Page 1: Simulation", 1080, 14, 240, 38, "#0F172A", "white", 0))
    lines.append(f'\t\t\t\t<button background="#047857" font_color="white" transparent="false" font_weight="bold" label="Run" uid="{next_uid()}" x="1335" y="14" width="110" height="38"><actions><action>stop_stella_live</action><action>start</action></actions></button>')
    lines.append(f'\t\t\t\t<button background="#E2E8F0" font_color="#1E293B" transparent="false" label="Clear" uid="{next_uid()}" x="1455" y="14" width="110" height="38"><actions><action>stop_stella_live</action><action>restore_all_outputs</action></actions></button>')

    lines.append(f'\t\t\t\t<stacked_container uid="{next_uid()}" x="24" y="70" width="760" height="360" isee:appearance="dropdown">')
    lines.append(make_graph(760, 360, "Hospital Cost Breakdown: Bypass OPD vs Acute/DKA vs Specialist/ESRD", "Baht / month", [
        ("hospital_bypass_OPD_cost_monthly", "#D97706"),
        ("hospital_DKA_and_acute_admission_cost_monthly", "#DC2626"),
        ("hospital_specialist_and_ESRD_cost_monthly", "#7F1D1D"),
    ], comparative=False))
    lines.append(make_graph(760, 360, "Avoided Hospital Bypass OPD Cost Across Runs", "Baht / month", [("hospital_bypass_OPD_cost_monthly", "#D97706")], comparative=True))
    lines.append(make_graph(760, 360, "Avoided DKA & Acute Admission Cost Across Runs", "Baht / month", [("hospital_DKA_and_acute_admission_cost_monthly", "#DC2626")], comparative=True))
    lines.append('\t\t\t\t</stacked_container>')

    lines.append(f'\t\t\t\t<stacked_container uid="{next_uid()}" x="810" y="70" width="760" height="360" isee:appearance="dropdown">')
    lines.append(make_graph(760, 360, "Disbursed Policy Investments: P1 vs P2 vs P3 vs P4 (Latest Run)", "Baht / month", [
        ("policy_1_actual_spending_monthly", "#0057B8"),
        ("policy_2_actual_spending_monthly", "#047857"),
        ("policy_3_actual_spending_monthly", "#B45309"),
        ("policy_4_monthly_disbursement", "#6D28D9"),
    ], comparative=False))
    lines.append(make_graph(760, 360, "PC-Specific Investment vs Cross-Setting System Alignment Spending", "Baht / month", [
        ("primary_care_specific_investment_monthly", "#0284C7"),
        ("cross_setting_system_alignment_spending_monthly", "#7C3AED"),
    ], comparative=False))
    lines.append('\t\t\t\t</stacked_container>')

    synthesis_text = (
        "POLICY OPTIMIZATION & SYSTEM ARCHITECTURE INSIGHTS (Sterman 2000):\n"
        "1. Primary-Care-Specific Drivers (Policies #1, #2, #3): Modernized SHPH/PCU spaces & POCT HbA1c/uACR (P1), scaling to 6,700 multidisciplinary teams with ring-fenced capitation (P2), and dedicated CDE educators protected by subsidized backfill (P3) build frontline clinical capacity, consultation time, and patient trust.\n"
        "2. Health-System-Wide Cross-Setting Drivers (Policy #4 + Shared Governance): Hospital DRG vs PC capitation silos penalize downward counter-referral unless linked via Cross-Setting Shared-Savings Pools (P4), Interoperable JHCIS-Hospital HIS EMR (P1), and MOPH-PAO Pooled Catchment Governance (P2).\n"
        "3. Optimal 12B Baht/yr Allocation: P1 = 1.4B (12%, 2-yr POCT + 5-yr clinic CapEx & IT upkeep) | P2 = 4.0B (33%, 6,700 teams & ring-fenced capitation) | P3 = 3.6B (30%, CDE + backfill + DSMS/IFG prevention) | P4 = 3.0B (25%, PC/Hospital P4P + shared savings) -> +497.2B Baht PV Fiscal Savings & +1,634.1B Baht Net Monetary Benefit!"
    )
    lines.append(f'\t\t\t\t<text_box background="#F8FAFC" border_color="#CBD5E1" border_width="thin" border_style="solid" font_color="#0F172A" font_size="11.5pt" text_align="left" vertical_text_align="top" padding="12" uid="{next_uid()}" x="24" y="455" width="1546" height="185">{escape(synthesis_text)}</text_box>')

    lines.append(f'\t\t\t\t<stacked_container uid="{next_uid()}" x="24" y="655" width="1546" height="215" isee:appearance="dropdown">')
    lines.append(make_graph(1546, 215, "ESRD Dialysis Cohort Size Across Runs (People)", "People", [("ESRD_patients_in_specialist_care", "#991B1B")], comparative=True))
    lines.append('\t\t\t\t</stacked_container>')
    lines.append('\t\t\t</view>')

    # ---------------- PAGE 4: FEEDBACK LOOPS & VITAL EDGE CASES ----------------
    lines.append('\t\t\t<view isee:name="Feedback Loops and Vital Nuances" background="white" page_width="1600" page_height="900" zoom="80" type="interface">')
    lines.append(full_if_style)
    lines.append(f'\t\t\t\t<text_box font_weight="bold" font_size="20pt" font_color="#0F172A" appearance="transparent" uid="{next_uid()}" x="24" y="14" width="1020" height="36">&quot;But Not Simpler&quot;: Testing Vital Nuances, Edge Cases &amp; Endogenous Feedback Loops</text_box>')
    lines.append(nav_button("← Back to Page 1: Simulation", 1080, 14, 240, 38, "#0F172A", "white", 0))
    lines.append(f'\t\t\t\t<button background="#047857" font_color="white" transparent="false" font_weight="bold" label="Run" uid="{next_uid()}" x="1335" y="14" width="110" height="38"><actions><action>stop_stella_live</action><action>start</action></actions></button>')
    lines.append(f'\t\t\t\t<button background="#E2E8F0" font_color="#1E293B" transparent="false" label="Clear" uid="{next_uid()}" x="1455" y="14" width="110" height="38"><actions><action>stop_stella_live</action><action>restore_all_outputs</action></actions></button>')

    lines.append(f'\t\t\t\t<text_box background="#FEF3C7" font_color="#92400E" font_weight="bold" font_size="11.5pt" text_align="left" padding="8" uid="{next_uid()}" x="24" y="75" width="480" height="75">Edge Case #1 (Slide 5): Subsidized Backfill for CDEs\nTurn OFF (0) to see how clinic crowds pull nurses away from DSMS/prevention counseling!</text_box>')
    lines.append(f'\t\t\t\t<switch color="#B45309" background="#FEF3C7" font_color="#B45309" isee:appearance="switch" isee:on_color="#B45309" uid="{next_uid()}" x="415" y="95" width="75" height="32" show_name="false"><entity name="subsidized_backfill_enabled"/><reset_to after="never">1</reset_to></switch>')

    lines.append(f'\t\t\t\t<text_box background="#DBEAFE" font_color="#1E40AF" font_weight="bold" font_size="11.5pt" text_align="left" padding="8" uid="{next_uid()}" x="525" y="75" width="510" height="75">Edge Case #2 (Slide 3): Recurring IT &amp; Facility Upkeep\nTurn OFF (0) to see how unmaintained renovations &amp; POCT decay prematurely!</text_box>')
    lines.append(f'\t\t\t\t<switch color="#0057B8" background="#DBEAFE" font_color="#0057B8" isee:appearance="switch" isee:on_color="#0057B8" uid="{next_uid()}" x="945" y="95" width="75" height="32" show_name="false"><entity name="recurring_maintenance_and_IT_enabled"/><reset_to after="never">1</reset_to></switch>')

    lines.append(f'\t\t\t\t<slider color="#334155" font_color="#334155" font_size="11pt" label_side="top" uid="{next_uid()}" x="1060" y="80" width="510" height="65" increment="0.005" min="0" max="0.06" title="Social Discount Rate (Thai HTA default = 0.03 / year)" isee:navigate_to="false" show_name="false"><entity name="annual_discount_rate"/><reset_to after="never">0.03</reset_to></slider>')

    lines.append(f'\t\t\t\t<stacked_container uid="{next_uid()}" x="24" y="175" width="760" height="335" isee:appearance="dropdown">')
    lines.append(make_graph(760, 335, "Loop B2 & R2: Active Multidisciplinary PC Teams (Target 6,700)", "Teams", [("Active_Multidisciplinary_PC_Teams", "#047857")]))
    lines.append(make_graph(760, 335, "Loop R2: PC Workload Pressure & Encounter Time Adequacy", "Index", [("PC_workload_pressure", "#DC2626"), ("PC_encounter_time_adequacy", "#047857")], comparative=False))
    lines.append('\t\t\t\t</stacked_container>')

    lines.append(f'\t\t\t\t<stacked_container uid="{next_uid()}" x="810" y="175" width="760" height="335" isee:appearance="dropdown">')
    lines.append(make_graph(760, 335, "Policy #1 Capacities: Modernized Clinics & POCT-Equipped Teams", "Teams", [("Modernized_PC_Facilities", "#0057B8"), ("Digital_Health_and_POCT_Equipped_Teams", "#0284C7")], comparative=False))
    lines.append(make_graph(760, 335, "POCT & Shared EMR Readiness Share Across Runs", "Share (0-1)", [("POCT_equipped_team_share", "#0284C7")], comparative=True))
    lines.append('\t\t\t\t</stacked_container>')

    lines.append(f'\t\t\t\t<stacked_container uid="{next_uid()}" x="24" y="530" width="760" height="335" isee:appearance="dropdown">')
    lines.append(make_graph(760, 335, "Policy #3 Nuance: Prepared CDEs vs Protected Counseling FTE", "FTE", [("Prepared_CDE_Educators", "#D97706"), ("protected_CDE_counseling_FTE", "#047857")], comparative=False))
    lines.append(make_graph(760, 335, "IFG Lifestyle Prevention & PC DSMS Coverage (Latest Run)", "Share (0-1)", [("IFG_prevention_coverage", "#2563EB"), ("PC_DSMS_coverage", "#B45309")], comparative=False))
    lines.append('\t\t\t\t</stacked_container>')

    lines.append(f'\t\t\t\t<stacked_container uid="{next_uid()}" x="810" y="530" width="760" height="335" isee:appearance="dropdown">')
    lines.append(make_graph(760, 335, "Loops R3 & B3: Patient Trust & Cross-Setting Care Integration", "Index (0-1)", [("Patient_Trust_in_Primary_Care", "#7C3AED"), ("Cross_Setting_Care_Integration", "#6D28D9")], comparative=False))
    lines.append(make_graph(760, 335, "Cross-Setting Care Integration Across Runs (0-1)", "Index (0-1)", [("Cross_Setting_Care_Integration", "#6D28D9")], comparative=True))
    lines.append('\t\t\t\t</stacked_container>')
    lines.append('\t\t\t</view>')

    lines.append('\t\t</views>')
    lines.append('\t</model>')
    lines.append('</xmile>')

    os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
    xml_content = '\n'.join(lines) + '\n'
    with open(OUT_PATH, 'w', encoding='utf-8') as f:
        f.write(xml_content)
    return len(xml_content), len(alias_elements), len(connector_elements)

write_stmx()
import sys
sys.path.insert(0, os.path.dirname(__file__))
from xmile_sim import XmileModel
m_tmp = XmileModel(OUT_PATH)
bau_snap = m_tmp.simulate(save_every=480)[-1][1]
exact_bau_pv_exp  = f"{bau_snap['pv_total_health_system_expenditure']:.2f}"
exact_bau_pv_qaly = f"{bau_snap['pv_cohort_qalys']:.2f}"
exact_bau_pv_byp  = f"{bau_snap['pv_excess_bypass_expenditure']:.2f}"
for a in AUXS:
    if cid(a['name']) == 'BAU_reference_PV_expenditure':
        a['eqn'] = exact_bau_pv_exp
    elif cid(a['name']) == 'BAU_reference_PV_QALYs':
        a['eqn'] = exact_bau_pv_qaly
    elif cid(a['name']) == 'BAU_reference_PV_excess_bypass_cost':
        a['eqn'] = exact_bau_pv_byp

sz, n_al, n_cn = write_stmx()
print(f"Successfully built {OUT_PATH} ({sz:,} bytes, {n_al} aliases, {n_cn} connectors)")
print(f"Calibrated exact BAU PV_Exp = {exact_bau_pv_exp}, PV_QALYs = {exact_bau_pv_qaly}, PV_BypassExcess = {exact_bau_pv_byp}")
