import base64

def generate_aim_id(uuid: str, type_uri: str) -> str:
    encoded_suffix = base64.b64encode(type_uri.rsplit('/', 1)[-1].encode()).decode()
    return f"{uuid}-{encoded_suffix}"