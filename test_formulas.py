import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from aviation_engine import compute_aviation_kpis
from governance_gate import load_and_audit_csv


class TestAviationPipeline(unittest.TestCase):
    def test_governance_and_record_count(self):
        raw_path = Path("data/raw/airline_statutory_baseline.csv")
        audited = load_and_audit_csv(raw_path)
        self.assertEqual(len(audited), 16)

    def test_kpi_math_accuracy(self):
        sample = [{
            "carrier_code": "EK",
            "carrier_name": "Emirates",
            "carrier_block": "Block_1_Full_Service_Network",
            "hub_iata": "DXB",
            "fiscal_year": 2024,
            "source_filing_id": "TEST-01",
            "regulatory_body": "Dubai_Gov_Audited_IFRS",
            "license_verified": True,
            "seats_available": 1000.0,
            "sector_distance_km": 5000.0,
            "passengers_carried": 800.0,
            "passenger_revenue_usd": 400000.0,
            "total_operating_revenue_usd": 500000.0,
            "total_operating_cost_usd": 450000.0,
            "fleet_size": 10,
        }]
        res = compute_aviation_kpis(sample)[0]
        self.assertEqual(res["ASK"], 5_000_000.0)
        self.assertEqual(res["RPK"], 4_000_000.0)
        self.assertEqual(res["Load_Factor_Pct"], 80.0)
        self.assertEqual(res["Passenger_Yield_Cents"], 10.0)
        self.assertEqual(res["RASK_Cents"], 10.0)
        self.assertEqual(res["CASK_Cents"], 9.0)
        self.assertEqual(res["Operating_Margin_Pct"], 10.0)
        self.assertEqual(res["Margin_Alert_Flag"], "HEALTHY")

    def test_low_margin_tactical_orange_alert(self):
        sample = [{
            "carrier_code": "RX",
            "carrier_name": "Riyadh Air",
            "carrier_block": "Block_2_LCC_and_Emerging",
            "hub_iata": "RUH",
            "fiscal_year": 2024,
            "source_filing_id": "TEST-02",
            "regulatory_body": "Saudi_GACA_PIF_Filing",
            "license_verified": True,
            "seats_available": 1000.0,
            "sector_distance_km": 2000.0,
            "passengers_carried": 700.0,
            "passenger_revenue_usd": 140000.0,
            "total_operating_revenue_usd": 150000.0,
            "total_operating_cost_usd": 180000.0,
            "fleet_size": 5,
        }]
        res = compute_aviation_kpis(sample)[0]
        self.assertEqual(res["Margin_Alert_Flag"], "ALERT_LOW_MARGIN")


if __name__ == "__main__":
    unittest.main()
