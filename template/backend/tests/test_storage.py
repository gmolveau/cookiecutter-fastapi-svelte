"""Tests for the storage adapters through their seam: save / delete / url /
mount. LocalDisk runs against a real tempdir; S3Disk runs against a scripted
boto3 client double. No environment bootstrap needed — adapters are built
directly.
"""

from pathlib import Path
from typing import BinaryIO

import pytest
from fastapi import FastAPI
from starlette.testclient import TestClient

from src.storage.local import LocalDisk
from src.storage.s3 import S3Disk


# --- LocalDisk --------------------------------------------------------------
@pytest.fixture
def local_disk(tmp_path: Path) -> LocalDisk:
    return LocalDisk(root=str(tmp_path))


def test_local_save_write_read_roundtrip(local_disk):
    import io

    local_disk.save("docs/one.txt", io.BytesIO(b"hello"))
    saved = local_disk.root / "docs" / "one.txt"
    assert saved.read_bytes() == b"hello"


def test_local_delete_removes_file(local_disk):
    import io

    local_disk.save("one.txt", io.BytesIO(b"x"))
    local_disk.delete("one.txt")
    assert not (local_disk.root / "one.txt").exists()


def test_local_url_uses_mount_path(local_disk):
    assert local_disk.url("docs/one.txt") == "/api/files/docs/one.txt"


def test_local_mount_serves_files_under_mount_path(local_disk, tmp_path):
    import io

    local_disk.save("one.txt", io.BytesIO(b"hello mounted"))
    app = FastAPI()
    local_disk.mount(app)
    client = TestClient(app)

    response = client.get("/api/files/one.txt")

    assert response.status_code == 200
    assert response.content == b"hello mounted"


def test_local_ensure_creates_root(tmp_path):
    nested = tmp_path / "does" / "not" / "exist"
    disk = LocalDisk(root=str(nested))
    disk.ensure()
    assert nested.is_dir()


# --- S3Disk -----------------------------------------------------------------
class _FakeS3Client:
    def __init__(self):
        self.objects: dict[str, BinaryIO] = {}
        self.deleted: list[str] = []
        self.head_bucket_called = False

    def upload_fileobj(self, fileobj, bucket, key):
        self.objects[f"{bucket}/{key}"] = fileobj

    def delete_object(self, Bucket, Key):
        self.deleted.append(f"{Bucket}/{Key}")

    def head_bucket(self, Bucket):
        self.head_bucket_called = Bucket


@pytest.fixture
def s3_disk(monkeypatch):
    fake = _FakeS3Client()
    monkeypatch.setattr("src.storage.s3.boto3.client", lambda *a, **kw: fake)
    disk = S3Disk(bucket="bkt", region="eu-west-1", prefix="media")
    return disk, fake


def test_s3_save_uses_prefix(s3_disk):
    import io

    disk, fake = s3_disk
    disk.save("one.txt", io.BytesIO(b"bytes"))
    assert list(fake.objects) == ["bkt/media/one.txt"]


def test_s3_delete_uses_prefix(s3_disk):
    disk, fake = s3_disk
    disk.delete("one.txt")
    assert fake.deleted == ["bkt/media/one.txt"]


def test_s3_ensure_checks_bucket(s3_disk):
    disk, fake = s3_disk
    disk.ensure()
    assert fake.head_bucket_called == "bkt"


def test_s3_url_aws_default(s3_disk):
    disk, _ = s3_disk
    assert disk.url("one.txt") == "https://bkt.s3.eu-west-1.amazonaws.com/media/one.txt"


def test_s3_url_custom_endpoint():
    disk = S3Disk(
        bucket="bkt", region="eu-west-1", prefix="", endpoint_url="https://r2.test"
    )
    assert disk.url("one.txt") == "https://r2.test/bkt/one.txt"


def test_s3_mount_is_no_op(s3_disk):
    disk, _ = s3_disk
    app = FastAPI()
    disk.mount(app)
    assert not any(getattr(r, "path", None) == "/api/files" for r in app.routes)


def test_local_mount_is_self_serving(local_disk):
    app = FastAPI()
    local_disk.mount(app)
    assert any(getattr(r, "path", None) == "/api/files" for r in app.routes)
