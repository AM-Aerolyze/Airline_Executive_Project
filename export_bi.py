import csv
import zipfile
from html import escape
from pathlib import Path
from aviation_engine import compute_aviation_kpis
from governance_gate import load_and_audit_csv


def _col_letter(idx: int) -> str:
    letters = ""
    while idx > 0:
        idx, rem = divmod(idx - 1, 26)
        letters = chr(65 + rem) + letters
    return letters


def write_native_xlsx(rows: list[dict], out_xlsx: Path) -> None:
    """Writes a standard .xlsx Excel file using built-in Python libraries."""
    headers = list(rows[0].keys())
    all_rows = [headers] + [[row[h] for h in headers] for row in rows]

    sheet_rows_xml = []
    for r_idx, row_vals in enumerate(all_rows, start=1):
        cells = []
        for c_idx, val in enumerate(row_vals, start=1):
            ref = f"{_col_letter(c_idx)}{r_idx}"
            if isinstance(val, bool):
                cells.append(f'<c r="{ref}" t="b"><v>{1 if val else 0}</v></c>')
            elif isinstance(val, (int, float)):
                cells.append(f'<c r="{ref}"><v>{val}</v></c>')
            else:
                cells.append(
                    f'<c r="{ref}" t="inlineStr"><is><t>{escape(str(val))}</t></is></c>'
                )
        sheet_rows_xml.append(f'<row r="{r_idx}">{"".join(cells)}</row>')

    sheet_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<worksheet xmlns="http://openxmlformats.org">'
        f'<sheetData>{"".join(sheet_rows_xml)}</sheetData>'
        "</worksheet>"
    )
    content_types = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Types xmlns="http://openxmlformats.org">'
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
        '<Default Extension="xml" ContentType="application/xml"/>'
        '<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>'
        '<Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>'
        "</Types>"
    )
    rels = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://openxmlformats.org">'
        '<Relationship Id="rId1" Type="http://openxmlformats.org" Target="xl/workbook.xml"/>'
        "</Relationships>"
    )
    workbook_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<workbook xmlns="http://openxmlformats.org" '
        'xmlns:r="http://openxmlformats.org">'
        '<sheets><sheet name="Master_KPIs" sheetId="1" r:id="rId1"/></sheets>'
        "</workbook>"
    )
    wb_rels = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://openxmlformats.org">'
        '<Relationship Id="rId1" Type="http://openxmlformats.org/worksheet" Target="worksheets/sheet1.xml"/>'
        "</Relationships>"
    )

    with zipfile.ZipFile(out_xlsx, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", content_types)
        zf.writestr("_rels/.rels", rels)
        zf.writestr("xl/workbook.xml", workbook_xml)
        zf.writestr("xl/_rels/workbook.xml.rels", wb_rels)
        zf.writestr("xl/worksheets/sheet1.xml", sheet_xml)


def run_pipeline() -> None:
    raw_path = Path("data/raw/airline_statutory_baseline.csv")
    out_csv = Path("data/validated/airline_kpi_master.csv")
    out_xlsx = Path("data/validated/airline_kpi_master.xlsx")

    audited_records = load_and_audit_csv(raw_path)
    kpi_records = compute_aviation_kpis(audited_records)

    with out_csv.open(mode="w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(kpi_records[0].keys()))
        writer.writeheader()
        writer.writerows(kpi_records)

    write_native_xlsx(kpi_records, out_xlsx)

    print(f"[SUCCESS] Validated {len(kpi_records)} carrier-year records across 2 blocks.")
    print(f"[EXPORT] Saved CSV  -> {out_csv}")
    print(f"[EXPORT] Saved XLSX -> {out_xlsx}")


if __name__ == "__main__":
    run_pipeline()
