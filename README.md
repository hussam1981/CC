# Customs Clearance Pro

Automated platform for customs clearance. This tool processes PDF invoices and matches them against a master database of customs codes (HS-Codes).

## Features
- Upload master customs codes (Excel or CSV).
- Upload multiple PDF invoices.
- Automated extraction of article numbers and matching with HS-Codes.
- Fallback logic for common parts like STATOR or ROTOR.
- Regex-based freight cost detection (experimental).
- Downloadable Excel file with color-coded status (GREEN: Matched, YELLOW: Suggestion, RED: Not found).

## Installation

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Run the application:
   ```bash
   streamlit run app.py
   ```

## Master File Format
The tool expects the master file (Excel or CSV) to have at least 3 columns in the following order:
1. **HS-Code**: The customs tariff number.
2. **Article Number**: The unique identifier for the part.
3. **Description (DE)**: German description of the part.

## Testing
Run tests using:
```bash
PYTHONPATH=. pytest tests/
```
