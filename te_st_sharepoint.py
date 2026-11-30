"""
Test script for SharepointClient
"""
from pathlib import Path

from API.clients.sharepoint import SharepointClient

client = SharepointClient()

print("=== Test access ===")
try:
    token = client.get_access_token()
    print(f"Token length: {len(token)}")
    print("Token OK")
except Exception as e:
    print(f"Token error: {e}")

print("\n=== List document libraries ===")
client.list_document_libraries()

print("\n=== Download entire AIMData document library to local mirror ===")
aimdata_library = client.get_document_library_by_name("AIMData")
if aimdata_library:
    local_mirror = Path("local_mirror") / "AIMData"
    success = client.sync_library_to_local("", local_mirror, aimdata_library["id"])
    if success:
        print(f"✅ Download completed to {local_mirror}")
    else:
        print("❌ Download failed")
else:
    print("AIMData document library not found")
