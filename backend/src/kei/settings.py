"""显式运行配置，不在模块导入时创建数据目录。"""

import os
import re
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import urlsplit

STORAGE = Path("E:/Codex存储")
_RELOCATED_RUNTIME = Path("E:/通用Agent工作区/runtime")
_WINDOWS_STORAGE_ROOTS = (
    STORAGE,
    _RELOCATED_RUNTIME / "KEICurator-data",
    _RELOCATED_RUNTIME / "工具缓存/KEICurator",
)
_DEFAULT_OBJECTS = STORAGE / "KEICurator-data/objects"


def is_on_e_drive(path: Path) -> bool:
    return path.absolute().drive.removeprefix("\\\\?\\").casefold() == "e:"


def is_controlled_storage_path(path: Path) -> bool:
    resolved = path.resolve()
    if os.name != "nt":
        return resolved.is_relative_to(STORAGE.resolve())
    return is_on_e_drive(path) and any(
        resolved.is_relative_to(root) for root in _WINDOWS_STORAGE_ROOTS
    )


@dataclass(frozen=True)
class Settings:
    database_url: str = field(repr=False)
    storage_root: Path = _DEFAULT_OBJECTS
    max_upload_bytes: int = 10 * 1024 * 1024
    # 仅回环地址的显式代理；本机 huggingface.co 直连不可达时需要。
    hf_proxy: str | None = None
    roboflow_api_key: str | None = field(default=None, repr=False)
    curator_access_file: Path | None = None
    curator_model_url: str | None = None
    curator_model_name: str | None = None
    curator_model_api_key: str | None = field(default=None, repr=False)

    def __post_init__(self) -> None:
        if not self.database_url.startswith("postgresql+psycopg://"):
            raise ValueError("需要 PostgreSQL psycopg 连接。")
        if not self.storage_root.is_absolute():
            raise ValueError("资产存储需要绝对路径。")
        if os.name == "nt" and not is_controlled_storage_path(self.storage_root):
            raise ValueError("Windows 资产必须保存在 E:/Codex存储 内。")
        if not 0 < self.max_upload_bytes <= 10 * 1024 * 1024:
            raise ValueError("上传限制必须在 1 字节到 10 MiB 之间。")
        if self.roboflow_api_key is not None and not re.fullmatch(
            r"[A-Za-z0-9_-]{8,256}", self.roboflow_api_key
        ):
            raise ValueError("Roboflow 管理凭据格式无效。")
        if self.curator_access_file is not None and (
            not self.curator_access_file.is_absolute()
            or (
                os.name == "nt"
                and not is_controlled_storage_path(self.curator_access_file)
            )
        ):
            raise ValueError("Curator 授权文件需要 E:/Codex存储 内的绝对路径。")
        if bool(self.curator_model_url) != bool(self.curator_model_name):
            raise ValueError("Curator 需要同时指定模型地址和模型名称。")
        if self.curator_model_url:
            url = urlsplit(self.curator_model_url)
            if (
                not url.hostname
                or url.username is not None
                or url.password is not None
                or url.query
                or url.fragment
                or not url.path.rstrip("/").endswith("/chat/completions")
                or (
                    url.scheme != "https"
                    and not (
                        url.scheme == "http" and url.hostname in ("127.0.0.1", "::1")
                    )
                )
            ):
                raise ValueError(
                    "Curator 模型需要 HTTPS 或回环 Chat Completions 地址。"
                )

    @classmethod
    def from_env(cls) -> "Settings":
        return cls(
            database_url=os.environ.get(
                "KEI_DATABASE_URL",
                "postgresql+psycopg://kei_app@127.0.0.1:55432/kei_curator",
            ),
            storage_root=Path(
                os.environ.get("KEI_STORAGE_ROOT", str(_DEFAULT_OBJECTS))
            ),
            hf_proxy=os.environ.get("KEI_HF_PROXY") or None,
            roboflow_api_key=os.environ.get("KEI_ROBOFLOW_API_KEY") or None,
            curator_access_file=Path(access)
            if (access := os.getenv("KEI_CURATOR_ACCESS_FILE"))
            else None,
            curator_model_url=os.getenv("KEI_CURATOR_MODEL_URL") or None,
            curator_model_name=os.getenv("KEI_CURATOR_MODEL_NAME") or None,
            curator_model_api_key=os.getenv("KEI_CURATOR_MODEL_API_KEY") or None,
        )
