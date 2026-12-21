"""
Mapping functions for Toegangsprocedure Excel transformation.

Each function takes one or more source column values and returns the value
for a single target column in the template.

Functions that need EMInfra data accept an `asset` (AssetDTO) parameter
which should be retrieved via `eminfra_client.asset_service.get_asset_by_uuid(uuid)`.
"""

from typing import Optional, Any, TYPE_CHECKING

import re
from shapely import wkt
from shapely.errors import ShapelyError


if TYPE_CHECKING:
    from API.clients.eminfra.EMInfraDomain import AssetDTO, AssetDTOToestand


# ──────────────────────────────────────────────────────────────
# Constant / fixed values
# ──────────────────────────────────────────────────────────────

def map_typeURI() -> str:
    """Fixed typeURI for Toegangsprocedure."""
    return "https://wegenenverkeer.data.vlaanderen.be/ns/implementatieelement#Toegangsprocedure"


def map_assetId_toegekendDoor() -> str:
    """Fixed value for who assigned the asset ID."""
    return "AWV"


# ──────────────────────────────────────────────────────────────
# Mappings that require AssetDTO from EMInfra
# ──────────────────────────────────────────────────────────────

def map_isActief(asset: "AssetDTO") -> str:
    """Get active status from AssetDTO."""
    if asset.actief:
        return 'true'
    return 'false'


def _wkt_to_centroid(wkt_string: str):
    """
    Parse a WKT or EWKT string into a Shapely geometry, validate it,
    and return its centroid as a Point geometry.

    EWKT format: SRID=<srid>;<wkt_geometry> (e.g. SRID=31370;POINT Z(219502.9 177407.4 0))
    The SRID prefix is stripped before parsing; the identifier is extracted but
    Shapely does not store SRID metadata on the geometry object itself.

    Works for Point, LineString, Polygon, and other geometry types.
    Returns None if the input is invalid or cannot be parsed.

    :param wkt_string: Geometry in WKT or EWKT format
    :return: Shapely Point geometry (centroid) or None
    """
    if not wkt_string or not isinstance(wkt_string, str):
        return None

    srid = None
    geometry_part = wkt_string.strip()

    # Detect and extract EWKT SRID prefix: SRID=<number>;
    ewkt_match = re.match(r'^SRID=\s*(\d+)\s*;\s*(.*)$', geometry_part, re.IGNORECASE | re.DOTALL)
    if ewkt_match:
        srid = int(ewkt_match.group(1))
        geometry_part = ewkt_match.group(2).strip()

    try:
        geom = wkt.loads(geometry_part)
    except ShapelyError:
        return None

    if not geom.is_valid:
        return None

    return f'SRID={srid};{geom.centroid}'


def map_geometry(asset: AssetDTO, eminfra_client) -> Optional[str]:
    """Get geometry WKT from asset via GeometrieService."""
    try:
        geometrie_kenmerk = eminfra_client.geometrie_service.get_geometrie(asset)
        if geometrie_kenmerk and geometrie_kenmerk.logs:
            # Return the WKT from the first log
            wkt = geometrie_kenmerk.logs[0].wkt
            return _wkt_to_centroid(wkt_string=wkt)
    except Exception:
        pass
    return None

def _normalize_toestand(toestand: "AssetDTOToestand") -> str:
    """Normalize toestand value to expected string."""
    mapping_toestand = {
        "IN_ONTWERP": "in-ontwerp",
        "GEPLAND": "gepland",
        "GEANNULEERD": "geannuleerd",
        "IN_OPBOUW": "in-opbouw",
        "IN_GEBRUIK": "in-gebruik",
        "VERWIJDERD": "verwijderd",
        "OVERGEDRAGEN": "overgedragen",
        "UIT_GEBRUIK": "uit-gebruik"
    }
    return mapping_toestand.get(toestand.value, 'in-gebruik')


def map_toestand(asset: "AssetDTO") -> Optional[str]:
    """Get toestand from AssetDTO (preferred) or fallback to default 'in-gebruik'."""
    if asset.toestand is not None:
        return _normalize_toestand(asset.toestand)
    return 'in-gebruik'


# ──────────────────────────────────────────────────────────────
# Direct mappings (1:1 from source)
# ──────────────────────────────────────────────────────────────

