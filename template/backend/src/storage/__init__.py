"""Storage module — select the active disk for the configured environment.

Environment variables
---------------------
STORAGE_DRIVER              ``local`` or ``s3``          default: local
STORAGE_LOCAL_PATH          root dir for local disk       required when driver=local
STORAGE_S3_BUCKET            bucket name                   required when driver=s3
STORAGE_S3_REGION            region                        required when driver=s3
STORAGE_S3_PREFIX            key prefix inside bucket      optional
STORAGE_S3_ENDPOINT_URL      custom endpoint (MinIO, R2…)  optional (omit for AWS)
STORAGE_S3_ACCESS_KEY_ID     explicit credentials          optional
STORAGE_S3_SECRET_ACCESS_KEY explicit credentials          optional

Selection happens inside ``create_storage``, never at import time, so that
importing this module (or anything that imports it) needs no configuration.
Two adapters make the disk seam real: LocalDisk (self-served) and S3Disk
(direct/presigned URLs).
"""

from src.config import Settings
from src.storage.disk import StorageDisk
from src.storage.local import LocalDisk
from src.storage.s3 import S3Disk


def create_storage(settings: Settings) -> StorageDisk:
    """Build the storage adapter for the configured driver."""
    if settings.STORAGE_DRIVER.lower() == "s3":
        bucket = settings.STORAGE_S3_BUCKET
        region = settings.STORAGE_S3_REGION
        if bucket is None or region is None:
            raise RuntimeError(
                "S3 storage requires STORAGE_S3_BUCKET and STORAGE_S3_REGION"
            )
        return S3Disk(
            bucket=bucket,
            region=region,
            prefix=settings.STORAGE_S3_PREFIX,
            endpoint_url=settings.STORAGE_S3_ENDPOINT_URL,
            access_key=settings.STORAGE_S3_ACCESS_KEY_ID,
            secret_key=settings.STORAGE_S3_SECRET_ACCESS_KEY,
        )
    local_path = settings.STORAGE_LOCAL_PATH
    if local_path is None:
        raise RuntimeError("Local storage requires STORAGE_LOCAL_PATH")
    return LocalDisk(root=local_path)
