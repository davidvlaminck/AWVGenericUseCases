import os
from datetime import datetime
from pathlib import Path

import pandas as pd

from API import AWVAppAuthenticator
from API.clients.eminfra.EMInfraClient import EMInfraClient
from API.auth.enums import AuthType, Environment
from API.clients.eminfra.EMInfraDomain import BestekKoppeling, BestekKoppelingStatusEnum, BestekCategorieEnum, QueryDTO, \
    PagingModeEnum, SelectionDTO, ExpressionDTO, TermDTO, OperatorEnum
from API.clients.eminfra.query_dto_helpers import BestekkoppelingSpec
from UseCases.utils import load_settings_path
from utils.date_helpers import format_datetime


if __name__ == '__main__':
    config_path = Path(__file__).parent.parent / "config" / "settings_AWV_applications.json"
    eminfra_client = EMInfraClient(env=Environment.PRD, auth_type=AuthType.JWT, settings_path=config_path)

    # get bestekkoppeling
    dummy_asset_uuid = '000d450f-157a-42b6-acb2-a303a3226110'
    bestekkoppelingen = eminfra_client.bestek_service.get_bestekkoppeling_by_uuid(asset_uuid=dummy_asset_uuid)

    # get bestekref
    dummy_eDelta_dossiernummer = 'VWT/CEW/2020/009-2'
    bestekref = eminfra_client.bestek_service.get_bestekref(eDelta_dossiernummer=dummy_eDelta_dossiernummer)

    # change bestekkoppelingen
    dummy_asset_uuid = '000d450f-157a-42b6-acb2-a303a3226110'
    dummy_bestekkoppelingen = eminfra_client.bestek_service.get_bestekkoppeling_by_uuid(asset_uuid=dummy_asset_uuid)
    eminfra_client.bestek_service.change_bestekkoppelingen_by_uuid(
        asset_uuid=dummy_asset_uuid, bestekkoppelingen=dummy_bestekkoppelingen)

    # adjust date bestekkoppeling
    dummy_asset_uuid = '000d450f-157a-42b6-acb2-a303a3226110'
    dummy_bestekref = eminfra_client.bestek_service.get_bestekref(eDelta_dossiernummer='VWT/CEW/2020/009-2')
    eminfra_client.bestek_service.adjust_date_bestekkoppeling_by_uuid(
        asset_uuid=dummy_asset_uuid, bestek_ref_uuid=dummy_bestekref.uuid,
        start_datetime=datetime(2020, 1, 1), end_datetime=datetime(2020, 12, 31))

    # add bestekkoppeling
    dummy_asset_uuid = '000d450f-157a-42b6-acb2-a303a3226110'
    dummy_bestekkoppeling_spec = BestekkoppelingSpec(
        eDelta_besteknummer = None,
        eDelta_dossiernummer = 'VWT/CEW/2020/009-2',
        start_datetime = datetime.now(),
        end_datetime = None,
        categorie = BestekCategorieEnum.WERKBESTEK,
        insert_index = 0
    )
    eminfra_client.bestek_service.add_bestekkoppeling_by_uuid(asset_uuid=dummy_asset_uuid, spec=dummy_bestekkoppeling_spec)

    # beëindig bestekkoppeling
    eminfra_client.bestek_service.end_bestekkoppeling_by_uuid(asset_uuid=dummy_asset_uuid, bestek_ref_uuid=bestekref.uuid)

    # replace bestekkoppeling
    dummy_bestekkoppeling_spec_old = BestekkoppelingSpec(
        eDelta_besteknummer = None,
        eDelta_dossiernummer = 'VWT/CEW/2020/009-2',
        start_datetime = datetime.now(),
        end_datetime = None,
        categorie = BestekCategorieEnum.WERKBESTEK,
        insert_index = 1
    )
    dummy_bestekkoppeling_spec_new = BestekkoppelingSpec(
        eDelta_besteknummer = None,
        eDelta_dossiernummer = 'AWV/VW/2024/1_P2',
        start_datetime = datetime.now(),
        end_datetime = None,
        categorie = BestekCategorieEnum.WERKBESTEK,
        insert_index = 0
    )
    eminfra_client.bestek_service.replace_bestekkoppeling_by_uuid(
        asset_uuid=dummy_asset_uuid,
        spec_old=dummy_bestekkoppeling_spec_old,
        spec_new=dummy_bestekkoppeling_spec_new
    )