def map_assetId_identificator(asset: AssetDTO, prefix: str, counter: str) -> str:
    """Add a counter."""
    return f'{prefix}_{counter}'


def map_naam(sitecode: Optional[str], sitenaam: Optional[str]) -> Optional[str]:
    """Concatenate Sitecode (preferred) and Sitenaam → naam."""
    name_parts = []
    if sitecode:
        name_parts.append(sitecode)
    if sitenaam:
        name_parts.append(sitenaam)
    return " - ".join(name_parts) if name_parts else None


def map_omschrijving(omschrijving_toegang: Optional[str], omschrijving_lokaal: Optional[str], omschrijving_parkeren: Optional[str], aandachtspunten: Optional[str]) -> Optional[str]:
    """Combine description fields into omschrijving."""
    parts = []
    if omschrijving_toegang:
        parts.append(f"Toegang: {omschrijving_toegang}")
    if omschrijving_lokaal:
        parts.append(f"Lokaal: {omschrijving_lokaal}")
    if omschrijving_parkeren:
        parts.append(f"Parkeren: {omschrijving_parkeren}")
    if aandachtspunten:
        parts.append(f"Aandachtspunten: {aandachtspunten}")
    return "\n".join(parts) if parts else None


def map_typeBadge(badge: Optional[str]) -> Optional[str]:
    """Map Badge → typeBadge[]."""
    output_set = set()
    if not badge:
        return None
    badge_lower = badge.lower()
    if "badge" in badge_lower:
        output_set.add("facilitair-bedrijf")
    return '|'.join(output_set) if output_set else None


def map_typeSleutel(sleutel: Optional[str]) -> Optional[str]:
    """Map Sleutel → typeSleutel[]."""
    output_set = set()
    if not sleutel:
        return None
    sleutel_lower = sleutel.lower()
    if "yale" in sleutel_lower:
        output_set.add("yale-5")
    return '|'.join(output_set) if output_set else None


# ──────────────────────────────────────────────────────────────
# Transformations
# ──────────────────────────────────────────────────────────────

def map_aandachtspunt(omschrijving_parkeren: Optional[str], omschrijving_toegang: Optional[str], aandachtspunten: Optional[str]) -> Optional[str]:
    """Map Aandachtspunten → aandachtspunt[] with normalization."""
    # Priority: explicit Aandachtspunten column, then Omschrijving - Parkeren, then Omschrijving - Toegang
    aandachtspunten_array = set()
    mapping_aandachtspunten = {
        "bots": "botser-nodig",
        "hoogtewerker": "hoogtewerker-nodig",
        "hoogte werker": "hoogtewerker-nodig",
        "niet machinaal bereikbaar": "niet-machinaal-bereikbaar",
        "niet-machinaal-bereikbaar": "niet-machinaal-bereikbaar",
    }

    candidate_text_fields = []
    if aandachtspunten:
        candidate_text_fields.append(aandachtspunten.strip().lower())
    if omschrijving_parkeren:
        candidate_text_fields.append(omschrijving_parkeren.strip().lower())
    if omschrijving_toegang:
        candidate_text_fields.append(omschrijving_toegang.strip().lower())

    for text_field in candidate_text_fields:
        for key, mapped_value in mapping_aandachtspunten.items():
            if key in text_field:
                aandachtspunten_array.add(mapped_value)
    return '|'.join(aandachtspunten_array) if aandachtspunten_array else None


def map_toegangstijden(toegangstijden: Optional[str]) -> Optional[str]:
    """Normalize Toegangstijden → toegangstijden[].toegangstijden."""
    mapping_toegangstijden = {
        "24 x 24": "24-7",
        "24/7": "24-7",
        "24-7": "24-7",
        "24": "24-7",
        "afspraak": "op-afspraak",
        "diensturen": "tijdens-kantooruren",
        "kantooruren": "tijdens-kantooruren",
    }
    toegangstijden_set = set()
    if toegangstijden:
        toegangstijden = toegangstijden.strip().lower()
        for key, mapped_value in mapping_toegangstijden.items():
            if key in toegangstijden:
                toegangstijden_set.add(mapped_value)
        return '|'.join(toegangstijden_set) if toegangstijden_set else None

def map_toegangstijden_opmerking(toegangstijden: Optional[str]) -> Optional[str]:
    """Create opmerking from access times."""
    return toegangstijden if toegangstijden else None


