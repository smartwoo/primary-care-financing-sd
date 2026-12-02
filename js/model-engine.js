// AUTO-GENERATED DIRECTLY FROM: Adequate Primary Care Financing - V64 Sterman Simplified.stmx
// Method: Euler Integration | Start: 0 | Stop: 480 Months (2026-2066) | DT: 0.25 Months

function safediv(a, b, c = 0.0) { return b === 0.0 ? c : a / b; }

function evalGF(gf, x) {
  const xs = gf.x, ys = gf.y;
  if (x <= xs[0]) return ys[0];
  const n = xs.length;
  if (x >= xs[n - 1]) return ys[n - 1];
  let lo = 0, hi = n - 1;
  while (hi - lo > 1) {
    const mid = (lo + hi) >> 1;
    if (xs[mid] <= x) lo = mid; else hi = mid;
  }
  const x0 = xs[lo], x1 = xs[lo + 1];
  return x1 === x0 ? ys[lo] : ys[lo] + ((x - x0) * (ys[lo + 1] - ys[lo])) / (x1 - x0);
}

const GF = {"annual_adults_turning_35_cohort": {"x": [0.0, 24.0, 48.0, 72.0, 96.0, 120.0, 144.0, 168.0, 192.0, 216.0, 240.0, 300.0, 360.0, 420.0, 480.0], "y": [965000.0, 941000.0, 968000.0, 959000.0, 830000.0, 790000.0, 785000.0, 800000.0, 799000.0, 777000.0, 783000.0, 735000.0, 685000.0, 640000.0, 600000.0]}};
const STOCKS_SPEC = [
  {
    "id": "normoglycemic_adults_35_plus",
    "initExpr": "27915431",
    "inflows": [
      "entering_age_35_normoglycemic",
      "reverting_from_prediabetes"
    ],
    "outflows": [
      "developing_prediabetes_ifg",
      "developing_t2dm_from_normoglycemia",
      "dying_normoglycemic"
    ],
    "nonNeg": true
  },
  {
    "id": "adults_with_prediabetes_ifg",
    "initExpr": "4863433",
    "inflows": [
      "entering_age_35_with_prediabetes",
      "developing_prediabetes_ifg"
    ],
    "outflows": [
      "reverting_from_prediabetes",
      "developing_t2dm_from_prediabetes",
      "dying_with_prediabetes"
    ],
    "nonNeg": true
  },
  {
    "id": "undiagnosed_t2dm",
    "initExpr": "1308473",
    "inflows": [
      "entering_age_35_undiagnosed_t2dm",
      "developing_t2dm_from_normoglycemia",
      "developing_t2dm_from_prediabetes"
    ],
    "outflows": [
      "diagnosing_into_primary_care",
      "entry_bypassing_at_diagnosis",
      "escalating_undiagnosed_to_specialist",
      "dying_undiagnosed_t2dm"
    ],
    "nonNeg": true
  },
  {
    "id": "appropriate_pc_panel_uncomplicated_t2dm",
    "initExpr": "1903017",
    "inflows": [
      "entering_age_35_in_primary_care",
      "diagnosing_into_primary_care",
      "counter_referring_bypassers_back_to_pc",
      "stabilizing_complex_pc_cases"
    ],
    "outflows": [
      "switching_from_pc_to_habitual_hospital_bypass",
      "retaining_new_pc_complications",
      "referring_new_pc_complications",
      "dying_in_primary_care_panel"
    ],
    "nonNeg": true
  },
  {
    "id": "habitual_bypassers_uncomplicated_t2dm_in_hospital_opd",
    "initExpr": "1242465",
    "inflows": [
      "entering_age_35_bypassing_to_hospital_opd",
      "entry_bypassing_at_diagnosis",
      "switching_from_pc_to_habitual_hospital_bypass",
      "hospital_retaining_stabilized_patients_in_opd"
    ],
    "outflows": [
      "counter_referring_bypassers_back_to_pc",
      "developing_complications_among_bypassers",
      "dying_among_habitual_bypassers"
    ],
    "nonNeg": true
  },
  {
    "id": "complex_t2dm_co_managed_in_primary_care",
    "initExpr": "209699",
    "inflows": [
      "retaining_new_pc_complications",
      "counter_referring_stabilized_complex_to_pc"
    ],
    "outflows": [
      "referring_complex_pc_to_specialist",
      "stabilizing_complex_pc_cases",
      "dying_in_complex_pc_care"
    ],
    "nonNeg": true
  },
  {
    "id": "appropriate_specialist_care_complex_t2dm_and_esrd",
    "initExpr": "838795",
    "inflows": [
      "escalating_undiagnosed_to_specialist",
      "referring_new_pc_complications",
      "developing_complications_among_bypassers",
      "referring_complex_pc_to_specialist"
    ],
    "outflows": [
      "counter_referring_stabilized_complex_to_pc",
      "hospital_retaining_stabilized_patients_in_opd",
      "dying_in_specialist_and_esrd_care"
    ],
    "nonNeg": true
  },
  {
    "id": "modernized_pc_facilities",
    "initExpr": "768",
    "inflows": [
      "commissioning_facility_renovations"
    ],
    "outflows": [
      "depreciating_modernized_facilities"
    ],
    "nonNeg": true
  },
  {
    "id": "digital_health_and_poct_equipped_teams",
    "initExpr": "512",
    "inflows": [
      "deploying_poct_and_digital_systems"
    ],
    "outflows": [
      "retiring_digital_equipment"
    ],
    "nonNeg": true
  },
  {
    "id": "pc_teams_in_training_pipeline",
    "initExpr": "107",
    "inflows": [
      "starting_pc_team_recruitment"
    ],
    "outflows": [
      "deploying_trained_pc_teams"
    ],
    "nonNeg": true
  },
  {
    "id": "active_multidisciplinary_pc_teams",
    "initExpr": "5123",
    "inflows": [
      "deploying_trained_pc_teams"
    ],
    "outflows": [
      "attriting_pc_teams"
    ],
    "nonNeg": true
  },
  {
    "id": "prepared_cde_educators",
    "initExpr": "512",
    "inflows": [
      "training_cde_educators"
    ],
    "outflows": [
      "attriting_cde_educators"
    ],
    "nonNeg": true
  },
  {
    "id": "controlled_glycemic_share_in_pc",
    "initExpr": "0.38",
    "inflows": [
      "improving_pc_glycemic_control"
    ],
    "outflows": [
      "eroding_pc_glycemic_control"
    ],
    "nonNeg": true
  },
  {
    "id": "controlled_glycemic_share_in_hospital_opd",
    "initExpr": "0.38",
    "inflows": [
      "improving_hospital_glycemic_control"
    ],
    "outflows": [
      "eroding_hospital_glycemic_control"
    ],
    "nonNeg": true
  },
  {
    "id": "patient_trust_in_primary_care",
    "initExpr": "0.50",
    "inflows": [
      "building_patient_trust"
    ],
    "outflows": [
      "eroding_patient_trust"
    ],
    "nonNeg": true
  },
  {
    "id": "first_contact_commitment_to_pc",
    "initExpr": "0.50",
    "inflows": [
      "building_first_contact_commitment"
    ],
    "outflows": [
      "eroding_first_contact_commitment"
    ],
    "nonNeg": true
  },
  {
    "id": "provider_trust_in_primary_care",
    "initExpr": "0.38",
    "inflows": [
      "building_provider_trust"
    ],
    "outflows": [
      "eroding_provider_trust"
    ],
    "nonNeg": true
  },
  {
    "id": "cross_setting_care_integration",
    "initExpr": "0.20",
    "inflows": [
      "building_cross_setting_integration"
    ],
    "outflows": [
      "eroding_cross_setting_integration"
    ],
    "nonNeg": true
  },
  {
    "id": "cumulative_new_t2dm_onset",
    "initExpr": "0",
    "inflows": [
      "accumulating_t2dm_onset"
    ],
    "outflows": [],
    "nonNeg": true
  },
  {
    "id": "cumulative_complications_all_settings",
    "initExpr": "0",
    "inflows": [
      "accumulating_all_complications"
    ],
    "outflows": [],
    "nonNeg": true
  },
  {
    "id": "cumulative_dka_admissions",
    "initExpr": "0",
    "inflows": [
      "accumulating_dka_admissions"
    ],
    "outflows": [],
    "nonNeg": true
  },
  {
    "id": "cumulative_hospital_bypass_visits",
    "initExpr": "0",
    "inflows": [
      "accumulating_bypass_visits"
    ],
    "outflows": [],
    "nonNeg": true
  },
  {
    "id": "pv_total_health_system_expenditure",
    "initExpr": "0",
    "inflows": [
      "accumulating_discounted_expenditure"
    ],
    "outflows": [],
    "nonNeg": true
  },
  {
    "id": "pv_cohort_qalys",
    "initExpr": "0",
    "inflows": [
      "accumulating_discounted_qalys"
    ],
    "outflows": [],
    "nonNeg": true
  },
  {
    "id": "pv_excess_bypass_expenditure",
    "initExpr": "0",
    "inflows": [
      "accumulating_discounted_bypass_excess"
    ],
    "outflows": [],
    "nonNeg": true
  }
];

