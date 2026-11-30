import logging
from datetime import datetime
from pathlib import Path

import pandas as pd
import pytz

from API.auth.enums import AuthType, Environment
from API.clients.eminfra.EMInfraClient import EMInfraClient
from API.clients.eminfra.EMInfraDomain import BestekKoppeling
from UseCases.utils import configure_logger
from utils.date_helpers import format_datetime

BESTEKNUMMER = "VWT/NET/2021/1"
DOEL_EINDDATUM_LOKAAL = datetime(year=2026, month=10, day=27, hour=0, minute=0)
BRUSSELS_TZ = pytz.timezone("Europe/Brussels")
NIEUWE_EINDDATUM = datetime(year=2027, month=4, day=1, hour=0, minute=0)
SCRIPT_DIR = Path(__file__).resolve().parent
INPUT_EXCEL_PATH = SCRIPT_DIR / "assets_VWT_NET_2021_1_verlopen_bestekkoppeling_remote.xlsx"
OUTPUT_EXCEL_PATH = SCRIPT_DIR / "verleng_verlopen_bestekkoppeling_VWT_NET_2021_1_result.xlsx"
SETTINGS_PATH = SCRIPT_DIR.parents[1].parent / "config" / "settings_AWV_applications.json"


def is_doel_einddatum(einddatum_str: str | None, doel_lokaal: datetime = DOEL_EINDDATUM_LOKAAL) -> bool:
    """True als einddatum overeenkomt met de opgegeven lokale (Brussels) datum/tijd, ongeacht zomertijd/wintertijd-offset."""
    if not einddatum_str:
        return False
    einddatum = datetime.fromisoformat(einddatum_str)
    if einddatum.tzinfo is None:
        einddatum = BRUSSELS_TZ.localize(einddatum)
    einddatum_brussels = einddatum.astimezone(BRUSSELS_TZ)
    return einddatum_brussels.replace(tzinfo=None) == doel_lokaal


def verleng_verlopen_bestekkoppelingen(
    client: EMInfraClient,
    df: pd.DataFrame,
    besteknummer: str = BESTEKNUMMER,
    nieuwe_einddatum: datetime = NIEUWE_EINDDATUM,
    output_excel_path: Path = OUTPUT_EXCEL_PATH,
) -> Path:
    """
    Voor alle assets in df: haal alle bestekkoppelingen op en pas enkel de einddatum aan van de
    verlopen koppeling met het opgegeven bestek. Alle koppelingen (ook ongewijzigde) worden
    nadien terug doorgestuurd via de API.
    """
    bestekref = client.bestek_service.get_bestekref(eDelta_besteknummer=besteknummer)
    if bestekref is None:
        raise ValueError(f"Bestekref niet gevonden voor besteknummer '{besteknummer}'.")

    nieuwe_einddatum_str = format_datetime(nieuwe_einddatum)
    resultaten = []

    for counter, df_row in df.iterrows():
        asset_uuid = df_row["uuid"]
        asset = client.asset_service.get_asset_by_uuid(asset_uuid=asset_uuid)
        logging.debug(
            "Processing (%s) asset: %s; naam: %s; assettype: %s",
            counter,
            asset.uuid,
            asset.naam,
            asset.type.uri if asset.type else None,
        )

        bestekkoppelingen: list[BestekKoppeling] = client.bestek_service.get_bestekkoppeling(asset=asset)

        gewijzigde_koppelingen = []
        for koppeling in bestekkoppelingen:
            if (
                koppeling.bestekRef.uuid == bestekref.uuid
                and is_doel_einddatum(koppeling.eindDatum)
            ):
                oude_einddatum = koppeling.eindDatum
                koppeling.eindDatum = nieuwe_einddatum_str
                gewijzigde_koppelingen.append((oude_einddatum, koppeling))

        if not gewijzigde_koppelingen:
            logging.info(
                "Geen bestekkoppeling voor '%s' met einddatum 27/10/2026 00:00 (Europe/Brussels) gevonden bij asset %s (%s); overgeslagen.",
                besteknummer,
                asset.uuid,
                asset.naam,
            )
            continue

        # Stuur alle bestekkoppelingen van de asset terug (ongewijzigde + aangepaste).
        client.bestek_service.change_bestekkoppelingen(asset=asset, bestekkoppelingen=bestekkoppelingen)

        for oude_einddatum, koppeling in gewijzigde_koppelingen:
            resultaten.append(
                {
                    "uuid": asset.uuid,
                    "naam": asset.naam,
                    "besteknummer": besteknummer,
                    "bestekref_uuid": bestekref.uuid,
                    "koppeling_start": koppeling.startDatum,
                    "koppeling_eind_oud": oude_einddatum,
                    "koppeling_eind_nieuw": koppeling.eindDatum,
                    "categorie": koppeling.categorie.value if koppeling.categorie else None,
                    "status": koppeling.status.value if koppeling.status else None,
                    "eminfra_link": f"https://apps.mow.vlaanderen.be/eminfra/assets/{asset.uuid}",
                }
            )
            logging.info(
                "Einddatum aangepast voor asset %s (%s): %s -> %s",
                asset.uuid,
                asset.naam,
                oude_einddatum,
                koppeling.eindDatum,
            )

    df_resultaat = pd.DataFrame(resultaten)
    with pd.ExcelWriter(output_excel_path, mode="w", engine="openpyxl") as writer:
        df_resultaat.to_excel(writer, sheet_name="aangepast", index=False, freeze_panes=(1, 1))
    logging.info("Resultaat weggeschreven naar %s (%s rijen).", output_excel_path, len(df_resultaat))
    return output_excel_path


if __name__ == "__main__":
    configure_logger()
    logging.info(
        "Verlengen bestekkoppeling '%s': enkel aanpassen indien einddatum 27/10/2026 00:00 (Europe/Brussels), nieuwe einddatum %s.",
        BESTEKNUMMER,
        format_datetime(NIEUWE_EINDDATUM),
    )

    eminfra_client = EMInfraClient(
        env=Environment.PRD,
        auth_type=AuthType.JWT,
        settings_path=SETTINGS_PATH,
    )

    logging.info("Assets inlezen uit %s ...", INPUT_EXCEL_PATH)
    df_assets = pd.read_excel(INPUT_EXCEL_PATH, sheet_name="assets", usecols=["uuid"])

    verleng_verlopen_bestekkoppelingen(
        client=eminfra_client,
        df=df_assets,
        besteknummer=BESTEKNUMMER,
        nieuwe_einddatum=NIEUWE_EINDDATUM,
        output_excel_path=OUTPUT_EXCEL_PATH,
    )
