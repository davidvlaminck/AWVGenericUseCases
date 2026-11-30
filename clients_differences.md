# Clients folder refactoring differences (pre 30/10 vs post)

Comparison base: commit `8d8fe80` (before) vs `0f82e29` (after 30/10 refactoring).

## EMSONClient (`API/EMSONClient.py` -> `API/clients/emson.py`)
Lost methods: `get_asset_by_uuid`, `get_assets`, `get_assetrelatie_by_uuid`, `get_assets_by_filter`, `get_assetrelaties_by_filter`; lost `Query` dataclass. New only exposes `get_asset_from_non_referencing_assets`. Init now accepts `authenticator`/`**kwargs`.

## FSClient (`API/FSClient.py` -> `API/clients/fs.py`)
Lost `download_layer`, `download_layer_to_records`, `_process_chunk` (tqdm progress). New only `get_file`, `get_by_uuid`. Init signature changed.

## Locatieservices2Client (`API/Locatieservices2Client.py` -> `API/clients/locatieservices2.py`)
Restored old methods `zoek_puntlocatie_via_xy`, `zoek_puntlocatie_via_wegsegment` with refactored imports/init. Removed `get_by_wkt`.

## SNGatewayClient (`API/SNGatewayClient.py` -> `API/clients/sngateway.py`)
Restored old methods `get_all_asset_filters`, `add_new_asset_filter`, `modify_asset_filter`, `enable_asset_filter`, `disable_asset_filter` with refactored imports/init.
