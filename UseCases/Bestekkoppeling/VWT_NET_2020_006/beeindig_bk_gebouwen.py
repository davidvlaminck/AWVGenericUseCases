from datetime import datetime
from pathlib import Path

import pandas as pd

from API.clients.eminfra.EMInfraClient import EMInfraClient
from API.auth.enums import AuthType, Environment


END_DATETIME = datetime(2026, 12, 1)
EDELTA_DOSSIERNUMMER = 'VWT/NET/2020/006'

if __name__ == '__main__':
    config_path = Path(__file__).parent.parent / "config" / "settings_AWV_applications.json"
    eminfra_client = EMInfraClient(env=Environment.PRD, auth_type=AuthType.JWT, settings_path=config_path)

    # get bestekref
    bestekref = eminfra_client.bestek_service.get_bestekref(eDelta_dossiernummer=EDELTA_DOSSIERNUMMER)

    # inlezen asset uuid's in een dataframe
    input_excel = Path.home() / "Vlaamse overheid - Office 365/TeamAIM-BIM - AIMData/Data_rapportage/2 Uitvoerende afdelingen/VC/BMI/Gebouw/20261207_1549_Gebouw.xlsx"
    if not input_excel.exists():
        raise FileNotFoundError(f"Input Excel file not found: {input_excel}")
    df_assets = pd.read_excel(
        input_excel,
        sheet_name="assets",
        header=0,
        usecols=["typeURI", "assetId.identificator", "isActief", "toestand", "naam", "naampad", "VWT/NET/2020/006",
                 "VWT/NET/2021/1"]
    )

    # filter dataframe to only include rows where the bestekkoppeling column is not null
    df_assets_filtered = df_assets.dropna(subset=[EDELTA_DOSSIERNUMMER])

    # adjust date bestekkoppeling
    for idx, df_row in df_assets_filtered.iterrows():
        asset_uuid = df_row["assetId.identificator"][0:36]
        eminfra_client.bestek_service.adjust_date_bestekkoppeling_by_uuid(
            asset_uuid=asset_uuid, bestek_ref_uuid=bestekref.uuid, start_datetime=None, end_datetime=END_DATETIME)