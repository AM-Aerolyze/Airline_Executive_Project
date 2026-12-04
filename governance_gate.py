import csv
from pathlib import Path

ALLOWED_REGULATORY_BODIES = {
    "Dubai_Gov_Audited_IFRS",
    "Qatar_Gov_Audited_IFRS",
    "ADQ_Audited_IFRS",
    "BaFin_ESEF_IFRS",
    "AMF_France_IFRS",
    "US_DOT_BTS_Form41",
    "Saudi_GACA_PIF_Filing",
}


def load_and_audit_csv(raw_path: Path) -> list[dict]:
    """Enforces CIPSEA/ICAO governance gates and strict float/int schema."""
    audited_rows = []
    dropped_count = 0

    with raw_path.open(mode="r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            license_ok = str(row.get("license_verified", "")).strip().lower() == "true"
            filing_id = str(row.get("source_filing_id", "")).strip()
            reg_body = str(row.get("regulatory_body", "")).strip()

            if not (license_ok and filing_id and reg_body in ALLOWED_REGULATORY_BODIES):
                dropped_count += 1
                continue

            audited_rows.append({
                "carrier_code": str(row["carrier_code"]).strip(),
                "carrier_name": str(row["carrier_name"]).strip(),
                "carrier_block": str(row["carrier_block"]).strip(),
                "hub_iata": str(row["hub_iata"]).strip(),
                "fiscal_year": int(row["fiscal_year"]),
                "source_filing_id": filing_id,
                "regulatory_body": reg_body,
                "license_verified": True,
                "seats_available": float(row["seats_available"]),
                "sector_distance_km": float(row["sector_distance_km"]),
                "passengers_carried": float(row["passengers_carried"]),
                "passenger_revenue_usd": float(row["passenger_revenue_usd"]),
                "total_operating_revenue_usd": float(row["total_operating_revenue_usd"]),
                "total_operating_cost_usd": float(row["total_operating_cost_usd"]),
                "fleet_size": int(row["fleet_size"]),
            })

    if dropped_count > 0:
        print(f"[GOVERNANCE ALERT] Dropped {dropped_count} unverified rows.")

    return audited_rows
