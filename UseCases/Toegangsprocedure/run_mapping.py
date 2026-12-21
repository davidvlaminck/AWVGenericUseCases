"""
Runner script to apply Toegangsprocedure mappings from source Excel to template.
Uses EMInfraClient to fetch asset data for isActief, geometry, and toestand.
"""

from datetime import datetime
import openpyxl
from pathlib import Path
from typing import Dict, Any, List

from API.clients.eminfra.EMInfraClient import EMInfraClient
from API.auth.enums import AuthType, Environment

from mapping_functions import apply_all_mappings

DAVIE_AANLEVERING = 'DA-2026-XXXXX'
TIMESTAMP = datetime.today().strftime("%Y%m%d")
BASE_DIR = Path(__file__).parent
SOURCE_FILE = BASE_DIR / "Toegang sites AWV_incl_betrokkenen.xlsx"
TEMPLATE_FILE = BASE_DIR / "Toegangsprocedure_template.xlsx"
OUTPUT_FILE = BASE_DIR / f"{DAVIE_AANLEVERING}_{TIMESTAMP}_Toegangsprocedure_output.xlsx"
SOURCE_SHEET = "Toegang sites_betrokkenen"
TARGET_SHEET = "imp#Toegangsprocedure"


def read_source_rows(limit: int = None) -> List[Dict[str, Any]]:
    """Read all data rows from source sheet as list of dicts."""
    wb = openpyxl.load_workbook(SOURCE_FILE, data_only=True)
    ws = wb[SOURCE_SHEET]
    
    # Get headers from row 1
    headers = [cell.value for cell in ws[1]]
    
    rows = []
    for i, row in enumerate(ws.iter_rows(min_row=2, max_row=ws.max_row, values_only=True)):
        if limit and i >= limit:
            break
        row_dict = dict(zip(headers, row))
        # Skip completely empty rows
        if any(v is not None for v in row_dict.values()):
            rows.append(row_dict)
    
    return rows


def write_target_rows(rows: List[Dict[str, Any]], eminfra_client: EMInfraClient) -> None:
    """Write mapped rows to template, preserving formatting."""
    wb = openpyxl.load_workbook(TEMPLATE_FILE)
    ws = wb[TARGET_SHEET]
    
    # Get target headers from row 1
    target_headers = [cell.value for cell in ws[1]]
    
    # Find first empty row (template has dummy data in rows 2-5)
    start_row = 2
    while start_row <= ws.max_row:
        if ws.cell(row=start_row, column=1).value is None:
            break
        start_row += 1
    
    # Write each mapped row
    for i, source_row in enumerate(rows):
        target_row = apply_all_mappings(source_row, eminfra_client, counter=i + 1)
        row_num = start_row + i
        
        for col_idx, header in enumerate(target_headers, 1):
            if header in target_row:
                ws.cell(row=row_num, column=col_idx, value=target_row[header])

        # todo development: break out after 20 iterations
        if i == 20:
            break
    
    wb.save(OUTPUT_FILE)
    print(f"Written {len(rows)} rows to {OUTPUT_FILE}")


def main():
    # Test with first 5 rows only
    LIMIT = 5
    
    print(f"Reading source from {SOURCE_FILE} [{SOURCE_SHEET}] (limit={LIMIT})...")
    source_rows = read_source_rows(limit=LIMIT)
    print(f"Found {len(source_rows)} source rows")
    
    # Initialize EMInfra client - settings file auto-discovered in ./config/ or parent dirs
    print("Initializing EMInfra client (TEI environment, JWT auth)...")
    eminfra_client = EMInfraClient(
        env=Environment.PRD,
        auth_type=AuthType.JWT,
        settings_path="settings_AWV_applications.json"  # Auto-resolved from ./config/ or parent dirs
    )
    
    print(f"Writing to template {TEMPLATE_FILE} [{TARGET_SHEET}]...")
    write_target_rows(source_rows, eminfra_client)
    
    print("Done!")


if __name__ == "__main__":
    main()