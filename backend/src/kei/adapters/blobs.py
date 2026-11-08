"""按内容寻址保存原件；同名对象只校验，绝不覆盖。"""

import hashlib
import os
import re
import tempfile
from pathlib import Path


class BlobIntegrityError(Exception):
    pass


class BlobStore:
    def __init__(self, root: Path) -> None:
        self.root = root.resolve()

    def path_for(self, digest: str) -> Path:
        if not re.fullmatch(r"[0-9a-f]{64}", digest):
            raise BlobIntegrityError("原件标识无效。")
        path = self.root / digest[:2] / digest[2:]
        if not path.resolve().is_relative_to(self.root):
            raise BlobIntegrityError("原件路径超出存储范围。")
        return path

    def verify(self, digest: str, size: int) -> Path:
        path = self.path_for(digest)
        try:
            with path.open("rb") as stream:
                actual = hashlib.file_digest(stream, "sha256").hexdigest()
            if path.stat().st_size != size or actual != digest:
                raise BlobIntegrityError("原件校验失败，停止交付。")
        except OSError as exc:
            raise BlobIntegrityError("原件暂不可用。") from exc
        return path

    def write(self, content: bytes) -> str:
        try:
            return self._write_content(content)
        except OSError as exc:
            raise BlobIntegrityError("原件存储暂不可写入。") from exc

    def _write_content(self, content: bytes) -> str:
        digest = hashlib.sha256(content).hexdigest()
        path = self.path_for(digest)
        path.parent.mkdir(parents=True, exist_ok=True)
        staging = self.root / "staging"
        staging.mkdir(exist_ok=True)
        with tempfile.NamedTemporaryFile(dir=staging, delete=False) as stream:
            temporary = Path(stream.name)
            try:
                stream.write(content)
                stream.flush()
                os.fsync(stream.fileno())
            except BaseException:
                stream.close()
                temporary.unlink(missing_ok=True)
                raise
        try:
            try:
                os.link(temporary, path)
            except FileExistsError:
                self.verify(digest, len(content))
        finally:
            temporary.unlink(missing_ok=True)
        return digest
