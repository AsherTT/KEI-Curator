"""显式运行配置，不在模块导入时创建数据目录。"""

import os
from dataclasses import dataclass, field
from pathlib import Path


@dataclass(frozen=True)
class Settings:
    database_url: str = field(repr=False)
    storage_root: Path = Path("E:/Codex存储/KEICurator-data/objects")
    max_upload_bytes: int = 10 * 1024 * 1024

    def __post_init__(self) -> None:
        if not self.database_url.startswith("postgresql+psycopg://"):
            raise ValueError("需要 PostgreSQL psycopg 连接。")
        if not self.storage_root.is_absolute():
            raise ValueError("资产存储需要绝对路径。")
        if os.name == "nt" and not self.storage_root.resolve().is_relative_to(
            Path("E:/Codex存储").resolve()
        ):
            raise ValueError("Windows 资产必须保存在 E:/Codex存储 内。")
        if not 0 < self.max_upload_bytes <= 10 * 1024 * 1024:
            raise ValueError("上传限制必须在 1 字节到 10 MiB 之间。")

    @classmethod
    def from_env(cls) -> "Settings":
        return cls(
            database_url=os.environ.get(
                "KEI_DATABASE_URL",
                "postgresql+psycopg://kei_app@127.0.0.1:55432/kei_curator",
            ),
            storage_root=Path(
                os.environ.get(
                    "KEI_STORAGE_ROOT", "E:/Codex存储/KEICurator-data/objects"
                )
            ),
        )