export function simulateStellaModel(overrides = {}, saveEverySteps = 4) {
  const DT = 0.25;
  const STOP = 480.0;
  const nSteps = Math.round(STOP / DT);
  const V = {};
  const I = {};
  let TIME = 0.0;

  // 1. Initialize stocks
  for (const st of STOCKS_SPEC) {
    V[st.id] = overrides[st.id] !== undefined ? overrides[st.id] : Number(st.initExpr);
    I[st.id] = V[st.id];
  }

  function evalAuxAndFlows() {
    V.annual_adults_turning_35_cohort = overrides.annual_adults_turning_35_cohort !== undefined ? overrides.annual_adults_turning_35_cohort : (evalGF(GF.annual_adults_turning_35_cohort, TIME));
    V.age_35_cohort_window = overrides.age_35_cohort_window !== undefined ? overrides.age_35_cohort_window : (12);
    V.entering_age_35_normoglycemic = overrides.entering_age_35_normoglycemic !== undefined ? overrides.entering_age_35_normoglycemic : ((V.annual_adults_turning_35_cohort/V.age_35_cohort_window)*0.965*0.905);
    V.cde_dpp_panel_capacity = overrides.cde_dpp_panel_capacity !== undefined ? overrides.cde_dpp_panel_capacity : (650);
    V.cde_training_cost_per_fte = overrides.cde_training_cost_per_fte !== undefined ? overrides.cde_training_cost_per_fte : (48000);
    V.cde_role_allowance_monthly = overrides.cde_role_allowance_monthly !== undefined ? overrides.cde_role_allowance_monthly : (3000);
    V.policy_3_prevention_and_cde_switch = overrides.policy_3_prevention_and_cde_switch !== undefined ? overrides.policy_3_prevention_and_cde_switch : (0);
    V.policy_3_annual_budget = overrides.policy_3_annual_budget !== undefined ? overrides.policy_3_annual_budget : (2500000000);
    V.months_per_year = overrides.months_per_year !== undefined ? overrides.months_per_year : (12);
    V.policy_3_monthly_envelope = overrides.policy_3_monthly_envelope !== undefined ? overrides.policy_3_monthly_envelope : (V.policy_3_prevention_and_cde_switch*(V.policy_3_annual_budget/V.months_per_year));
    V.baseline_cde_fte = overrides.baseline_cde_fte !== undefined ? overrides.baseline_cde_fte : (512);
    V.policy_3_cde_allowance_spending = overrides.policy_3_cde_allowance_spending !== undefined ? overrides.policy_3_cde_allowance_spending : (Math.min(V.policy_3_monthly_envelope*0.15,Math.max(0,V.prepared_cde_educators-V.baseline_cde_fte)*V.cde_role_allowance_monthly));
    V.cde_target_per_team = overrides.cde_target_per_team !== undefined ? overrides.cde_target_per_team : (1);
    V.cde_preparation_time = overrides.cde_preparation_time !== undefined ? overrides.cde_preparation_time : (12);
    V.policy_3_cde_training_spending = overrides.policy_3_cde_training_spending !== undefined ? overrides.policy_3_cde_training_spending : (Math.min(Math.max(0,V.policy_3_monthly_envelope*0.25-V.policy_3_cde_allowance_spending),safediv(Math.max(0,(V.baseline_cde_fte+V.policy_3_prevention_and_cde_switch*Math.max(0,V.active_multidisciplinary_pc_teams*V.cde_target_per_team-V.baseline_cde_fte))-V.prepared_cde_educators),V.cde_preparation_time)*V.cde_training_cost_per_fte));
    V.subsidized_backfill_enabled = overrides.subsidized_backfill_enabled !== undefined ? overrides.subsidized_backfill_enabled : (1);
    V.backfill_monthly_cost_per_cde = overrides.backfill_monthly_cost_per_cde !== undefined ? overrides.backfill_monthly_cost_per_cde : (9000);
    V.policy_3_backfill_spending = overrides.policy_3_backfill_spending !== undefined ? overrides.policy_3_backfill_spending : (Math.min(Math.max(0,V.policy_3_monthly_envelope-V.policy_3_cde_allowance_spending-V.policy_3_cde_training_spending)*0.45*V.subsidized_backfill_enabled,Math.max(0,V.prepared_cde_educators-V.baseline_cde_fte)*V.backfill_monthly_cost_per_cde));
    V.bundled_dsms_and_dpp_tariff_pool = overrides.bundled_dsms_and_dpp_tariff_pool !== undefined ? overrides.bundled_dsms_and_dpp_tariff_pool : (Math.max(0,V.policy_3_monthly_envelope-V.policy_3_cde_allowance_spending-V.policy_3_cde_training_spending-V.policy_3_backfill_spending));
    V.baseline_dpp_reach_per_cde = overrides.baseline_dpp_reach_per_cde !== undefined ? overrides.baseline_dpp_reach_per_cde : (400);
    V.routine_t2dm_visit_frequency = overrides.routine_t2dm_visit_frequency !== undefined ? overrides.routine_t2dm_visit_frequency : (0.35);
    V.complex_pc_visit_frequency = overrides.complex_pc_visit_frequency !== undefined ? overrides.complex_pc_visit_frequency : (0.65);
    V.pc_routine_and_complex_visit_demand = overrides.pc_routine_and_complex_visit_demand !== undefined ? overrides.pc_routine_and_complex_visit_demand : (V.appropriate_pc_panel_uncomplicated_t2dm*V.routine_t2dm_visit_frequency+V.complex_t2dm_co_managed_in_primary_care*V.complex_pc_visit_frequency);
    V.base_visits_per_team_monthly = overrides.base_visits_per_team_monthly !== undefined ? overrides.base_visits_per_team_monthly : (150);
    V.poct_equipped_team_share = overrides.poct_equipped_team_share !== undefined ? overrides.poct_equipped_team_share : (Math.min(1,Math.max(0,safediv(V.digital_health_and_poct_equipped_teams,V.active_multidisciplinary_pc_teams))));
    V.ringfenced_capitation_per_team = overrides.ringfenced_capitation_per_team !== undefined ? overrides.ringfenced_capitation_per_team : (22000);
    V.policy_2_workforce_switch = overrides.policy_2_workforce_switch !== undefined ? overrides.policy_2_workforce_switch : (0);
    V.policy_2_annual_budget = overrides.policy_2_annual_budget !== undefined ? overrides.policy_2_annual_budget : (4000000000);
    V.policy_2_monthly_envelope = overrides.policy_2_monthly_envelope !== undefined ? overrides.policy_2_monthly_envelope : (V.policy_2_workforce_switch*(V.policy_2_annual_budget/V.months_per_year));
    V.new_team_monthly_salary_cost = overrides.new_team_monthly_salary_cost !== undefined ? overrides.new_team_monthly_salary_cost : (145000);
    V.baseline_pc_teams = overrides.baseline_pc_teams !== undefined ? overrides.baseline_pc_teams : (5123);
    V.policy_2_team_salary_spending = overrides.policy_2_team_salary_spending !== undefined ? overrides.policy_2_team_salary_spending : (Math.min(V.policy_2_monthly_envelope,Math.max(0,V.active_multidisciplinary_pc_teams-V.baseline_pc_teams)*V.new_team_monthly_salary_cost));
    V.workforce_expansion_adjust_time = overrides.workforce_expansion_adjust_time !== undefined ? overrides.workforce_expansion_adjust_time : (42);
    V.team_onboarding_unit_cost = overrides.team_onboarding_unit_cost !== undefined ? overrides.team_onboarding_unit_cost : (300000);
    V.be_2562_target_pc_teams = overrides.be_2562_target_pc_teams !== undefined ? overrides.be_2562_target_pc_teams : (6700);
    V.statutory_pc_team_target = overrides.statutory_pc_team_target !== undefined ? overrides.statutory_pc_team_target : (V.baseline_pc_teams+V.policy_2_workforce_switch*(V.be_2562_target_pc_teams-V.baseline_pc_teams));
    V.policy_2_recruitment_spending = overrides.policy_2_recruitment_spending !== undefined ? overrides.policy_2_recruitment_spending : (Math.min(Math.max(0,V.policy_2_monthly_envelope-V.policy_2_team_salary_spending)*0.60,safediv(Math.max(0,V.statutory_pc_team_target-V.active_multidisciplinary_pc_teams-0.5*V.pc_teams_in_training_pipeline),V.workforce_expansion_adjust_time)*V.team_onboarding_unit_cost));
    V.ringfenced_capitation_spending = overrides.ringfenced_capitation_spending !== undefined ? overrides.ringfenced_capitation_spending : (Math.min(Math.max(0,V.policy_2_monthly_envelope-V.policy_2_team_salary_spending-V.policy_2_recruitment_spending),V.active_multidisciplinary_pc_teams*V.ringfenced_capitation_per_team));
    V.ringfenced_capitation_index = overrides.ringfenced_capitation_index !== undefined ? overrides.ringfenced_capitation_index : (Math.min(1,safediv(V.ringfenced_capitation_spending,V.active_multidisciplinary_pc_teams*V.ringfenced_capitation_per_team)));
    V.standard_pc_visit_capacity = overrides.standard_pc_visit_capacity !== undefined ? overrides.standard_pc_visit_capacity : (V.active_multidisciplinary_pc_teams*V.base_visits_per_team_monthly*(1+0.55*V.ringfenced_capitation_index+0.25*V.poct_equipped_team_share));
    V.pc_workload_pressure = overrides.pc_workload_pressure !== undefined ? overrides.pc_workload_pressure : (safediv(V.pc_routine_and_complex_visit_demand,V.standard_pc_visit_capacity));
    V.pc_encounter_time_adequacy = overrides.pc_encounter_time_adequacy !== undefined ? overrides.pc_encounter_time_adequacy : (safediv(1,1+0.90*Math.max(0,V.pc_workload_pressure-0.75)));
    V.reference_baht_flow = overrides.reference_baht_flow !== undefined ? overrides.reference_baht_flow : (1);
    V.backfill_protection_coverage = overrides.backfill_protection_coverage !== undefined ? overrides.backfill_protection_coverage : (Math.min(1,safediv(V.policy_3_backfill_spending,Math.max(V.reference_baht_flow,Math.max(0,V.prepared_cde_educators-V.baseline_cde_fte)*V.backfill_monthly_cost_per_cde))));
    V.protected_cde_counseling_fte = overrides.protected_cde_counseling_fte !== undefined ? overrides.protected_cde_counseling_fte : (V.prepared_cde_educators*(0.25*V.pc_encounter_time_adequacy+(0.95-0.25*V.pc_encounter_time_adequacy)*V.backfill_protection_coverage));
    V.dpp_monthly_tariff_per_person = overrides.dpp_monthly_tariff_per_person !== undefined ? overrides.dpp_monthly_tariff_per_person : (38);
    V.ifg_prevention_coverage = overrides.ifg_prevention_coverage !== undefined ? overrides.ifg_prevention_coverage : (Math.min(0.75,safediv(V.baseline_cde_fte*0.25*V.pc_encounter_time_adequacy*V.baseline_dpp_reach_per_cde+Math.min(V.protected_cde_counseling_fte*V.cde_dpp_panel_capacity,(0.50*V.bundled_dsms_and_dpp_tariff_pool)/V.dpp_monthly_tariff_per_person),V.adults_with_prediabetes_ifg)));
    V.baseline_ifg_onset_hazard = overrides.baseline_ifg_onset_hazard !== undefined ? overrides.baseline_ifg_onset_hazard : (0.011/12);
    V.developing_prediabetes_ifg = overrides.developing_prediabetes_ifg !== undefined ? overrides.developing_prediabetes_ifg : (V.normoglycemic_adults_35_plus*V.baseline_ifg_onset_hazard*(1-0.18*V.ifg_prevention_coverage));
    V.baseline_ifg_regression_hazard = overrides.baseline_ifg_regression_hazard !== undefined ? overrides.baseline_ifg_regression_hazard : (0.040/12);
    V.reverting_from_prediabetes = overrides.reverting_from_prediabetes !== undefined ? overrides.reverting_from_prediabetes : (V.adults_with_prediabetes_ifg*V.baseline_ifg_regression_hazard*(1+0.65*V.ifg_prevention_coverage));
    V.normoglycemic_t2dm_hazard = overrides.normoglycemic_t2dm_hazard !== undefined ? overrides.normoglycemic_t2dm_hazard : (0.0016/12);
    V.developing_t2dm_from_normoglycemia = overrides.developing_t2dm_from_normoglycemia !== undefined ? overrides.developing_t2dm_from_normoglycemia : (V.normoglycemic_adults_35_plus*V.normoglycemic_t2dm_hazard*(1-0.18*V.ifg_prevention_coverage));
    V.entering_age_35_with_prediabetes = overrides.entering_age_35_with_prediabetes !== undefined ? overrides.entering_age_35_with_prediabetes : ((V.annual_adults_turning_35_cohort/V.age_35_cohort_window)*0.965*0.095);
    V.baseline_ifg_progression_hazard = overrides.baseline_ifg_progression_hazard !== undefined ? overrides.baseline_ifg_progression_hazard : (0.038/12);
    V.developing_t2dm_from_prediabetes = overrides.developing_t2dm_from_prediabetes !== undefined ? overrides.developing_t2dm_from_prediabetes : (V.adults_with_prediabetes_ifg*V.baseline_ifg_progression_hazard*(1-0.42*V.ifg_prevention_coverage));
    V.entering_age_35_undiagnosed_t2dm = overrides.entering_age_35_undiagnosed_t2dm !== undefined ? overrides.entering_age_35_undiagnosed_t2dm : ((V.annual_adults_turning_35_cohort/V.age_35_cohort_window)*0.035*0.536);
    V.pc_first_contact_choice_share = overrides.pc_first_contact_choice_share !== undefined ? overrides.pc_first_contact_choice_share : (Math.min(0.92,Math.max(0.25,0.18+0.80*V.first_contact_commitment_to_pc*Math.min(1.05,V.pc_encounter_time_adequacy+0.15))));
    V.workforce_expansion_progress = overrides.workforce_expansion_progress !== undefined ? overrides.workforce_expansion_progress : (Math.min(1,Math.max(0,safediv(V.active_multidisciplinary_pc_teams-V.baseline_pc_teams,V.be_2562_target_pc_teams-V.baseline_pc_teams))));
    V.base_screening_hazard = overrides.base_screening_hazard !== undefined ? overrides.base_screening_hazard : (0.14/12);
    V.monthly_screening_detection_hazard = overrides.monthly_screening_detection_hazard !== undefined ? overrides.monthly_screening_detection_hazard : (V.base_screening_hazard*(1+0.35*V.poct_equipped_team_share+0.25*V.workforce_expansion_progress+0.20*V.ifg_prevention_coverage));
    V.diagnosing_into_primary_care = overrides.diagnosing_into_primary_care !== undefined ? overrides.diagnosing_into_primary_care : (V.undiagnosed_t2dm*V.monthly_screening_detection_hazard*V.pc_first_contact_choice_share);
    V.entry_bypassing_at_diagnosis = overrides.entry_bypassing_at_diagnosis !== undefined ? overrides.entry_bypassing_at_diagnosis : (V.undiagnosed_t2dm*V.monthly_screening_detection_hazard*(1-V.pc_first_contact_choice_share));
    V.undiagnosed_escalation_hazard = overrides.undiagnosed_escalation_hazard !== undefined ? overrides.undiagnosed_escalation_hazard : (0.022/12);
    V.escalating_undiagnosed_to_specialist = overrides.escalating_undiagnosed_to_specialist !== undefined ? overrides.escalating_undiagnosed_to_specialist : (V.undiagnosed_t2dm*V.undiagnosed_escalation_hazard);
    V.entering_age_35_in_primary_care = overrides.entering_age_35_in_primary_care !== undefined ? overrides.entering_age_35_in_primary_care : ((V.annual_adults_turning_35_cohort/V.age_35_cohort_window)*0.035*0.464*V.pc_first_contact_choice_share);
    V.entering_age_35_bypassing_to_hospital_opd = overrides.entering_age_35_bypassing_to_hospital_opd !== undefined ? overrides.entering_age_35_bypassing_to_hospital_opd : ((V.annual_adults_turning_35_cohort/V.age_35_cohort_window)*0.035*0.464*(1-V.pc_first_contact_choice_share));
    V.min_pc_bypass_hazard = overrides.min_pc_bypass_hazard !== undefined ? overrides.min_pc_bypass_hazard : (0.0004);
    V.base_pc_bypass_hazard = overrides.base_pc_bypass_hazard !== undefined ? overrides.base_pc_bypass_hazard : (0.062/12);
    V.switching_from_pc_to_habitual_hospital_bypass = overrides.switching_from_pc_to_habitual_hospital_bypass !== undefined ? overrides.switching_from_pc_to_habitual_hospital_bypass : (V.appropriate_pc_panel_uncomplicated_t2dm*Math.max(V.min_pc_bypass_hazard,V.base_pc_bypass_hazard*(1.40-0.90*V.patient_trust_in_primary_care)*(1.20-0.55*V.poct_equipped_team_share)*Math.max(0.65,V.pc_workload_pressure)));
    V.base_counter_referral_hazard = overrides.base_counter_referral_hazard !== undefined ? overrides.base_counter_referral_hazard : (0.018/12);
    V.max_vbp_counter_referral_gain = overrides.max_vbp_counter_referral_gain !== undefined ? overrides.max_vbp_counter_referral_gain : (0.30/12);
    V.pc_capacity_absorption_gate = overrides.pc_capacity_absorption_gate !== undefined ? overrides.pc_capacity_absorption_gate : (safediv(1,1+Math.exp(5.5*(V.pc_workload_pressure-1.08))));
    V.counter_referring_bypassers_back_to_pc = overrides.counter_referring_bypassers_back_to_pc !== undefined ? overrides.counter_referring_bypassers_back_to_pc : (V.habitual_bypassers_uncomplicated_t2dm_in_hospital_opd*(V.base_counter_referral_hazard+V.max_vbp_counter_referral_gain*V.cross_setting_care_integration*(0.5*V.patient_trust_in_primary_care+0.5*V.provider_trust_in_primary_care))*V.pc_capacity_absorption_gate);
    V.uncomplicated_complication_hazard = overrides.uncomplicated_complication_hazard !== undefined ? overrides.uncomplicated_complication_hazard : (0.032/12);
    V.policy_4_vbp_switch = overrides.policy_4_vbp_switch !== undefined ? overrides.policy_4_vbp_switch : (0);
    V.policy_4_annual_budget = overrides.policy_4_annual_budget !== undefined ? overrides.policy_4_annual_budget : (3000000000);
    V.vbp_benchmark_per_patient_month = overrides.vbp_benchmark_per_patient_month !== undefined ? overrides.vbp_benchmark_per_patient_month : (50);
    V.policy_4_monthly_disbursement = overrides.policy_4_monthly_disbursement !== undefined ? overrides.policy_4_monthly_disbursement : (Math.min(V.policy_4_vbp_switch*(V.policy_4_annual_budget/V.months_per_year),(V.appropriate_pc_panel_uncomplicated_t2dm+V.habitual_bypassers_uncomplicated_t2dm_in_hospital_opd+V.complex_t2dm_co_managed_in_primary_care+V.appropriate_specialist_care_complex_t2dm_and_esrd)*V.vbp_benchmark_per_patient_month));
    V.vbp_p4p_quality_index = overrides.vbp_p4p_quality_index !== undefined ? overrides.vbp_p4p_quality_index : (Math.min(1,safediv(V.policy_4_monthly_disbursement,(V.appropriate_pc_panel_uncomplicated_t2dm+V.habitual_bypassers_uncomplicated_t2dm_in_hospital_opd+V.complex_t2dm_co_managed_in_primary_care+V.appropriate_specialist_care_complex_t2dm_and_esrd)*V.vbp_benchmark_per_patient_month)));
    V.pc_complication_risk_multiplier = overrides.pc_complication_risk_multiplier !== undefined ? overrides.pc_complication_risk_multiplier : ((V.controlled_glycemic_share_in_pc*0.385+(1-V.controlled_glycemic_share_in_pc)*1.0)*(1-0.18*V.poct_equipped_team_share-0.14*V.vbp_p4p_quality_index));
    V.gross_new_complications_in_pc = overrides.gross_new_complications_in_pc !== undefined ? overrides.gross_new_complications_in_pc : (V.appropriate_pc_panel_uncomplicated_t2dm*V.uncomplicated_complication_hazard*V.pc_complication_risk_multiplier);
    V.cde_dsms_panel_capacity = overrides.cde_dsms_panel_capacity !== undefined ? overrides.cde_dsms_panel_capacity : (450);
    V.dsms_monthly_tariff_per_person = overrides.dsms_monthly_tariff_per_person !== undefined ? overrides.dsms_monthly_tariff_per_person : (65);
    V.baseline_dsms_reach_per_cde = overrides.baseline_dsms_reach_per_cde !== undefined ? overrides.baseline_dsms_reach_per_cde : (350);
    V.pc_dsms_coverage = overrides.pc_dsms_coverage !== undefined ? overrides.pc_dsms_coverage : (Math.min(0.85,safediv(V.baseline_cde_fte*0.25*V.pc_encounter_time_adequacy*V.baseline_dsms_reach_per_cde+Math.min(V.protected_cde_counseling_fte*V.cde_dsms_panel_capacity,(0.50*V.bundled_dsms_and_dpp_tariff_pool)/V.dsms_monthly_tariff_per_person),V.appropriate_pc_panel_uncomplicated_t2dm+V.complex_t2dm_co_managed_in_primary_care)));
    V.pc_clinical_capability = overrides.pc_clinical_capability !== undefined ? overrides.pc_clinical_capability : (Math.min(0.95,0.35+0.22*V.pc_encounter_time_adequacy+0.16*V.poct_equipped_team_share+0.14*V.pc_dsms_coverage+0.10*V.vbp_p4p_quality_index));
    V.initial_hospital_weighted_panel = overrides.initial_hospital_weighted_panel !== undefined ? overrides.initial_hospital_weighted_panel : (1242465+2.2*838795);
    V.hospital_opd_adequacy = overrides.hospital_opd_adequacy !== undefined ? overrides.hospital_opd_adequacy : (safediv(1,1+0.40*Math.max(0,safediv(V.habitual_bypassers_uncomplicated_t2dm_in_hospital_opd+2.2*V.appropriate_specialist_care_complex_t2dm_and_esrd,V.initial_hospital_weighted_panel)-1)));
    V.specialist_consultation_openness = overrides.specialist_consultation_openness !== undefined ? overrides.specialist_consultation_openness : (Math.min(0.95,Math.max(0.10,0.20+0.42*V.provider_trust_in_primary_care+0.35*V.cross_setting_care_integration-0.25*Math.max(0,1-V.hospital_opd_adequacy))));
    V.pc_complex_comanagement_share = overrides.pc_complex_comanagement_share !== undefined ? overrides.pc_complex_comanagement_share : (Math.min(0.74,0.16+0.28*V.pc_clinical_capability+0.18*V.cross_setting_care_integration+0.14*V.specialist_consultation_openness)*V.pc_capacity_absorption_gate);
    V.retaining_new_pc_complications = overrides.retaining_new_pc_complications !== undefined ? overrides.retaining_new_pc_complications : (V.gross_new_complications_in_pc*V.pc_complex_comanagement_share);
    V.complex_pc_stabilization_hazard = overrides.complex_pc_stabilization_hazard !== undefined ? overrides.complex_pc_stabilization_hazard : (0.05/12);
    V.stabilizing_complex_pc_cases = overrides.stabilizing_complex_pc_cases !== undefined ? overrides.stabilizing_complex_pc_cases : (V.complex_t2dm_co_managed_in_primary_care*V.complex_pc_stabilization_hazard*(0.55+0.85*V.pc_clinical_capability));
    V.referring_new_pc_complications = overrides.referring_new_pc_complications !== undefined ? overrides.referring_new_pc_complications : (V.gross_new_complications_in_pc*(1-V.pc_complex_comanagement_share));
    V.hospital_complication_risk_multiplier = overrides.hospital_complication_risk_multiplier !== undefined ? overrides.hospital_complication_risk_multiplier : ((V.controlled_glycemic_share_in_hospital_opd*0.385+(1-V.controlled_glycemic_share_in_hospital_opd)*1.0)*(1-0.12*V.vbp_p4p_quality_index));
    V.developing_complications_among_bypassers = overrides.developing_complications_among_bypassers !== undefined ? overrides.developing_complications_among_bypassers : (V.habitual_bypassers_uncomplicated_t2dm_in_hospital_opd*V.uncomplicated_complication_hazard*V.hospital_complication_risk_multiplier);
    V.specialist_stepdown_opd_hazard = overrides.specialist_stepdown_opd_hazard !== undefined ? overrides.specialist_stepdown_opd_hazard : (0.022/12);
    V.hospital_retaining_stabilized_patients_in_opd = overrides.hospital_retaining_stabilized_patients_in_opd !== undefined ? overrides.hospital_retaining_stabilized_patients_in_opd : (V.appropriate_specialist_care_complex_t2dm_and_esrd*V.specialist_stepdown_opd_hazard*(1-0.35*V.cross_setting_care_integration-0.30*V.provider_trust_in_primary_care));
    V.complex_pc_referral_hazard = overrides.complex_pc_referral_hazard !== undefined ? overrides.complex_pc_referral_hazard : (0.06/12);
    V.referring_complex_pc_to_specialist = overrides.referring_complex_pc_to_specialist !== undefined ? overrides.referring_complex_pc_to_specialist : (V.complex_t2dm_co_managed_in_primary_care*V.complex_pc_referral_hazard*(1.25-0.65*V.pc_clinical_capability));
    V.base_specialist_counter_ref_hazard = overrides.base_specialist_counter_ref_hazard !== undefined ? overrides.base_specialist_counter_ref_hazard : (0.012/12);
    V.vbp_specialist_counter_ref_gain = overrides.vbp_specialist_counter_ref_gain !== undefined ? overrides.vbp_specialist_counter_ref_gain : (0.095/12);
    V.counter_referring_stabilized_complex_to_pc = overrides.counter_referring_stabilized_complex_to_pc !== undefined ? overrides.counter_referring_stabilized_complex_to_pc : (V.appropriate_specialist_care_complex_t2dm_and_esrd*(V.base_specialist_counter_ref_hazard+V.vbp_specialist_counter_ref_gain*V.cross_setting_care_integration*(0.40+0.60*V.provider_trust_in_primary_care))*V.pc_capacity_absorption_gate);
    V.baseline_adult_mortality_hazard = overrides.baseline_adult_mortality_hazard !== undefined ? overrides.baseline_adult_mortality_hazard : (524265/37309525/12);
    V.dying_normoglycemic = overrides.dying_normoglycemic !== undefined ? overrides.dying_normoglycemic : (V.normoglycemic_adults_35_plus*V.baseline_adult_mortality_hazard);
    V.dying_with_prediabetes = overrides.dying_with_prediabetes !== undefined ? overrides.dying_with_prediabetes : (V.adults_with_prediabetes_ifg*V.baseline_adult_mortality_hazard*1.05);
    V.dying_undiagnosed_t2dm = overrides.dying_undiagnosed_t2dm !== undefined ? overrides.dying_undiagnosed_t2dm : (V.undiagnosed_t2dm*V.baseline_adult_mortality_hazard*1.35);
    V.dying_in_primary_care_panel = overrides.dying_in_primary_care_panel !== undefined ? overrides.dying_in_primary_care_panel : (V.appropriate_pc_panel_uncomplicated_t2dm*V.baseline_adult_mortality_hazard*(1.10+0.25*(1-V.controlled_glycemic_share_in_pc)));
    V.dying_among_habitual_bypassers = overrides.dying_among_habitual_bypassers !== undefined ? overrides.dying_among_habitual_bypassers : (V.habitual_bypassers_uncomplicated_t2dm_in_hospital_opd*V.baseline_adult_mortality_hazard*(1.12+0.25*(1-V.controlled_glycemic_share_in_hospital_opd)));
    V.dying_in_complex_pc_care = overrides.dying_in_complex_pc_care !== undefined ? overrides.dying_in_complex_pc_care : (V.complex_t2dm_co_managed_in_primary_care*V.baseline_adult_mortality_hazard*1.55);
    V.dka_hazard_undiagnosed = overrides.dka_hazard_undiagnosed !== undefined ? overrides.dka_hazard_undiagnosed : (0.00085/12);
    V.dka_hazard_uncontrolled_opd = overrides.dka_hazard_uncontrolled_opd !== undefined ? overrides.dka_hazard_uncontrolled_opd : (0.00068/12);
    V.dka_hazard_uncontrolled_pc = overrides.dka_hazard_uncontrolled_pc !== undefined ? overrides.dka_hazard_uncontrolled_pc : (0.00055/12);
    V.dka_hazard_complex = overrides.dka_hazard_complex !== undefined ? overrides.dka_hazard_complex : (0.00145/12);
    V.monthly_dka_admissions = overrides.monthly_dka_admissions !== undefined ? overrides.monthly_dka_admissions : (V.undiagnosed_t2dm*V.dka_hazard_undiagnosed+V.appropriate_pc_panel_uncomplicated_t2dm*(1-V.controlled_glycemic_share_in_pc)*V.dka_hazard_uncontrolled_pc*(1-0.28*V.pc_dsms_coverage-0.20*V.poct_equipped_team_share)+V.habitual_bypassers_uncomplicated_t2dm_in_hospital_opd*(1-V.controlled_glycemic_share_in_hospital_opd)*V.dka_hazard_uncontrolled_opd*(1-0.20*V.vbp_p4p_quality_index)+(V.complex_t2dm_co_managed_in_primary_care+V.appropriate_specialist_care_complex_t2dm_and_esrd)*(1-0.5*(V.controlled_glycemic_share_in_pc+V.controlled_glycemic_share_in_hospital_opd))*V.dka_hazard_complex*(1-0.32*V.cross_setting_care_integration-0.20*V.pc_dsms_coverage));
    V.dka_deaths_per_admission = overrides.dka_deaths_per_admission !== undefined ? overrides.dka_deaths_per_admission : (0.04);
    V.dying_in_specialist_and_esrd_care = overrides.dying_in_specialist_and_esrd_care !== undefined ? overrides.dying_in_specialist_and_esrd_care : (V.appropriate_specialist_care_complex_t2dm_and_esrd*V.baseline_adult_mortality_hazard*(1.95-0.25*V.cross_setting_care_integration)+V.monthly_dka_admissions*V.dka_deaths_per_admission);
    V.policy_1_annual_budget = overrides.policy_1_annual_budget !== undefined ? overrides.policy_1_annual_budget : (2000000000);
    V.policy_1_modernization_switch = overrides.policy_1_modernization_switch !== undefined ? overrides.policy_1_modernization_switch : (0);
    V.policy_1_monthly_envelope = overrides.policy_1_monthly_envelope !== undefined ? overrides.policy_1_monthly_envelope : (V.policy_1_modernization_switch*(V.policy_1_annual_budget/V.months_per_year));
    V.facility_renovation_horizon = overrides.facility_renovation_horizon !== undefined ? overrides.facility_renovation_horizon : (60);
    V.facility_renovation_unit_cost = overrides.facility_renovation_unit_cost !== undefined ? overrides.facility_renovation_unit_cost : (1200000);
    V.required_facility_capex_monthly = overrides.required_facility_capex_monthly !== undefined ? overrides.required_facility_capex_monthly : (safediv(Math.max(0,V.active_multidisciplinary_pc_teams-V.modernized_pc_facilities),V.facility_renovation_horizon)*V.facility_renovation_unit_cost);
    V.digital_it_cost_per_team = overrides.digital_it_cost_per_team !== undefined ? overrides.digital_it_cost_per_team : (6500);
    V.facility_upkeep_cost_per_team = overrides.facility_upkeep_cost_per_team !== undefined ? overrides.facility_upkeep_cost_per_team : (5500);
    V.baseline_modernized_teams = overrides.baseline_modernized_teams !== undefined ? overrides.baseline_modernized_teams : (768);
    V.baseline_poct_teams = overrides.baseline_poct_teams !== undefined ? overrides.baseline_poct_teams : (512);
    V.required_maintenance_and_it_spending = overrides.required_maintenance_and_it_spending !== undefined ? overrides.required_maintenance_and_it_spending : (Math.max(0,V.modernized_pc_facilities-V.baseline_modernized_teams)*V.facility_upkeep_cost_per_team+Math.max(0,V.digital_health_and_poct_equipped_teams-V.baseline_poct_teams)*V.digital_it_cost_per_team);
    V.recurring_maintenance_and_it_enabled = overrides.recurring_maintenance_and_it_enabled !== undefined ? overrides.recurring_maintenance_and_it_enabled : (1);
    V.paid_maintenance_and_it_spending = overrides.paid_maintenance_and_it_spending !== undefined ? overrides.paid_maintenance_and_it_spending : (Math.min(V.policy_1_monthly_envelope*V.recurring_maintenance_and_it_enabled,V.required_maintenance_and_it_spending));
    V.digital_poct_unit_cost = overrides.digital_poct_unit_cost !== undefined ? overrides.digital_poct_unit_cost : (450000);
    V.digital_rollout_horizon = overrides.digital_rollout_horizon !== undefined ? overrides.digital_rollout_horizon : (24);
    V.required_digital_poct_capex_monthly = overrides.required_digital_poct_capex_monthly !== undefined ? overrides.required_digital_poct_capex_monthly : (safediv(Math.max(0,V.active_multidisciplinary_pc_teams-V.digital_health_and_poct_equipped_teams),V.digital_rollout_horizon)*V.digital_poct_unit_cost);
    V.policy_1_capex_funding_fraction = overrides.policy_1_capex_funding_fraction !== undefined ? overrides.policy_1_capex_funding_fraction : (Math.min(1,safediv(Math.max(0,V.policy_1_monthly_envelope-V.paid_maintenance_and_it_spending),V.required_facility_capex_monthly+V.required_digital_poct_capex_monthly)));
    V.policy_1_facility_capex_spending = overrides.policy_1_facility_capex_spending !== undefined ? overrides.policy_1_facility_capex_spending : (V.required_facility_capex_monthly*V.policy_1_capex_funding_fraction);
    V.commissioning_facility_renovations = overrides.commissioning_facility_renovations !== undefined ? overrides.commissioning_facility_renovations : (V.policy_1_facility_capex_spending/V.facility_renovation_unit_cost);
    V.facility_service_life = overrides.facility_service_life !== undefined ? overrides.facility_service_life : (240);
    V.policy_1_maintenance_adequacy = overrides.policy_1_maintenance_adequacy !== undefined ? overrides.policy_1_maintenance_adequacy : (Math.min(1,safediv(V.paid_maintenance_and_it_spending+V.reference_baht_flow,V.required_maintenance_and_it_spending+V.reference_baht_flow)));
    V.depreciating_modernized_facilities = overrides.depreciating_modernized_facilities !== undefined ? overrides.depreciating_modernized_facilities : ((V.modernized_pc_facilities/V.facility_service_life)*(2.2-1.2*V.policy_1_maintenance_adequacy));
    V.policy_1_digital_poct_capex_spending = overrides.policy_1_digital_poct_capex_spending !== undefined ? overrides.policy_1_digital_poct_capex_spending : (V.required_digital_poct_capex_monthly*V.policy_1_capex_funding_fraction);
    V.deploying_poct_and_digital_systems = overrides.deploying_poct_and_digital_systems !== undefined ? overrides.deploying_poct_and_digital_systems : (V.policy_1_digital_poct_capex_spending/V.digital_poct_unit_cost);
    V.digital_service_life = overrides.digital_service_life !== undefined ? overrides.digital_service_life : (60);
    V.retiring_digital_equipment = overrides.retiring_digital_equipment !== undefined ? overrides.retiring_digital_equipment : ((V.digital_health_and_poct_equipped_teams/V.digital_service_life)*(2.0-1.0*V.policy_1_maintenance_adequacy));
    V.team_attrition_hazard = overrides.team_attrition_hazard !== undefined ? overrides.team_attrition_hazard : (0.025/12);
    V.starting_pc_team_recruitment = overrides.starting_pc_team_recruitment !== undefined ? overrides.starting_pc_team_recruitment : (V.active_multidisciplinary_pc_teams*V.team_attrition_hazard+(V.policy_2_recruitment_spending/V.team_onboarding_unit_cost));
    V.team_training_duration = overrides.team_training_duration !== undefined ? overrides.team_training_duration : (12);
    V.deploying_trained_pc_teams = overrides.deploying_trained_pc_teams !== undefined ? overrides.deploying_trained_pc_teams : (V.pc_teams_in_training_pipeline/V.team_training_duration);
    V.unfunded_team_release_time = overrides.unfunded_team_release_time !== undefined ? overrides.unfunded_team_release_time : (6);
    V.attriting_pc_teams = overrides.attriting_pc_teams !== undefined ? overrides.attriting_pc_teams : (V.active_multidisciplinary_pc_teams*V.team_attrition_hazard*(1+0.90*Math.max(0,V.pc_workload_pressure-1.05)*(1-0.70*V.ringfenced_capitation_index))+Math.max(0,Math.max(0,V.active_multidisciplinary_pc_teams-V.baseline_pc_teams)-(V.policy_2_team_salary_spending/V.new_team_monthly_salary_cost))/V.unfunded_team_release_time);
    V.training_cde_educators = overrides.training_cde_educators !== undefined ? overrides.training_cde_educators : (V.policy_3_cde_training_spending/V.cde_training_cost_per_fte);
    V.cde_attrition_hazard = overrides.cde_attrition_hazard !== undefined ? overrides.cde_attrition_hazard : (0.05/12);
    V.cde_allowance_coverage = overrides.cde_allowance_coverage !== undefined ? overrides.cde_allowance_coverage : (Math.min(1,safediv(V.policy_3_cde_allowance_spending+V.reference_baht_flow,Math.max(0,V.prepared_cde_educators-V.baseline_cde_fte)*V.cde_role_allowance_monthly+V.reference_baht_flow)));
    V.attriting_cde_educators = overrides.attriting_cde_educators !== undefined ? overrides.attriting_cde_educators : (Math.max(0,V.prepared_cde_educators-V.baseline_cde_fte)*V.cde_attrition_hazard*(1-0.60*V.cde_allowance_coverage));
    V.target_pc_glycemic_control = overrides.target_pc_glycemic_control !== undefined ? overrides.target_pc_glycemic_control : (Math.min(0.76,0.20+0.22*V.pc_encounter_time_adequacy+0.11*V.poct_equipped_team_share+0.15*V.pc_dsms_coverage+0.10*V.vbp_p4p_quality_index));
    V.glycemic_control_response_time = overrides.glycemic_control_response_time !== undefined ? overrides.glycemic_control_response_time : (6);
    V.improving_pc_glycemic_control = overrides.improving_pc_glycemic_control !== undefined ? overrides.improving_pc_glycemic_control : (Math.max(0,V.target_pc_glycemic_control-V.controlled_glycemic_share_in_pc)/V.glycemic_control_response_time);
    V.eroding_pc_glycemic_control = overrides.eroding_pc_glycemic_control !== undefined ? overrides.eroding_pc_glycemic_control : (Math.max(0,V.controlled_glycemic_share_in_pc-V.target_pc_glycemic_control)/V.glycemic_control_response_time);
    V.target_hospital_glycemic_control = overrides.target_hospital_glycemic_control !== undefined ? overrides.target_hospital_glycemic_control : (Math.min(0.72,0.30+0.08*V.hospital_opd_adequacy+0.14*V.vbp_p4p_quality_index+0.06*V.cross_setting_care_integration));
    V.improving_hospital_glycemic_control = overrides.improving_hospital_glycemic_control !== undefined ? overrides.improving_hospital_glycemic_control : (Math.max(0,V.target_hospital_glycemic_control-V.controlled_glycemic_share_in_hospital_opd)/V.glycemic_control_response_time);
    V.eroding_hospital_glycemic_control = overrides.eroding_hospital_glycemic_control !== undefined ? overrides.eroding_hospital_glycemic_control : (Math.max(0,V.controlled_glycemic_share_in_hospital_opd-V.target_hospital_glycemic_control)/V.glycemic_control_response_time);
    V.modernized_clinic_share = overrides.modernized_clinic_share !== undefined ? overrides.modernized_clinic_share : (Math.min(1,Math.max(0,safediv(V.modernized_pc_facilities,V.active_multidisciplinary_pc_teams))));
    V.target_patient_trust = overrides.target_patient_trust !== undefined ? overrides.target_patient_trust : (Math.min(0.92,0.22+0.18*V.modernized_clinic_share+0.16*V.poct_equipped_team_share+0.22*V.pc_encounter_time_adequacy+0.16*V.controlled_glycemic_share_in_pc));
    V.trust_building_time = overrides.trust_building_time !== undefined ? overrides.trust_building_time : (12);
    V.building_patient_trust = overrides.building_patient_trust !== undefined ? overrides.building_patient_trust : (Math.max(0,V.target_patient_trust-V.patient_trust_in_primary_care)/V.trust_building_time);
    V.trust_erosion_time = overrides.trust_erosion_time !== undefined ? overrides.trust_erosion_time : (8);
    V.eroding_patient_trust = overrides.eroding_patient_trust !== undefined ? overrides.eroding_patient_trust : (Math.max(0,V.patient_trust_in_primary_care-V.target_patient_trust)/V.trust_erosion_time);
    V.perceived_non_phc_value_advantage = overrides.perceived_non_phc_value_advantage !== undefined ? overrides.perceived_non_phc_value_advantage : (Math.max(0,(0.34+0.42*V.controlled_glycemic_share_in_hospital_opd+0.22*V.hospital_opd_adequacy)-V.patient_trust_in_primary_care));
    V.target_first_contact_commitment = overrides.target_first_contact_commitment !== undefined ? overrides.target_first_contact_commitment : (Math.min(0.92,Math.max(0.18,0.24+0.62*V.patient_trust_in_primary_care+0.14*V.workforce_expansion_progress-0.35*V.perceived_non_phc_value_advantage)));
    V.first_contact_building_time = overrides.first_contact_building_time !== undefined ? overrides.first_contact_building_time : (15);
    V.building_first_contact_commitment = overrides.building_first_contact_commitment !== undefined ? overrides.building_first_contact_commitment : (Math.max(0,V.target_first_contact_commitment-V.first_contact_commitment_to_pc)/V.first_contact_building_time);
    V.first_contact_erosion_time = overrides.first_contact_erosion_time !== undefined ? overrides.first_contact_erosion_time : (10);
    V.eroding_first_contact_commitment = overrides.eroding_first_contact_commitment !== undefined ? overrides.eroding_first_contact_commitment : (Math.max(0,V.first_contact_commitment_to_pc-V.target_first_contact_commitment)/V.first_contact_erosion_time);
    V.target_provider_trust = overrides.target_provider_trust !== undefined ? overrides.target_provider_trust : (Math.min(0.92,0.12+0.38*V.controlled_glycemic_share_in_pc+0.28*V.pc_clinical_capability+0.22*V.poct_equipped_team_share));
    V.provider_trust_building_time = overrides.provider_trust_building_time !== undefined ? overrides.provider_trust_building_time : (18);
    V.building_provider_trust = overrides.building_provider_trust !== undefined ? overrides.building_provider_trust : (Math.max(0,V.target_provider_trust-V.provider_trust_in_primary_care)/V.provider_trust_building_time);
    V.provider_trust_erosion_time = overrides.provider_trust_erosion_time !== undefined ? overrides.provider_trust_erosion_time : (9);
    V.eroding_provider_trust = overrides.eroding_provider_trust !== undefined ? overrides.eroding_provider_trust : (Math.max(0,V.provider_trust_in_primary_care-V.target_provider_trust)/V.provider_trust_erosion_time);
    V.target_cross_setting_integration = overrides.target_cross_setting_integration !== undefined ? overrides.target_cross_setting_integration : (Math.min(0.92,0.14+0.14*V.poct_equipped_team_share+0.14*V.pc_encounter_time_adequacy+0.32*V.vbp_p4p_quality_index+0.20*V.vbp_p4p_quality_index*(0.5*V.poct_equipped_team_share+0.5*V.workforce_expansion_progress)));
    V.integration_building_time = overrides.integration_building_time !== undefined ? overrides.integration_building_time : (15);
    V.building_cross_setting_integration = overrides.building_cross_setting_integration !== undefined ? overrides.building_cross_setting_integration : (Math.max(0,V.target_cross_setting_integration-V.cross_setting_care_integration)/V.integration_building_time);
    V.integration_erosion_time = overrides.integration_erosion_time !== undefined ? overrides.integration_erosion_time : (24);
    V.eroding_cross_setting_integration = overrides.eroding_cross_setting_integration !== undefined ? overrides.eroding_cross_setting_integration : (Math.max(0,V.cross_setting_care_integration-V.target_cross_setting_integration)/V.integration_erosion_time);
    V.monthly_new_t2dm_onset = overrides.monthly_new_t2dm_onset !== undefined ? overrides.monthly_new_t2dm_onset : (V.developing_t2dm_from_normoglycemia+V.developing_t2dm_from_prediabetes);
    V.accumulating_t2dm_onset = overrides.accumulating_t2dm_onset !== undefined ? overrides.accumulating_t2dm_onset : (V.monthly_new_t2dm_onset);
    V.episode_per_complication_case = overrides.episode_per_complication_case !== undefined ? overrides.episode_per_complication_case : (1);
    V.monthly_complication_episodes_all_settings = overrides.monthly_complication_episodes_all_settings !== undefined ? overrides.monthly_complication_episodes_all_settings : ((V.gross_new_complications_in_pc+V.developing_complications_among_bypassers+V.escalating_undiagnosed_to_specialist)*V.episode_per_complication_case+V.monthly_dka_admissions);
    V.accumulating_all_complications = overrides.accumulating_all_complications !== undefined ? overrides.accumulating_all_complications : (V.monthly_complication_episodes_all_settings);
    V.accumulating_dka_admissions = overrides.accumulating_dka_admissions !== undefined ? overrides.accumulating_dka_admissions : (V.monthly_dka_admissions);
    V.habitual_bypasser_opd_visits_monthly = overrides.habitual_bypasser_opd_visits_monthly !== undefined ? overrides.habitual_bypasser_opd_visits_monthly : (V.habitual_bypassers_uncomplicated_t2dm_in_hospital_opd*V.routine_t2dm_visit_frequency);
    V.direct_bypass_visit_probability = overrides.direct_bypass_visit_probability !== undefined ? overrides.direct_bypass_visit_probability : (Math.min(0.25,Math.max(0.012,0.14*(1.35-0.85*V.first_contact_commitment_to_pc)*(1.15-0.55*V.poct_equipped_team_share))));
    V.episodic_bypassers_in_pc_panel = overrides.episodic_bypassers_in_pc_panel !== undefined ? overrides.episodic_bypassers_in_pc_panel : (V.appropriate_pc_panel_uncomplicated_t2dm*V.direct_bypass_visit_probability);
    V.episodic_direct_bypass_visits = overrides.episodic_direct_bypass_visits !== undefined ? overrides.episodic_direct_bypass_visits : (V.episodic_bypassers_in_pc_panel*V.routine_t2dm_visit_frequency);
    V.monthly_hospital_bypass_visits = overrides.monthly_hospital_bypass_visits !== undefined ? overrides.monthly_hospital_bypass_visits : (V.habitual_bypasser_opd_visits_monthly+V.episodic_direct_bypass_visits);
    V.accumulating_bypass_visits = overrides.accumulating_bypass_visits !== undefined ? overrides.accumulating_bypass_visits : (V.monthly_hospital_bypass_visits);
    V.policy_3_actual_spending_monthly = overrides.policy_3_actual_spending_monthly !== undefined ? overrides.policy_3_actual_spending_monthly : (V.policy_3_cde_allowance_spending+V.policy_3_cde_training_spending+V.policy_3_backfill_spending+Math.min(V.bundled_dsms_and_dpp_tariff_pool,V.protected_cde_counseling_fte*(V.cde_dpp_panel_capacity*V.dpp_monthly_tariff_per_person*0.5+V.cde_dsms_panel_capacity*V.dsms_monthly_tariff_per_person*0.5)));
    V.policy_1_actual_spending_monthly = overrides.policy_1_actual_spending_monthly !== undefined ? overrides.policy_1_actual_spending_monthly : (V.paid_maintenance_and_it_spending+V.policy_1_facility_capex_spending+V.policy_1_digital_poct_capex_spending);
    V.policy_2_actual_spending_monthly = overrides.policy_2_actual_spending_monthly !== undefined ? overrides.policy_2_actual_spending_monthly : (V.policy_2_team_salary_spending+V.policy_2_recruitment_spending+V.ringfenced_capitation_spending);
    V.primary_care_specific_investment_monthly = overrides.primary_care_specific_investment_monthly !== undefined ? overrides.primary_care_specific_investment_monthly : (V.policy_1_actual_spending_monthly+V.policy_2_actual_spending_monthly+V.policy_3_actual_spending_monthly+0.55*V.policy_4_monthly_disbursement);
    V.pc_complex_visit_cost = overrides.pc_complex_visit_cost !== undefined ? overrides.pc_complex_visit_cost : (550);
    V.pc_routine_visit_cost = overrides.pc_routine_visit_cost !== undefined ? overrides.pc_routine_visit_cost : (380);
    V.baseline_pc_service_cost_monthly = overrides.baseline_pc_service_cost_monthly !== undefined ? overrides.baseline_pc_service_cost_monthly : (V.appropriate_pc_panel_uncomplicated_t2dm*V.routine_t2dm_visit_frequency*V.pc_routine_visit_cost+V.complex_t2dm_co_managed_in_primary_care*V.complex_pc_visit_frequency*V.pc_complex_visit_cost);
    V.primary_care_total_expenditure_monthly = overrides.primary_care_total_expenditure_monthly !== undefined ? overrides.primary_care_total_expenditure_monthly : (V.baseline_pc_service_cost_monthly+V.primary_care_specific_investment_monthly);
    V.other_acute_admission_cost = overrides.other_acute_admission_cost !== undefined ? overrides.other_acute_admission_cost : (20500);
    V.dka_admission_cost = overrides.dka_admission_cost !== undefined ? overrides.dka_admission_cost : (32000);
    V.acute_adm_hazard_uncontrolled_opd = overrides.acute_adm_hazard_uncontrolled_opd !== undefined ? overrides.acute_adm_hazard_uncontrolled_opd : (0.020/12);
    V.acute_adm_hazard_complex_pc = overrides.acute_adm_hazard_complex_pc !== undefined ? overrides.acute_adm_hazard_complex_pc : (0.042/12);
    V.acute_adm_hazard_specialist = overrides.acute_adm_hazard_specialist !== undefined ? overrides.acute_adm_hazard_specialist : (0.080/12);
    V.acute_adm_hazard_uncontrolled_pc = overrides.acute_adm_hazard_uncontrolled_pc !== undefined ? overrides.acute_adm_hazard_uncontrolled_pc : (0.016/12);
    V.other_avoidable_acute_admissions_and_readmissions = overrides.other_avoidable_acute_admissions_and_readmissions !== undefined ? overrides.other_avoidable_acute_admissions_and_readmissions : (V.appropriate_pc_panel_uncomplicated_t2dm*(1-V.controlled_glycemic_share_in_pc)*V.acute_adm_hazard_uncontrolled_pc*(1-0.25*V.pc_clinical_capability)+V.habitual_bypassers_uncomplicated_t2dm_in_hospital_opd*(1-V.controlled_glycemic_share_in_hospital_opd)*V.acute_adm_hazard_uncontrolled_opd*(1-0.16*V.vbp_p4p_quality_index)+(V.complex_t2dm_co_managed_in_primary_care*V.acute_adm_hazard_complex_pc+V.appropriate_specialist_care_complex_t2dm_and_esrd*V.acute_adm_hazard_specialist)*(1-0.30*V.cross_setting_care_integration));
    V.hospital_dka_and_acute_admission_cost_monthly = overrides.hospital_dka_and_acute_admission_cost_monthly !== undefined ? overrides.hospital_dka_and_acute_admission_cost_monthly : (V.monthly_dka_admissions*V.dka_admission_cost+V.other_avoidable_acute_admissions_and_readmissions*V.other_acute_admission_cost);
    V.cross_setting_system_alignment_spending_monthly = overrides.cross_setting_system_alignment_spending_monthly !== undefined ? overrides.cross_setting_system_alignment_spending_monthly : (0.45*V.policy_4_monthly_disbursement);
    V.esrd_monthly_dialysis_cost = overrides.esrd_monthly_dialysis_cost !== undefined ? overrides.esrd_monthly_dialysis_cost : (16500);
    V.specialist_opd_monthly_cost = overrides.specialist_opd_monthly_cost !== undefined ? overrides.specialist_opd_monthly_cost : (0.65*1650);
    V.esrd_patients_in_specialist_care = overrides.esrd_patients_in_specialist_care !== undefined ? overrides.esrd_patients_in_specialist_care : (V.appropriate_specialist_care_complex_t2dm_and_esrd*0.145*(1-0.30*(0.45*V.poct_equipped_team_share+0.55*V.cross_setting_care_integration)));
    V.hospital_specialist_and_esrd_cost_monthly = overrides.hospital_specialist_and_esrd_cost_monthly !== undefined ? overrides.hospital_specialist_and_esrd_cost_monthly : (V.esrd_patients_in_specialist_care*V.esrd_monthly_dialysis_cost+(V.appropriate_specialist_care_complex_t2dm_and_esrd-V.esrd_patients_in_specialist_care)*V.specialist_opd_monthly_cost);
    V.hospital_bypass_visit_cost = overrides.hospital_bypass_visit_cost !== undefined ? overrides.hospital_bypass_visit_cost : (1150);
    V.hospital_bypass_opd_cost_monthly = overrides.hospital_bypass_opd_cost_monthly !== undefined ? overrides.hospital_bypass_opd_cost_monthly : (V.monthly_hospital_bypass_visits*V.hospital_bypass_visit_cost);
    V.hospital_total_expenditure_monthly = overrides.hospital_total_expenditure_monthly !== undefined ? overrides.hospital_total_expenditure_monthly : (V.hospital_bypass_opd_cost_monthly+V.hospital_dka_and_acute_admission_cost_monthly+V.hospital_specialist_and_esrd_cost_monthly+V.cross_setting_system_alignment_spending_monthly);
    V.total_monthly_t2dm_expenditure = overrides.total_monthly_t2dm_expenditure !== undefined ? overrides.total_monthly_t2dm_expenditure : (V.primary_care_total_expenditure_monthly+V.hospital_total_expenditure_monthly);
    V.annual_discount_rate = overrides.annual_discount_rate !== undefined ? overrides.annual_discount_rate : (0.03);
    V.discount_factor = overrides.discount_factor !== undefined ? overrides.discount_factor : (Math.exp(-safediv(V.annual_discount_rate,V.months_per_year)*TIME));
    V.accumulating_discounted_expenditure = overrides.accumulating_discounted_expenditure !== undefined ? overrides.accumulating_discounted_expenditure : (V.total_monthly_t2dm_expenditure*V.discount_factor);
    V.qaly_rate_per_person_month = overrides.qaly_rate_per_person_month !== undefined ? overrides.qaly_rate_per_person_month : (1/12);
    V.monthly_cohort_qalys = overrides.monthly_cohort_qalys !== undefined ? overrides.monthly_cohort_qalys : ((V.normoglycemic_adults_35_plus*0.929+V.adults_with_prediabetes_ifg*0.905+(V.undiagnosed_t2dm+V.appropriate_pc_panel_uncomplicated_t2dm+V.habitual_bypassers_uncomplicated_t2dm_in_hospital_opd)*0.852+V.complex_t2dm_co_managed_in_primary_care*0.740+(V.appropriate_specialist_care_complex_t2dm_and_esrd-V.esrd_patients_in_specialist_care)*0.700+V.esrd_patients_in_specialist_care*0.560)*V.qaly_rate_per_person_month);
    V.accumulating_discounted_qalys = overrides.accumulating_discounted_qalys !== undefined ? overrides.accumulating_discounted_qalys : (V.monthly_cohort_qalys*V.discount_factor);
    V.excess_expenditure_from_bypassing_monthly = overrides.excess_expenditure_from_bypassing_monthly !== undefined ? overrides.excess_expenditure_from_bypassing_monthly : (V.monthly_hospital_bypass_visits*(V.hospital_bypass_visit_cost-V.pc_routine_visit_cost));
    V.accumulating_discounted_bypass_excess = overrides.accumulating_discounted_bypass_excess !== undefined ? overrides.accumulating_discounted_bypass_excess : (V.excess_expenditure_from_bypassing_monthly*V.discount_factor);
    V.adults_without_diabetes = overrides.adults_without_diabetes !== undefined ? overrides.adults_without_diabetes : (V.normoglycemic_adults_35_plus+V.adults_with_prediabetes_ifg);
    V.total_t2dm_population = overrides.total_t2dm_population !== undefined ? overrides.total_t2dm_population : (V.undiagnosed_t2dm+V.appropriate_pc_panel_uncomplicated_t2dm+V.habitual_bypassers_uncomplicated_t2dm_in_hospital_opd+V.complex_t2dm_co_managed_in_primary_care+V.appropriate_specialist_care_complex_t2dm_and_esrd);
    V.living_adults_35_plus = overrides.living_adults_35_plus !== undefined ? overrides.living_adults_35_plus : (V.adults_without_diabetes+V.total_t2dm_population);
    V.annual_t2dm_onset_rate_per_1000_at_risk = overrides.annual_t2dm_onset_rate_per_1000_at_risk !== undefined ? overrides.annual_t2dm_onset_rate_per_1000_at_risk : (safediv(V.monthly_new_t2dm_onset*V.months_per_year*1000,V.adults_without_diabetes));
    V.total_active_bypasser_patients = overrides.total_active_bypasser_patients !== undefined ? overrides.total_active_bypasser_patients : (V.habitual_bypassers_uncomplicated_t2dm_in_hospital_opd+V.episodic_bypassers_in_pc_panel);
    V.pc_complication_rate_per_1000_per_year = overrides.pc_complication_rate_per_1000_per_year !== undefined ? overrides.pc_complication_rate_per_1000_per_year : (safediv(V.gross_new_complications_in_pc*V.months_per_year*1000,V.appropriate_pc_panel_uncomplicated_t2dm));
    V.thai_hta_wtp_per_qaly = overrides.thai_hta_wtp_per_qaly !== undefined ? overrides.thai_hta_wtp_per_qaly : (160000);
    V.billion_baht_scale = overrides.billion_baht_scale !== undefined ? overrides.billion_baht_scale : (1000000000);
    V.bau_reference_pv_expenditure = overrides.bau_reference_pv_expenditure !== undefined ? overrides.bau_reference_pv_expenditure : (1879598718970.21);
    V.bau_reference_pv_qalys = overrides.bau_reference_pv_qalys !== undefined ? overrides.bau_reference_pv_qalys : (882242299.98);
    V.net_pv_fiscal_savings_vs_bau_billion_baht = overrides.net_pv_fiscal_savings_vs_bau_billion_baht !== undefined ? overrides.net_pv_fiscal_savings_vs_bau_billion_baht : (safediv(V.bau_reference_pv_expenditure-V.pv_total_health_system_expenditure,V.billion_baht_scale));
    V.net_monetary_benefit_billion_baht = overrides.net_monetary_benefit_billion_baht !== undefined ? overrides.net_monetary_benefit_billion_baht : (safediv((V.pv_cohort_qalys-V.bau_reference_pv_qalys)*V.thai_hta_wtp_per_qaly+(V.bau_reference_pv_expenditure-V.pv_total_health_system_expenditure),V.billion_baht_scale));
    V.bau_reference_pv_excess_bypass_cost = overrides.bau_reference_pv_excess_bypass_cost !== undefined ? overrides.bau_reference_pv_excess_bypass_cost : (204653699867.18);
    V.pv_bypass_cost_savings_billion_baht = overrides.pv_bypass_cost_savings_billion_baht !== undefined ? overrides.pv_bypass_cost_savings_billion_baht : (safediv(V.bau_reference_pv_excess_bypass_cost-V.pv_excess_bypass_expenditure,V.billion_baht_scale));
  }

  evalAuxAndFlows();
  Object.assign(I, V);
  const series = [];
  series.push({ t: 0, year: 2026, ...V });

  for (let step = 1; step <= nSteps; step++) {
    for (const st of STOCKS_SPEC) {
      let net = 0.0;
      for (const inf of st.inflows) net += V[inf];
      for (const outf of st.outflows) net -= V[outf];
      let nxt = V[st.id] + net * DT;
      if (st.nonNeg && nxt < 0.0) nxt = 0.0;
      V[st.id] = nxt;
    }
    TIME = step * DT;
    evalAuxAndFlows();
    if (step % saveEverySteps === 0) {
      series.push({ t: TIME, year: 2026 + TIME / 12.0, ...V });
    }
  }
  return series;
}

