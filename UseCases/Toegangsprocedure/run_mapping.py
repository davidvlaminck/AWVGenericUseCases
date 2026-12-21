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

from mapping_functions import apply_asset_mappings, apply_relation_mappings

DAVIE_AANLEVERING = 'DA-2026-XXXXX'
TIMESTAMP = datetime.today().strftime("%Y%m%d-%H%M%S")
BASE_DIR = Path(__file__).parent
SOURCE_FILE = BASE_DIR / "Toegang sites AWV_incl_betrokkenen.xlsx"
TEMPLATE_FILE = BASE_DIR / "Toegangsprocedure_template.xlsx"
OUTPUT_FILE = BASE_DIR / 'out' / f"{DAVIE_AANLEVERING}_{TIMESTAMP}_Toegangsprocedure_output.xlsx"
SOURCE_SHEET = "Toegang sites_betrokkenen"
TARGET_SHEET_ASSET = "imp#Toegangsprocedure"
TARGET_SHEET_RELATIE = "ond#HeeftToegangsprocedure"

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


def get_asset_from_row(row: dict, eminfra_client) -> Optional["AssetDTO"]:
    """
    Retrieve AssetDTO from EMInfra using the UUID from the source row.

    Looks for UUID in: eminfra.assetId.identificator, assetId.identificator
    """
    uuid = row.get("eminfra.assetId.identificator") or row.get("assetId.identificator")
    if not uuid:
        return None
    try:
        return eminfra_client.asset_service.get_asset_by_uuid(asset_uuid=uuid)
    except Exception:
        return None


def write_target_rows(rows: List[Dict[str, Any]], eminfra_client: EMInfraClient) -> None:
    """Write mapped rows to template, preserving formatting."""
    wb = openpyxl.load_workbook(TEMPLATE_FILE)
    ws_toegangsprocedure = wb[TARGET_SHEET_ASSET]
    ws_heeft_toegangsprocedure = wb[TARGET_SHEET_RELATIE]

    # Get target headers from row 1
    target_headers_assets = [cell.value for cell in ws_toegangsprocedure[1]]
    target_headers_relaties = [cell.value for cell in ws_heeft_toegangsprocedure[1]]

    start_row = 2

    # Write each mapped row
    for i, source_row in enumerate(rows):
        # Fetch asset from EMInfra
        asset = get_asset_from_row(source_row, eminfra_client)

        target_row_assets = apply_asset_mappings(source_row, asset, eminfra_client, counter=i+1)
        target_row_relaties = apply_relation_mappings(source_row, asset, eminfra_client, counter=i+1)
        row_num = start_row + i
        
        for col_idx, header in enumerate(target_headers_assets, 1):
            if header in target_row_assets:
                ws_toegangsprocedure.cell(row=row_num, column=col_idx, value=target_row_assets[header])
        for col_idx, header in enumerate(target_headers_relaties, 1):
            if header in target_row_relaties:
                ws_heeft_toegangsprocedure.cell(row=row_num, column=col_idx, value=target_row_relaties[header])

    wb.save(OUTPUT_FILE)
    print(f"Written {len(rows)} rows (assets and relations) to {OUTPUT_FILE}")


def main():
    # Test with first X rows only
    LIMIT = None
    
    print(f"Reading source from {SOURCE_FILE} [{SOURCE_SHEET}] (limit={LIMIT})...")
    source_rows = read_source_rows(limit=LIMIT)
    print(f"Found {len(source_rows)} source rows")
    
    # Initialize EMInfra client - settings file auto-discovered in ./config/ or parent dirs
    print("Initializing EMInfra client (PRD environment, JWT auth)...")
    eminfra_client = EMInfraClient(
        env=Environment.PRD,
        auth_type=AuthType.JWT,
        settings_path="settings_AWV_applications.json"  # Auto-resolved from ./config/ or parent dirs
    )

    print(f"Writing to template {TEMPLATE_FILE} [{TARGET_SHEET_ASSET}|{TARGET_SHEET_RELATIE}]...")
    write_target_rows(source_rows, eminfra_client)

    print("Done!")


if __name__ == "__main__":
    main()