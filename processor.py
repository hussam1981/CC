import pdfplumber
import pandas as pd
import io
import re
from openpyxl import Workbook
from openpyxl.styles import PatternFill

def extract_freight(text):
    """
    Extracts freight costs from the given text using regex.
    """
    # Regex to find Freight or Shipping followed by a number (including decimals and thousands separators)
    match = re.search(r"(?:Freight|Shipping|Versandkosten).*?([\d,.]+[\d])", text, re.IGNORECASE)
    if match:
        return match.group(1)
    return None

def match_article(art_no, df_master, desc_with_art):
    """
    Matches an article number against the master database.
    """
    art_no_str = str(art_no).strip()
    if not art_no_str:
        return "", "", "RED", ""

    # Try matching in the master data (assuming column 1 is the match column)
    # Use regex=False to handle literal strings
    match = df_master[df_master.iloc[:, 1].astype(str).str.contains(art_no_str, case=False, na=False, regex=False)]

    status = "RED"
    hs_code = ""
    desc_de = ""
    note = ""

    if not match.empty:
        status = "GREEN"
        hs_code = match.iloc[0, 0]
        desc_de = match.iloc[0, 2]
    elif "STATOR" in desc_with_art.upper() or "ROTOR" in desc_with_art.upper():
        status = "YELLOW"
        hs_code = "8413 91 00 900"
        desc_de = "Teile für Pumpen"
        note = "Vorschlag"

    return hs_code, desc_de, status, note

def parse_pdf_invoice(pdf_file, df_master):
    """
    Parses a single PDF invoice and returns a list of data entries.
    """
    data = []
    invoice_no = pdf_file.name.split('.')[0]

    with pdfplumber.open(pdf_file) as pdf:
        for page in pdf.pages:
            text = page.extract_text() or ""
            freight_cost = extract_freight(text)

            table = page.extract_table()
            if table:
                for row in table[1:]: # Skip header
                    if not row or len(row) < 3: continue

                    qty = row[0]
                    desc_with_art = str(row[2])
                    unit_price = row[3] if len(row) > 3 else ""
                    total_price = row[4] if len(row) > 4 else ""

                    # Extract Art No
                    art_no = desc_with_art.split('-')[-1] if '-' in desc_with_art else desc_with_art

                    hs_code, desc_de, status, note = match_article(art_no, df_master, desc_with_art)

                    data.append({
                        "Invoice": invoice_no,
                        "Qty": qty,
                        "Art Nr": art_no,
                        "Desc EN": desc_with_art,
                        "HS Code": hs_code,
                        "Desc DE": desc_de,
                        "Status": status,
                        "Price": unit_price,
                        "Total": total_price,
                        "Note": note
                    })
    return data

def generate_excel(all_data):
    """
    Generates an Excel workbook from the processed data.
    """
    output = io.BytesIO()
    wb = Workbook()
    ws = wb.active
    ws.append(["Invoice", "Qty", "Article Nr", "Description EN", "HS-Code", "Description DE", "Unit Price", "Total Price", "Note"])

    green_fill = PatternFill(start_color="C6EFCE", end_color="C6EFCE", fill_type="solid")
    red_fill = PatternFill(start_color="FFC7CE", end_color="FFC7CE", fill_type="solid")
    yellow_fill = PatternFill(start_color="FFEB9C", end_color="FFEB9C", fill_type="solid")

    for row_idx, entry in enumerate(all_data, start=2):
        # We exclude 'Status' from the Excel output columns but use it for coloring
        row_values = [
            entry["Invoice"], entry["Qty"], entry["Art Nr"],
            entry["Desc EN"], entry["HS Code"], entry["Desc DE"],
            entry["Price"], entry["Total"], entry["Note"]
        ]
        ws.append(row_values)

        current_fill = None
        if entry['Status'] == "GREEN": current_fill = green_fill
        elif entry['Status'] == "RED": current_fill = red_fill
        elif entry['Status'] == "YELLOW": current_fill = yellow_fill

        if current_fill:
            for col in range(1, 10):
                ws.cell(row=row_idx, column=col).fill = current_fill

    wb.save(output)
    return output.getvalue()
