# Airline Commercial & Revenue Intelligence

## Executive Summary
Airlines operating multi-carrier portfolios frequently experience silent margin erosion when unit cost inflation (**CASK**) outpaces passenger and cargo yield (**RASK**) across competitive route blocks. To eliminate delayed manual reporting and unverified spreadsheet calculations, this repository delivers an automated commercial intelligence and governance pipeline across **16 validated carrier-year operating periods**. By enforcing pre-BI financial validation rules and isolating carriers whose **RASK–CASK Spread** falls below the **`+0.75¢` profitability threshold**, leadership gains immediate visibility into margin compression and targeted commercial interventions.

![Airline Commercial & Revenue Intelligence Dashboard](./bi_assets/dashboard_preview.png)

---

## Key Commercial Findings & Strategic Actions
* **Yield-Cost Spread Surveillance (`+0.75¢` Benchmark):** Isolating carriers with a net RASK–CASK spread below `+0.75¢` pinpoints structural margin vulnerability early—distinguishing high-yield network leaders from operators suffering from fare-class dilution or unrecovered fuel and operating costs.
* **Portfolio Margin Dispersion:** Cross-carrier benchmarking reveals sharp operating margin divergence even among carriers maintaining comparable **Load Factors**, proving that volume alone does not protect EBIT performance without disciplined Revenue Booking Design (RBD) floor controls.
* **Prioritized Commercial Intervention Queue:** Automated risk classification (`HEALTHY`, `WATCH`, `CRITICAL`) translates raw telemetry into concrete executive decisions—directing immediate fare-class restructuring and capacity trimming for critical-flag carriers while triggering unit-cost leakage audits for watchlist operators.

---

## Governance & Data Integrity Architecture
To ensure boardroom-ready accuracy, all telemetry passes through an automated three-stage validation and analytics pipeline prior to visualization:

| Layer | Module | Business & Technical Function |
| :--- | :--- | :--- |
| **1. Financial Engine** | `src/aviation_engine.py` | Standardizes core aviation unit economics (**Load Factor %**, **RASK ¢**, **CASK ¢**, **RASK–CASK Spread ¢**, and **Operating Margin %**) across carrier blocks. |
| **2. Governance Gate** | `src/governance_gate.py` | Enforces automated schema, null-value, and boundary checks—blocking corrupted or out-of-range records from entering downstream BI layers. |
| **3. SQL Risk Layer** | `kpi_analysis.sql` | Executes cross-carrier variance queries and isolates sub-threshold spreads (`< +0.75¢`) and non-healthy operating margin flags. |
| **4. Visual Intelligence** | `src/generate_dashboard.py` & `bi_assets/` | Renders high-contrast KPI scorecards, YoY variance deltas, diverging spread benchmarks, and standardized Power BI styling (`executive_bi_theme.json`). |
| **5. Automated QA** | `tests/test_formulas.py` | Runs `pytest` unit test suites to verify mathematical precision across all revenue and cost formulas. |

---

## Repository Structure
```text
Airline_Executive_Project/
├── bi_assets/
│   ├── dashboard_preview.html      # Interactive executive KPI monitor
│   ├── dashboard_preview.png       # High-resolution visual summary
│   └── executive_bi_theme.json     # Standardized Power BI color & typography schema
├── data/
│   └── validated/
│       ├── airline_kpi_master.csv  # Governance-approved BI dataset
│       └── airline_kpi_master.xlsx # Formatted Excel workbook for BI ingestion
├── src/
│   ├── aviation_engine.py          # Core aviation KPI calculation logic
│   ├── export_bi.py                # Automated validation & BI export pipeline
│   ├── generate_dashboard.py       # Executive HTML/CSS visual generator
│   └── governance_gate.py          # Pre-BI data quality & anomaly gate
├── tests/
│   └── test_formulas.py            # Automated unit tests for financial formulas
├── .gitignore                      # Excludes local virtual environments and cache artifacts
├── kpi_analysis.sql                # Analytical SQL views & tactical risk queries
├── README.md                       # Executive documentation & architecture overview
└── requirements.txt                # Reproducible Python environment dependencies
```

---

## Execution & Reproducibility
Run the complete validation, testing, and visualization pipeline locally:

```bash
# 1. Install environment dependencies
pip install -r requirements.txt

# 2. Verify financial & aviation formula integrity
python -m pytest

# 3. Run governance checks and export validated BI datasets
python src/export_bi.py

# 4. Generate the executive visual dashboard
python src/generate_dashboard.py
```
