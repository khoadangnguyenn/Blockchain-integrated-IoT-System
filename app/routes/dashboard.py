import hashlib
import logging
from fastapi import APIRouter, HTTPException, Query
from app.routes.iot import blockchain_service, device_registry
from app.services.ipfs import read_from_ipfs

router = APIRouter()
logger = logging.getLogger("dashboard")

# CIDs are content addresses, so a successful read-back never changes; cache it to keep polling cheap.
_ipfs_cache = {}


def _check_ipfs(cid: str, expected_hash: str) -> dict:
    """Read the CID from IPFS and compare its hash with the hash stored on-chain."""
    if cid in _ipfs_cache:
        return _ipfs_cache[cid]
    data = read_from_ipfs(cid)
    if data is None:
        return {"ipfs_data": None, "ipfs_match": False}
    # Same hash the backend stored and the device signed: sha256 of str(sorted(data.items())).
    actual = "0x" + hashlib.sha256(str(sorted(data.items())).encode()).hexdigest()
    result = {"ipfs_data": data, "ipfs_match": actual == expected_hash}
    _ipfs_cache[cid] = result
    return result


def _chain_call(fn, *args):
    try:
        return fn(*args)
    except Exception as e:
        logger.error(f"Dashboard read failed: {e}")
        raise HTTPException(status_code=502, detail=f"Blockchain read failed: {e}")


@router.get("/summary")
def summary():
    return _chain_call(blockchain_service.get_summary)


@router.get("/devices")
def devices():
    return {
        "on_chain": _chain_call(blockchain_service.get_registered_devices),
        "api_registered": sorted(device_registry.keys()),
    }


@router.get("/readings")
def readings(limit: int = Query(20, ge=1, le=100)):
    records = _chain_call(blockchain_service.get_data_records, limit)
    for record in records:
        record.update(_check_ipfs(record["ipfs_cid"], record["data_hash"]))
    return records
