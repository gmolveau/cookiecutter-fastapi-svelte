"""Local filesystem storage disk."""

import shutil
from pathlib import Path
from typing import BinaryIO

from fastapi import FastAPI
from starlette.staticfiles import StaticFiles

from src.storage.disk import StorageDisk


class LocalDisk(StorageDisk):
    """Local filesystem storage, self-served by the app at ``/api/files``."""

    MOUNT_PATH = "/api/files"

    def __init__(self, root: str) -> None:
        self.root = Path(root)

    def ensure(self) -> None:
        self.root.mkdir(parents=True, exist_ok=True)

    def save(self, path: str, file: BinaryIO) -> None:
        dest = self.root / path
        dest.parent.mkdir(parents=True, exist_ok=True)
        with dest.open("wb") as buf:
            shutil.copyfileobj(file, buf)

    def delete(self, path: str) -> None:
        (self.root / path).unlink(missing_ok=True)

    def url(self, path: str) -> str:
        return f"{self.MOUNT_PATH}/{path}"

    def mount(self, app: FastAPI) -> None:
        self.ensure()
        app.mount(
            path=self.MOUNT_PATH,
            app=StaticFiles(directory=self.root),
            name="files",
        )
