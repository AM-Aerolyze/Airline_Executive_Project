-- ============================================================================
-- AERO-QUANTUM: Executive Airline KPI & Margin Intelligence Queries
-- Target Table: airline_kpi_master (Exported from src/export_bi.py)
-- ============================================================================

-- 1. Executive Block Benchmark: Full-Service Network vs. Low-Cost / Emerging Carriers
SELECT 
    carrier_block,
    fiscal_year,
    COUNT(DISTINCT carrier_code) AS carrier_count,
    ROUND(AVG(Load_Factor_Pct), 2) AS avg_load_factor_pct,
    ROUND(AVG(RASK_Cents), 4) AS avg_rask_cents,
    ROUND(AVG(CASK_Cents), 4) AS avg_cask_cents,
    ROUND(AVG(RASK_CASK_Spread_Cents), 4) AS avg_unit_spread_cents,
    ROUND(AVG(Operating_Margin_Pct), 2) AS avg_operating_margin_pct,
    ROUND(SUM(Operating_Profit_USD) / 1000000000.0, 2) AS total_operating_profit_bn_usd
FROM airline_kpi_master
WHERE license_verified = TRUE
GROUP BY carrier_block, fiscal_year
ORDER BY fiscal_year DESC, avg_operating_margin_pct DESC;


-- 2. Carrier Profitability Ranking & Year-over-Year (YoY) Margin Shift (Window Functions)
SELECT 
    carrier_code,
    carrier_name,
    carrier_block,
    hub_iata,
    fiscal_year,
    Operating_Margin_Pct,
    LAG(Operating_Margin_Pct) OVER (
        PARTITION BY carrier_code ORDER BY fiscal_year
    ) AS prev_year_margin_pct,
    ROUND(
        Operating_Margin_Pct - LAG(Operating_Margin_Pct) OVER (
            PARTITION BY carrier_code ORDER BY fiscal_year
        ), 2
    ) AS yoy_margin_change_pct,
    RANK() OVER (
        PARTITION BY fiscal_year ORDER BY Operating_Margin_Pct DESC
    ) AS annual_profitability_rank
FROM airline_kpi_master
ORDER BY fiscal_year DESC, annual_profitability_rank ASC;


-- 3. Tactical Risk Monitor: Low-Margin & High-Cost Pressure Alerts
SELECT 
    carrier_code,
    carrier_name,
    carrier_block,
    fiscal_year,
    Load_Factor_Pct,
    RASK_Cents,
    CASK_Cents,
    RASK_CASK_Spread_Cents,
    Operating_Margin_Pct,
    Margin_Alert_Flag
FROM airline_kpi_master
WHERE Margin_Alert_Flag <> 'HEALTHY'
   OR RASK_CASK_Spread_Cents < 0.75
ORDER BY Operating_Margin_Pct ASC;


-- 4. Fleet Productivity & Capacity Efficiency by Hub
SELECT 
    hub_iata,
    carrier_name,
    fiscal_year,
    fleet_size,
    ROUND(ASK / 1000000000.0, 2) AS total_ask_billions,
    ROUND(ASK_Per_Aircraft_M, 2) AS ask_per_aircraft_millions,
    ROUND(Operating_Profit_USD / NULLIF(fleet_size, 0) / 1000000.0, 2) AS profit_per_aircraft_m_usd
FROM airline_kpi_master
ORDER BY profit_per_aircraft_m_usd DESC;
