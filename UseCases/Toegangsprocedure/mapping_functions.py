"""
Mapping functions for Toegangsprocedure Excel transformation.

Each function takes one or more source column values and returns the value
for a single target column in the template.
"""

from datetime import datetime
from typing import Optional, Any


# ──────────────────────────────────────────────────────────────
# Constant / fixed values
# ──────────────────────────────────────────────────────────────

def map_typeURI() -> str:
    """Fixed typeURI for Toegangsprocedure."""
    return "https://wegenenverkeer.data.vlaanderen.be/ns/implementatieelement#Toegangsprocedure"


def map_isActief() -> bool:
    """Default active status."""
    return True


def map_assetId_toegekendDoor() -> str:
    """Fixed value for who assigned the asset ID."""
    return "AWV"


def map_geometry_default() -> str:
    """Default placeholder geometry."""
    return "POINT Z (200000 200000 0)"


# ──────────────────────────────────────────────────────────────
# Direct mappings (1:1 from source)
# ──────────────────────────────────────────────────────────────

def map_assetId_identificator(eminfra_assetId_identificator: Optional[str]) -> Optional[str]:
    """Map eminfra.assetId.identificator → assetId.identificator."""
    return eminfra_assetId_identificator


def map_geometry() -> str:
    """Copy asset geometry."""
    return "POINT Z (200000 200000 0)"


def map_naam(eminfra_naam: Optional[str], sitenaam: Optional[str]) -> Optional[str]:
    """Map eminfra.naam (preferred) or Sitenaam → naam."""
    return eminfra_naam or sitenaam


def map_omschrijving(omschrijving_toegang: Optional[str], omschrijving_lokaal: Optional[str], omschrijving_parkeren: Optional[str]) -> Optional[str]:
    """Combine description fields into omschrijving."""
    parts = []
    if omschrijving_toegang:
        parts.append(f"Toegang: {omschrijving_toegang}")
    if omschrijving_lokaal:
        parts.append(f"Lokaal: {omschrijving_lokaal}")
    if omschrijving_parkeren:
        parts.append(f"Parkeren: {omschrijving_parkeren}")
    return "\n".join(parts) if parts else None


def map_toestand(eminfra_toestand: Optional[str], toestand: Optional[str]) -> Optional[str]:
    """Map eminfra.toestand (preferred) or toestand → toestand.
    Overnemen van de asset zelf.
    """
    return eminfra_toestand or toestand


def map_typeSleutel(sleutel: Optional[str]) -> Optional[str]:
    """Map Sleutel → typeSleutel[]."""
    if not sleutel:
        return None
    sleutel_lower = sleutel.lower()
    if "yale" in sleutel_lower:
        return "yale-5"
    return sleutel


# ──────────────────────────────────────────────────────────────
# Transformations
# ──────────────────────────────────────────────────────────────

def map_aandachtspunt(aandachtspunten: Optional[str]) -> Optional[str]:
    """Map Aandachtspunten → aandachtspunt[] with normalization."""
    if not aandachtspunten:
        return None
    # Normalize known values
    val = aandachtspunten.strip().lower()
    mapping = {
        "botser nodig": "botser-nodig",
        "botser-nodig": "botser-nodig",
        "hoogtewerker nodig": "hoogtewerker-nodig",
        "hoogtewerker-nodig": "hoogtewerker-nodig",
        "niet machinaal bereikbaar": "niet-machinaal-bereikbaar",
        "niet-machinaal-bereikbaar": "niet-machinaal-bereikbaar",
    }
    return mapping.get(val, aandachtspunten)


def map_toegangstijden_toegangstijden(toegangstijden: Optional[str]) -> Optional[str]:
    """Normalize Toegangstijden → toegangstijden[].toegangstijden."""
    if not toegangstijden:
        return None
    val = toegangstijden.strip().lower()
    mapping = {
        "24 x 24": "24-7",
        "24/7": "24-7",
        "24-7": "24-7",
        "op afspraak": "op-afspraak",
        "op-afspraak": "op-afspraak",
        "tijdens kantooruren": "tijdens-kantooruren",
        "tijdens-kantooruren": "tijdens-kantooruren",
    }
    return mapping.get(val, toegangstijden)


def map_toegangstijden_opmerking(toegangstijden: Optional[str], omschrijving_toegang: Optional[str]) -> Optional[str]:
    """Create opmerking from access times and description."""
    parts = []
    if toegangstijden:
        parts.append(f"Toegangstijden: {toegangstijden}")
    if omschrijving_toegang:
        parts.append(f"Details: {omschrijving_toegang}")
    return "\n".join(parts) if parts else None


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
    return "andere"  # default, could be made configurable


def map_bijlage_website() -> Optional[str]:
    """Default bijlage website (empty)."""
    return None


# ──────────────────────────────────────────────────────────────
# Mapping registry - defines which function maps to which target column
# ──────────────────────────────────────────────────────────────

MAPPING_REGISTRY = {
    # target_column: (function, [source_column_names])
    "typeURI": (map_typeURI, []),
    "assetId.identificator": (map_assetId_identificator, ["eminfra.assetId.identificator"]),
    "assetId.toegekendDoor": (map_assetId_toegekendDoor, []),
    "aandachtspunt[]": (map_aandachtspunt, ["Omschrijving - Parkeren",	"Omschrijving - Toegang", "Aandachtspunten"]),
    # "geometry": (map_geometry_default, []),
    "isActief": (map_isActief, []),
    "naam": (map_naam, ["Sitecode", "Sitenaam"]),
    "omschrijving": (map_omschrijving, ["Omschrijving - Toegang", "Omschrijving - Lokaal", "Omschrijving - Parkeren",
                                        "Aandachtspunten"]),
    "toegangstijden[].opmerking": (map_toegangstijden_opmerking, ["Toegangstijden"]),
    "toegangstijden[].toegangstijden": (map_toegangstijden_toegangstijden, ["Toegangstijden"]),
    "toestand": (map_toestand, ["eminfra.toestand"]),
    "typeSleutel[]": (map_typeSleutel, ["Sleutel"]),
}


def apply_mapping(row: dict, target_column: str) -> Any:
    """
    Apply a single mapping function to a row of data.
    
    Args:
        row: Dictionary of source column values
        target_column: Name of target column to compute
        
    Returns:
        Computed value for the target column
    """
    if target_column not in MAPPING_REGISTRY:
        raise ValueError(f"Unknown target column: {target_column}")
    
    func, source_columns = MAPPING_REGISTRY[target_column]
    args = [row.get(col) for col in source_columns]
    return func(*args)


def apply_all_mappings(row: dict) -> dict:
    """
    Apply all mappings to a row and return complete target row.
    
    Args:
        row: Dictionary of source column values
        
    Returns:
        Dictionary with all target columns populated
    """
    result = {}
    for target_col in MAPPING_REGISTRY:
        try:
            result[target_col] = apply_mapping(row, target_col)
        except Exception as e:
            result[target_col] = None
            # Could log error here
    return result