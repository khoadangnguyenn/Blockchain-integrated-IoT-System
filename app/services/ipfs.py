import ipfshttpclient
import json

# Kết nối IPFS client (mặc định localhost:5001)
client = ipfshttpclient.connect()

def upload_to_ipfs(data: dict) -> str:
    """
    Upload a Python dict as JSON to IPFS, return the CID.
    Args:
        data: dict to upload
    Returns:
        str: IPFS CID
    """
    # Serialize data to JSON bytes
    json_bytes = json.dumps(data).encode()
    res = client.add_bytes(json_bytes)
    return res


def read_from_ipfs(cid: str):
    """
    Read a CID back from IPFS and parse it as JSON.
    Returns the dict, or None when the CID cannot be read or is not JSON.
    """
    try:
        return json.loads(client.cat(cid, timeout=5))
    except Exception:
        return None
