import csv
import webbrowser
from pathlib import Path


def load_data(csv_path: str) -> list[dict]:
    with open(csv_path, mode="r", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    num_cols = [
        "fiscal_year",
        "Load_Factor_Pct",
        "RASK_Cents",
        "CASK_Cents",
        "RASK_CASK_Spread_Cents",
        "Operating_Margin_Pct",
    ]
    for r in rows:
        for col in num_cols:
            r[col] = int(float(r[col])) if col == "fiscal_year" else float(r[col])
    return rows


def render_dashboard(rows: list[dict], out_file: Path) -> None:
    years = sorted({r["fiscal_year"] for r in rows})
    curr_yr = years[-1]
    prev_yr = years[-2] if len(years) > 1 else curr_yr

    curr = [r for r in rows if r["fiscal_year"] == curr_yr]
    prev = [r for r in rows if r["fiscal_year"] == prev_yr]

    def avg(data: list[dict], key: str) -> float:
        return sum(r[key] for r in data) / len(data) if data else 0.0

    lf_c, lf_p = avg(curr, "Load_Factor_Pct"), avg(prev, "Load_Factor_Pct")
    rk_c, rk_p = avg(curr, "RASK_Cents"), avg(prev, "RASK_Cents")
    ck_c, ck_p = avg(curr, "CASK_Cents"), avg(prev, "CASK_Cents")
    sp_c, sp_p = avg(curr, "RASK_CASK_Spread_Cents"), avg(prev, "RASK_CASK_Spread_Cents")
    mg_c, mg_p = avg(curr, "Operating_Margin_Pct"), avg(prev, "Operating_Margin_Pct")

    leader = max(curr, key=lambda x: x["Operating_Margin_Pct"])
    laggard = min(curr, key=lambda x: x["RASK_CASK_Spread_Cents"])
    headline = (
        f"{leader['carrier_code']} leads portfolio margin at {leader['Operating_Margin_Pct']:.1f}%, "
        f"while {laggard['carrier_code']} shows spread compression ({laggard['RASK_CASK_Spread_Cents']:+.2f}c) requiring yield action."
    )

    def badge(diff: float, unit: str, invert: bool = False) -> str:
        if curr_yr == prev_yr:
            return '<span class="delta flat">Baseline Period</span>'
        good = (diff < 0) if invert else (diff >= 0)
        cls = "up" if good else "down"
        sym = "+" if diff >= 0 else ""
        return f'<span class="delta {cls}">{sym}{diff:.2f}{unit} vs FY{prev_yr}</span>'

    max_sp = max(abs(r["RASK_CASK_Spread_Cents"]) for r in curr) * 1.2 or 1.0
    thresh_pct = 50 + (0.75 / max_sp) * 48
    spread_html = []
    for r in sorted(curr, key=lambda x: x["RASK_CASK_Spread_Cents"], reverse=True):
        val = r["RASK_CASK_Spread_Cents"]
        w = min((abs(val) / max_sp) * 48, 48)
        left = 50.0 if val >= 0 else (50.0 - w)
        b_cls = "b-teal" if val >= 0.75 else ("b-amber" if val >= 0 else "b-red")
        t_cls = "t-good" if val >= 0.75 else "t-bad"
        spread_html.append(
            f'<div class="s-row">'
            f'<div class="s-lbl"><strong>{r["carrier_code"]}</strong><span>{r["carrier_name"]}</span></div>'
            f'<div class="s-trk"><div class="z-ln"></div>'
            f'<div class="t-ln" style="left:{thresh_pct:.1f}%"></div>'
            f'<div class="s-bar {b_cls}" style="left:{left:.1f}%;width:{w:.1f}%"></div></div>'
            f'<div class="s-val {t_cls}">{val:+.2f}c</div></div>'
        )

    max_u = max(max(r["RASK_Cents"], r["CASK_Cents"]) for r in curr) * 1.15 or 1.0
    unit_html = []
    for r in sorted(curr, key=lambda x: x["Operating_Margin_Pct"], reverse=True):
        rw = (r["RASK_Cents"] / max_u) * 100
        cw = (r["CASK_Cents"] / max_u) * 100
        mc = "t-good" if r["Operating_Margin_Pct"] >= 10 else ("t-bad" if r["Operating_Margin_Pct"] < 5 else "t-navy")
        unit_html.append(
            f'<div class="u-row">'
            f'<div class="u-top"><span><strong>{r["carrier_code"]}</strong> | {r["carrier_block"]}</span>'
            f'<span class="{mc}"><strong>{r["Operating_Margin_Pct"]:.1f}%</strong> Margin</span></div>'
            f'<div class="u-bar u-rk" style="width:{rw:.1f}%">RASK {r["RASK_Cents"]:.2f}c</div>'
            f'<div class="u-bar u-ck" style="width:{cw:.1f}%">CASK {r["CASK_Cents"]:.2f}c</div></div>'
        )

    risks = [r for r in rows if r["Margin_Alert_Flag"] != "HEALTHY" or r["RASK_CASK_Spread_Cents"] < 0.75]
    risks.sort(key=lambda x: x["Operating_Margin_Pct"])
    if not risks:
        risks = sorted(rows, key=lambda x: x["Operating_Margin_Pct"])[:5]

    tbl_html = []
    for r in risks[:6]:
        flg = r["Margin_Alert_Flag"]
        crit = "CRITICAL" in flg or "LOSS" in flg or r["Operating_Margin_Pct"] < 3.0
        p_cls = "p-crit" if crit else "p-warn"
        act = "Restructure fare classes & trim low-yield capacity" if crit else "Audit unit cost drivers & enforce minimum spread floor"
        tbl_html.append(
            f'<tr><td><strong>{r["carrier_code"]}</strong></td><td>{r["carrier_name"]}</td>'
            f'<td>{r["carrier_block"]}</td><td>FY{r["fiscal_year"]}</td>'
            f'<td>{r["Load_Factor_Pct"]:.1f}%</td><td class="t-bad"><strong>{r["RASK_CASK_Spread_Cents"]:+.2f}c</strong></td>'
            f'<td><strong>{r["Operating_Margin_Pct"]:.1f}%</strong></td>'
            f'<td><span class="pill {p_cls}">{flg}</span></td><td>{act}</td></tr>'
        )

    css = (
        "*{box-sizing:border-box}body{font-family:'Segoe UI',Arial,sans-serif;background:#E9EEF5;margin:0;padding:20px;color:#1E293B}"
        ".wrap{max-width:1380px;margin:auto;background:#FFF;border-radius:10px;box-shadow:0 10px 28px rgba(11,37,69,.12);padding:26px 32px;border-top:6px solid #0B2545}"
        ".hdr{display:flex;justify-content:space-between;align-items:flex-start;border-bottom:2px solid #0B2545;padding-bottom:14px;margin-bottom:20px}"
        ".hdr h1{margin:0;font-size:21px;color:#0B2545}.hdr p{margin:6px 0 0;font-size:13px;color:#334155}"
        ".chip{background:#F1F5F9;border:1px solid #CBD5E1;color:#0B2545;padding:6px 12px;border-radius:6px;font-size:11.5px;font-weight:700}"
        ".kpis{display:grid;grid-template-columns:repeat(5,1fr);gap:14px;margin-bottom:22px}"
        ".kpi{background:#F8FAFC;border:1px solid #E2E8F0;border-top:3px solid #0B2545;border-radius:8px;padding:14px 16px}"
        ".kpi.warn{border-top-color:#D97706;background:#FFFBEB}"
        ".klbl{font-size:11px;font-weight:700;color:#475569;text-transform:uppercase}"
        ".knum{font-size:26px;font-weight:800;color:#0B2545;margin:6px 0}"
        ".delta{display:inline-block;font-size:11px;font-weight:700;padding:2px 7px;border-radius:4px}"
        ".up{background:#DCFCE7;color:#166534}.down{background:#FEE2E2;color:#991B1B}.flat{background:#E2E8F0;color:#475569}"
        ".mid{display:grid;grid-template-columns:1.15fr 1fr;gap:20px;margin-bottom:22px}"
        ".box{border:1px solid #E2E8F0;border-radius:8px;padding:16px 20px;background:#FFF}"
        ".btitle{font-size:13.5px;font-weight:700;color:#0B2545;margin:0 0 3px}"
        ".bsub{font-size:11.5px;color:#64748B;margin:0 0 14px}"
        ".s-row{display:grid;grid-template-columns:165px 1fr 62px;align-items:center;gap:10px;margin-bottom:10px}"
        ".s-lbl strong{font-size:12px;color:#0B2545;display:block}.s-lbl span{font-size:10.5px;color:#64748B}"
        ".s-trk{position:relative;height:18px;background:#F1F5F9;border-radius:4px}"
        ".z-ln{position:absolute;left:50%;top:0;bottom:0;width:1.5px;background:#64748B}"
        ".t-ln{position:absolute;top:-2px;bottom:-2px;border-left:1.5px dashed #0B2545}"
        ".s-bar{position:absolute;top:3px;height:12px;border-radius:2px}"
        ".b-teal{background:#0D9488}.b-amber{background:#D97706}.b-red{background:#DC2626}"
        ".s-val{font-size:12px;font-weight:700;text-align:right}"
        ".u-row{margin-bottom:10px}.u-top{display:flex;justify-content:space-between;font-size:11.5px;margin-bottom:3px}"
        ".u-bar{height:15px;line-height:15px;font-size:10px;font-weight:600;color:#FFF;padding-left:8px;border-radius:3px;margin-bottom:2px}"
        ".u-rk{background:#0B2545}.u-ck{background:#64748B}"
        ".t-good{color:#0F766E}.t-bad{color:#B91C1C}.t-navy{color:#0B2545}"
        "table{width:100%;border-collapse:collapse;font-size:12px}"
        "th{background:#0B2545;color:#FFF;text-align:left;padding:9px 11px;font-weight:600}"
        "td{padding:8px 11px;border-bottom:1px solid #E2E8F0}tr:nth-child(even){background:#F8FAFC}"
        ".pill{padding:3px 8px;border-radius:4px;font-size:10.5px;font-weight:700}"
        ".p-crit{background:#FEE2E2;color:#991B1B}.p-warn{background:#FEF3C7;color:#92400E}"
    )

    html = (
        f"<!DOCTYPE html><html lang='en'><head><meta charset='UTF-8'>"
        f"<title>Airline Commercial & Revenue Intelligence</title><style>{css}</style></head><body>"
        f"<div class='wrap'><div class='hdr'><div>"
        f"<h1>AIRLINE COMMERCIAL &amp; REVENUE INTELLIGENCE | PORTFOLIO GOVERNANCE</h1>"
        f"<p><strong>Commercial Summary (FY{curr_yr}):</strong> {headline}</p></div>"
        f"<div class='chip'>FY{curr_yr} VALIDATED DATA</div></div>"
        f"<div class='kpis'>"
        f"<div class='kpi'><div class='klbl'>Avg Load Factor</div><div class='knum'>{lf_c:.1f}%</div>{badge(lf_c - lf_p, '%')}</div>"
        f"<div class='kpi'><div class='klbl'>Unit Revenue (RASK)</div><div class='knum'>{rk_c:.2f}c</div>{badge(rk_c - rk_p, 'c')}</div>"
        f"<div class='kpi'><div class='klbl'>Unit Cost (CASK)</div><div class='knum'>{ck_c:.2f}c</div>{badge(ck_c - ck_p, 'c', True)}</div>"
        f"<div class='kpi {'warn' if sp_c < 0.75 else ''}'><div class='klbl'>RASK-CASK Spread</div><div class='knum'>{sp_c:+.2f}c</div>{badge(sp_c - sp_p, 'c')}</div>"
        f"<div class='kpi'><div class='klbl'>Operating Margin</div><div class='knum'>{mg_c:.1f}%</div>{badge(mg_c - mg_p, '%')}</div></div>"
        f"<div class='mid'><div class='box'>"
        f"<div class='btitle'>RASK-CASK Spread vs. +0.75c Profitability Threshold (FY{curr_yr})</div>"
        f"<div class='bsub'>Dashed line marks +0.75c healthy margin buffer; carriers left of threshold require intervention</div>"
        f"{''.join(spread_html)}</div>"
        f"<div class='box'><div class='btitle'>Unit Yield (RASK) vs. Unit Cost (CASK) by Carrier</div>"
        f"<div class='bsub'>Ranked by Operating Margin (%) to isolate yield leaders from cost-heavy carriers</div>"
        f"{''.join(unit_html)}</div></div>"
        f"<div class='box'><div class='btitle' style='color:#991B1B'>Tactical Risk &amp; Margin Intervention Queue</div>"
        f"<div class='bsub'>Actionable priorities for carriers below +0.75c spread or flagged by governance rules</div>"
        f"<table><thead><tr><th>Code</th><th>Carrier</th><th>Block</th><th>Period</th><th>Load Factor</th>"
        f"<th>Net Spread</th><th>Op. Margin</th><th>Risk Status</th><th>Recommended Action</th></tr></thead>"
        f"<tbody>{''.join(tbl_html)}</tbody></table></div></div></body></html>"
    )
    out_file.write_text(html, encoding="utf-8")


if __name__ == "__main__":
    records = load_data("data/validated/airline_kpi_master.csv")
    output = Path("bi_assets/dashboard_preview.html")
    render_dashboard(records, output)
    print(f"[SUCCESS] Dashboard generated -> {output.resolve()}")
    webbrowser.open(output.resolve().as_uri())
