# Adequate Primary Care Financing in Thailand (2026–2066)
**Parsimonious System Dynamics Model (`Stella Architect 1.9.1` `.stmx`) & En-ROADS-Style Interactive Policy Simulator**

- **Live Interactive Web Simulator (Stella XMILE Engine + Rotary Control Knobs):** https://smartwoo.github.io/primary-care-financing-sd/
- **Download Runnable Stella Architect Model (`.stmx`):** [`models/Adequate Primary Care Financing - V64 Sterman Simplified.stmx`](./models/Adequate%20Primary%20Care%20Financing%20-%20V64%20Sterman%20Simplified.stmx)

## Highlights
1. **Exact Stella XMILE 1.0 Mathematical Parity (`DT = 0.25` Months, Euler Integration, 2026–2066):**
   - `js/model-engine.js` is mechanically transpiled directly from `Adequate Primary Care Financing - V64 Sterman Simplified.stmx` (`0 Equation Errors`, `0 Unit Warnings` verified in Stella Architect 1.9.1).
2. **Sterman (2000) Visual & Naming Discipline:**
   - **Stocks (`22`)**: Capitalized Title Case (`Normoglycemic Adults 35 Plus`, `Appropriate PC Panel Uncomplicated T2DM`, `Habitual Bypassers Uncomplicated T2DM in Hospital OPD`).
   - **Flows (`51`) & Converters (`175`)**: Strictly lowercase except proper nouns and clinical/institutional acronyms (`T2DM`, `IFG`, `PC`, `OPD`, `POCT`, `CDE`, `DSMS`, `DPP`, `VBP`, `P4P`, `DKA`, `ESRD`, `PV`, `QALYs`, `BAU`, `Thai`, `HTA`, `WTP`, `BE`).
   - **Zero Crossing Connectors & Spacious 260px Sector Gutters:** Geometrically verified (`460` connectors routed with `0` arc intersections).
3. **Explicit Bypasser Taxonomy:**
   - **Stock 5 (`Habitual Bypassers Uncomplicated T2DM in Hospital OPD`)**: 100% pure structural/habitual bypassers (`1.24M` in 2026).
   - **Subset of Stock 4 (`episodic bypassers in PC panel`)**: PC-registered patients making episodic Hospital OPD walk-in visits (`0.26M` in 2026).
   - **Stocks 4, 6, 7**: Explicitly demarcated clinically appropriate non-bypassing care.
4. **En-ROADS-Inspired Rotary Control Knobs & Live Portfolio Optimization:**
   - Coordinated `12.0B baht/year` optimal portfolio (`P1: 1.4B`, `P2: 4.0B`, `P3: 3.6B`, `P4: 3.0B`) yields **`+497.2B baht` 40-year discounted Net Fiscal Savings** and **`+1,634.1B baht` Net Monetary Benefit** at Thailand's `160,000 baht/QALY` HTA threshold.
