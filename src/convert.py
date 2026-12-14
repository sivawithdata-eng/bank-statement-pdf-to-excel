"""
Bank Statement PDF -> Excel Converter
Author: Sivakumar S

Extracts transaction tables from a bank statement PDF and writes a clean,
formatted Excel file with a Transactions sheet and a Summary sheet.

Usage:
    python src/convert.py <input.pdf> <output.xlsx>
"""
import sys
import pdfplumber
import pandas as pd
from openpyxl import load_workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter

COLUMNS = ["Date", "Description", "Debit", "Credit", "Balance"]


def to_number(value):
    """Convert '1,234.50' -> 1234.5 ; blank -> 0.0"""
    if value is None or str(value).strip() == "":
        return 0.0
    return float(str(value).replace(",", "").strip())


def extract_transactions(pdf_path):
    rows = []
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            for table in page.extract_tables():
                for row in table:
                    if not row or row[0] in (None, "", "Date"):
                        continue  # skip empty rows and repeated headers
                    rows.append(row[:5])
    df = pd.DataFrame(rows, columns=COLUMNS)
    df["Date"] = pd.to_datetime(df["Date"], format="%d-%m-%Y")
    for col in ["Debit", "Credit", "Balance"]:
        df[col] = df[col].apply(to_number)
    df["Description"] = df["Description"].str.strip()
    return df


def build_summary(df):
    monthly = (
        df.assign(Month=df["Date"].dt.strftime("%Y-%m"))
        .groupby("Month")[["Debit", "Credit"]]
        .sum()
        .reset_index()
    )
    monthly["Net"] = monthly["Credit"] - monthly["Debit"]
    return monthly


def format_sheet(ws, money_cols):
    header_fill = PatternFill("solid", fgColor="1F4E79")
    for cell in ws[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal="center")
    for col_idx in range(1, ws.max_column + 1):
        letter = get_column_letter(col_idx)
        width = max(len(str(c.value or "")) for c in ws[letter]) + 3
        ws.column_dimensions[letter].width = min(width, 40)
    for name in money_cols:
        idx = [c.value for c in ws[1]].index(name) + 1
        for cell in ws[get_column_letter(idx)][1:]:
            cell.number_format = "#,##0.00"
    ws.freeze_panes = "A2"


def convert(pdf_path, xlsx_path):
    df = extract_transactions(pdf_path)
    summary = build_summary(df)
    with pd.ExcelWriter(xlsx_path, engine="openpyxl") as writer:
        df.to_excel(writer, sheet_name="Transactions", index=False)
        summary.to_excel(writer, sheet_name="Summary", index=False)

    wb = load_workbook(xlsx_path)
    ws = wb["Transactions"]
    format_sheet(ws, ["Debit", "Credit", "Balance"])
    for cell in ws["A"][1:]:
        cell.number_format = "DD-MM-YYYY"
    format_sheet(wb["Summary"], ["Debit", "Credit", "Net"])
    wb.save(xlsx_path)

    print(f"Extracted {len(df)} transactions")
    print(f"Total Debit : {df['Debit'].sum():,.2f}")
    print(f"Total Credit: {df['Credit'].sum():,.2f}")
    print(f"Saved -> {xlsx_path}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python src/convert.py <input.pdf> <output.xlsx>")
        sys.exit(1)
    convert(sys.argv[1], sys.argv[2])
