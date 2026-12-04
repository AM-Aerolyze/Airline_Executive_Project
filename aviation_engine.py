def compute_aviation_kpis(records: list[dict]) -> list[dict]:
    """Computes deterministic aviation KPIs using standard 64-bit float math."""
    enriched = []

    for rec in records:
        row = dict(rec)
        seats = float(row["seats_available"])
        dist = float(row["sector_distance_km"])
        pax = float(row["passengers_carried"])
        pax_rev = float(row["passenger_revenue_usd"])
        op_rev = float(row["total_operating_revenue_usd"])
        op_cost = float(row["total_operating_cost_usd"])
        fleet = float(row["fleet_size"])

        ask = seats * dist
        rpk = pax * dist
        op_profit = op_rev - op_cost

        load_factor = (rpk / ask) * 100.0 if ask > 0.0 else 0.0
        pax_yield_cents = (pax_rev / rpk) * 100.0 if rpk > 0.0 else 0.0
        rask_cents = (op_rev / ask) * 100.0 if ask > 0.0 else 0.0
        cask_cents = (op_cost / ask) * 100.0 if ask > 0.0 else 0.0
        spread_cents = rask_cents - cask_cents
        op_margin_pct = (op_profit / op_rev) * 100.0 if op_rev > 0.0 else 0.0
        ask_per_aircraft_m = (ask / fleet) / 1_000_000.0 if fleet > 0.0 else 0.0

        row["ASK"] = round(ask, 2)
        row["RPK"] = round(rpk, 2)
        row["Operating_Profit_USD"] = round(op_profit, 2)
        row["Load_Factor_Pct"] = round(load_factor, 2)
        row["Passenger_Yield_Cents"] = round(pax_yield_cents, 4)
        row["RASK_Cents"] = round(rask_cents, 4)
        row["CASK_Cents"] = round(cask_cents, 4)
        row["RASK_CASK_Spread_Cents"] = round(spread_cents, 4)
        row["Operating_Margin_Pct"] = round(op_margin_pct, 2)
        row["ASK_Per_Aircraft_M"] = round(ask_per_aircraft_m, 2)
        row["Margin_Alert_Flag"] = (
            "ALERT_LOW_MARGIN" if op_margin_pct < 3.0 else "HEALTHY"
        )

        enriched.append(row)

    return sorted(
        enriched,
        key=lambda r: (r["carrier_block"], r["carrier_code"], r["fiscal_year"]),
    )
