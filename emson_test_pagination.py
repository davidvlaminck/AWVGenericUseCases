from pathlib import Path
from API import AWVAppAuthenticator
from API.auth.enums import AuthType, Environment

if __name__ == '__main__':
    auth = AWVAppAuthenticator(env=Environment.PRD, auth_type=AuthType.JWT, settings_filename='settings_SyncOTLDataToLegacy.json')
    emson_client = auth.emson()

    count = 0
    for cursor, items in emson_client.get_resource_by_cursor('assets', page_size=2):
        print(f"Cursor: {cursor}")
        for item in items:
            print(f"  @id: {item.get('@id')}")
            count += 1
            if count >= 10:
                break
        if count >= 10:
            break