// Fast Coordinate-Ascent Portfolio Optimizer (matching Stella Powell objective)
export function optimizePortfolio(totalAnnualCapBaht = 12e9, objective = 'nmb', extraOverrides = {}) {
  let bestAlloc = [1.4e9, 4.0e9, 3.6e9, 3.0e9];
  const scale0 = totalAnnualCapBaht / 12e9;
  bestAlloc = bestAlloc.map(v => Math.round((v * scale0) / 1e8) * 1e8);
  const sum0 = bestAlloc.reduce((a, b) => a + b, 0);
  bestAlloc[1] += (totalAnnualCapBaht - sum0);

  function score(alloc) {
    if (alloc.some(v => v < 0.2e9)) return -1e18;
    const s = simulateStellaModel({
      ...extraOverrides,
      policy_1_modernization_switch: 1, policy_1_annual_budget: alloc[0],
      policy_2_workforce_switch: 1, policy_2_annual_budget: alloc[1],
      policy_3_prevention_and_cde_switch: 1, policy_3_annual_budget: alloc[2],
      policy_4_vbp_switch: 1, policy_4_annual_budget: alloc[3],
    }, 480);
    const last = s[s.length - 1];
    if (objective === 'fiscal') return last.net_pv_fiscal_savings_vs_bau_billion_baht;
    if (objective === 'bypass') return last.pv_bypass_cost_savings_billion_baht - (last.total_active_bypasser_patients / 1e5);
    if (objective === 'clinical') return -(last.annual_t2dm_onset_rate_per_1000_at_risk * 10 + last.pc_complication_rate_per_1000_per_year * 4);
    if (objective === '5goal') {
      const g1 = (6.13 - last.annual_t2dm_onset_rate_per_1000_at_risk) / 6.13;
      const g2 = (25.2 - last.pc_complication_rate_per_1000_per_year) / 25.2;
      const g3 = (3.792e6 - last.total_active_bypasser_patients) / 3.792e6;
      const g4 = last.net_pv_fiscal_savings_vs_bau_billion_baht / 500.0;
      const g5 = last.pv_bypass_cost_savings_billion_baht / 120.0;
      return (g1 + g2 + g3 + g4 + g5) * 200.0 + last.net_monetary_benefit_billion_baht * 0.25;
    }
    return last.net_monetary_benefit_billion_baht;
  }

  let bestVal = score(bestAlloc);
  for (const step of [0.8e9, 0.4e9, 0.2e9]) {
    let improved = true;
    while (improved) {
      improved = false;
      for (let i = 0; i < 4; i++) {
        for (let j = 0; j < 4; j++) {
          if (i === j) continue;
          const cand = [...bestAlloc];
          cand[i] += step;
          cand[j] -= step;
          if (cand[j] < 0.2e9) continue;
          const val = score(cand);
          if (val > bestVal + 1e-6) {
            bestVal = val;
            bestAlloc = cand;
            improved = true;
          }
        }
      }
    }
  }
  return { alloc: bestAlloc, score: bestVal };
}
