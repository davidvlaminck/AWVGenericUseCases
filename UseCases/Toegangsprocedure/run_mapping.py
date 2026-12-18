"""
Runner script to apply Toegangsprocedure mappings from source Excel to template.
"""

import openpyxl
from pathlib import Path
from typing import Dict, Any, List

from mapping_functions import MAPPING_REGISTRY, apply_all_mappings


SOURCE_FILE = Path("Toegang sites AWV_incl_betrokkenen.xlsx")
TEMPLATE_FILE = Path("Toegangsprocedure_template.xlsx")
OUTPUT_FILE = Path("DA-2026-XXXXX_Toegangsprocedure_output.xlsx")
SOURCE_SHEET = "Toegang sites_betrokkenen"
TARGET_SHEET = "imp#Toegangsprocedure"


def read_source_rows() -> List[Dict[str, Any]]:
    """Read all data rows from source sheet as list of dicts."""
    wb = openpyxl.load_workbook(SOURCE_FILE, data_only=True)
    ws = wb[SOURCE_SHEET]
    
    # Get headers from row 1
    headers = [cell.value for cell in ws[1]]
    
    rows = []
    for row in ws.iter_rows(min_row=2, max_row=ws.max_row, values_only=True):
        row_dict = dict(zip(headers, row))
        # Skip completely empty rows
        if any(v is not None for v in row_dict.values()):
            rows.append(row_dict)
    
    return rows


def write_target_rows(rows: List[Dict[str, Any]]) -> None:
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
        target_row = apply_all_mappings(source_row)
        row_num = start_row + i
        
        for col_idx, header in enumerate(target_headers, 1):
            if header in target_row:
                ws.cell(row=row_num, column=col_idx, value=target_row[header])
    
    wb.save(OUTPUT_FILE)
    print(f"Written {len(rows)} rows to {OUTPUT_FILE}")


def main():
    print(f"Reading source from {SOURCE_FILE} [{SOURCE_SHEET}]...")
    source_rows = read_source_rows()
    print(f"Found {len(source_rows)} source rows")
    
    print(f"Writing to template {TEMPLATE_FILE} [{TARGET_SHEET}]...")
    write_target_rows(source_rows)
    
    print("Done!")


if __name__ == "__main__":
    main()