def map_bijlage_nota(omschrijving_lokaal: Optional[str], omschrijving_parkeren: Optional[str]) -> Optional[str]:
    """Create bijlage nota from local/parking descriptions."""
    parts = []
    if omschrijving_lokaal:
        parts.append(f"Lokaal: {omschrijving_lokaal}")
    if omschrijving_parkeren:
        parts.append(f"Parkeren: {omschrijving_parkeren}")
    return "\n".join(parts) if parts else None


def map_bijlage_type() -> Optional[str]:
    """Default bijlage type."""
    return "andere"


def map_bijlage_website() -> Optional[str]:
    """Default bijlage website (empty)."""
    return None


# ──────────────────────────────────────────────────────────────
# High-level function to fetch asset and apply all mappings
# ──────────────────────────────────────────────────────────────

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


def apply_asset_mappings(row: dict, eminfra_client, counter: int = 1) -> dict:
    """
    Apply all mappings to a row and return complete target row.
    
    Args:
        row: Dictionary of source column values
        eminfra_client: EMInfraClient instance for fetching asset data
        counter: Row counter for generating assetId.identificator
        
    Returns:
        Dictionary with all target columns populated
    """
    # Fetch asset from EMInfra
    asset = get_asset_from_row(row, eminfra_client)
    
    result = {}
    
    # Mappings that don't need asset
    result["typeURI"] = map_typeURI()
    result["assetId.toegekendDoor"] = map_assetId_toegekendDoor()
    result["assetId.identificator"] = map_assetId_identificator(asset=asset, prefix='Toegangsprocedure', counter=str(counter))
    result["naam"] = map_naam(row.get("Sitecode"), row.get("Sitenaam"))
    result["omschrijving"] = map_omschrijving(
        row.get("Omschrijving - Toegang"),
        row.get("Omschrijving - Lokaal"),
        row.get("Omschrijving - Parkeren"),
        row.get("Aandachtspunten")
    )
    result["typeSleutel[]"] = map_typeSleutel(row.get("Sleutel"))
    result["typeBadge[]"] = map_typeBadge(row.get("Sleutel"))
    result["aandachtspunt[]"] = map_aandachtspunt(
        row.get("Omschrijving - Parkeren"),
        row.get("Omschrijving - Toegang"),
        row.get("Aandachtspunten")
    )
    result["toegangstijden[].toegangstijden"] = map_toegangstijden(row.get("Toegangstijden"))
    result["toegangstijden[].opmerking"] = map_toegangstijden_opmerking(row.get("Toegangstijden"))
    # result["bijlage[].nota"] = map_bijlage_nota(
    #     row.get("Omschrijving - Lokaal"),
    #     row.get("Omschrijving - Parkeren")
    # )
    # result["bijlage[].type"] = map_bijlage_type()
    # result["bijlage[].website"] = map_bijlage_website()
    
    # Mappings that need asset
    result["isActief"] = map_isActief(asset)
    result["geometry"] = map_geometry(asset, eminfra_client)
    result["toestand"] = map_toestand(asset)

    return result

def apply_relation_mappings(row: dict, eminfra_client, counter: int = 1) -> dict:
    """
    Apply all mappings to a row for relation sheet and return complete target row.

    Args:
        row: Dictionary of source column values
        eminfra_client: EMInfraClient instance for fetching asset data
        counter: Row counter for generating assetId.identificator
    """
    # Fetch asset from EMInfra
    asset = get_asset_from_row(row, eminfra_client)

    result = {}

    result["typeURI"] = 'https://wegenenverkeer.data.vlaanderen.be/ns/onderdeel#HeeftToegangsprocedure'
    result["assetId.identificator"] = map_assetId_identificator(asset=asset, prefix='HeeftToegangsprocedure', counter=str(counter))
    result["assetId.toegekendDoor"] = map_assetId_toegekendDoor()
    result["bron.typeURI"] = asset.type.uri if asset else None
    result["bronAssetId.identificator"] = asset.uuid if asset else None
    result["doel.typeURI"] = 'https://wegenenverkeer.data.vlaanderen.be/ns/implementatieelement#Toegangsprocedure'
    result["doelAssetId.identificator"] = map_assetId_identificator(asset=asset, prefix='Toegangsprocedure', counter=str(counter))
    result["isActief"] = 'true'

    return result